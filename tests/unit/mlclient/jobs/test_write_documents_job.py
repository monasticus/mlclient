import pytest
import respx

from mlclient.exceptions import MarkLogicError, WrongParametersError
from mlclient.jobs import WriteDocumentsJob
from mlclient.models import XMLDocument
from tests.utils import resources as resources_utils
from tests.utils.ml_mockers import MLDocumentsMocker, MLRespXMocker

ml_doc_mocker = MLDocumentsMocker()

ml_mocker = MLRespXMocker(
    router_base_url="http://localhost:8000/v1/documents",
    strict_params=False,
)
ml_mocker.with_post_side_effect(side_effect=ml_doc_mocker.post_documents_side_effect)


def test_job_is_explicitly_experimental(caplog):
    WriteDocumentsJob()
    assert len(caplog.records) == 1
    assert "WriteDocumentsJob is experimental" in caplog.text
    assert "minor releases" in caplog.text


@ml_mocker.router
def test_basic_job_with_documents_input():
    docs = _get_test_docs(5)

    job = WriteDocumentsJob(batch_size=5)

    job.with_documents_input(docs)
    job.run_sync()

    assert ml_mocker.router.calls.call_count == 1
    assert ml_mocker.router.calls.last.request.url.params.get("database") is None
    assert job.report.completed == 5
    assert job.report.successful == 5
    assert job.report.failed == 0


@respx.mock
def test_job_rejects_a_uri_given_twice_before_any_request():
    job = WriteDocumentsJob()
    job.with_documents_input(
        [XMLDocument(b"<a/>", "/a.xml"), XMLDocument(b"<b/>", "/a.xml")],
    )

    with pytest.raises(WrongParametersError, match=r"URI \[/a.xml\] appears twice"):
        job.run_sync()

    assert respx.calls.call_count == 0
    assert job.report.completed == 0


@respx.mock
def test_job_keeping_metadata_writes_through_the_keeping_paths():
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", "/a.xml")
    mocker.with_response_code(201)
    mocker.with_empty_response_body()
    put = mocker.mock_put()

    job = WriteDocumentsJob(metadata_reset_ok=False)
    job.with_documents_input([XMLDocument(b"<a/>", "/a.xml")])
    job.run_sync()

    assert put.call_count == 1
    assert job.report.successful == 1


@ml_mocker.router
def test_basic_job_with_filesystem_input():
    input_path = resources_utils.get_test_resources_path(__file__)
    job = WriteDocumentsJob(batch_size=5)

    job.with_filesystem_input(input_path, "/root/dir")
    job.run_sync()

    assert ml_mocker.router.calls.call_count == 1
    assert ml_mocker.router.calls.last.request.url.params.get("database") is None
    assert job.report.completed == 5
    assert job.report.successful == 5
    assert job.report.failed == 0


@ml_mocker.router
def test_basic_job_with_multiple_inputs():
    docs = list(_get_test_docs(5000))

    job = WriteDocumentsJob(batch_size=50)

    job.with_documents_input(docs[:2500])
    job.with_documents_input(docs[2500:])
    job.run_sync()

    assert ml_mocker.router.calls.call_count == 100
    assert ml_mocker.router.calls.last.request.url.params.get("database") is None
    assert job.report.completed == 5000
    assert job.report.successful == 5000
    assert job.report.failed == 0


@ml_mocker.router
def test_job_with_custom_database():
    docs = _get_test_docs(5)

    job = WriteDocumentsJob(batch_size=5)

    job.with_documents_input(docs)
    job.with_database("Documents")
    job.run_sync()

    assert ml_mocker.router.calls.call_count == 1
    assert ml_mocker.router.calls.last.request.url.params.get("database") == "Documents"
    assert job.report.completed == 5
    assert job.report.successful == 5
    assert job.report.failed == 0


@respx.mock
def test_failing_job():
    docs = _get_test_docs(5)

    mocker = MLRespXMocker(use_router=False)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_response_content_type("application/json; charset=utf-8")
    mocker.with_response_code(401)
    mocker.with_response_body(
        {
            "errorResponse": {
                "statusCode": 401,
                "status": "Unauthorized",
                "message": "401 Unauthorized",
            },
        },
    )
    mocker.mock_post()

    job = WriteDocumentsJob(batch_size=5)

    job.with_client_config()
    job.with_documents_input(docs)
    job.run_sync()

    assert respx.calls.call_count == 1
    assert job.report.completed == 5
    assert job.report.successful == 0
    assert job.report.failed == 5
    for doc in docs:
        doc_report = job.report.get_doc_report(doc.uri)
        assert doc_report.details.error == MarkLogicError
        assert doc_report.details.message == "[401 Unauthorized] 401 Unauthorized"


def _get_test_docs(
    count: int,
):
    for i in range(count):
        uri = f"/some/dir/doc{i + 1}.xml"
        content = b"<root><child>data</child></root>"
        yield XMLDocument(content, uri)
