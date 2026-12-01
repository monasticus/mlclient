"""Higher-level cts service (CtsService / AsyncCtsService).

Builders compose expressions; services execute through the common evaluator.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, TypedDict, TypeVar, cast, overload

from mlclient._options import UNSET, UnsetType
from mlclient.models.results import SearchHit, ValueHit
from mlclient.responses import MLResponseParser
from mlclient.xquery import Cts
from mlclient.xquery.expressions import (
    FloatInput,
    Position,
    PositionRange,
    StringInput,
    XqyCompilationContext,
    XqyExpression,
    namespace_bindings,
)
from mlclient.xquery.expressions import xpath as xpath_expression

if TYPE_CHECKING:
    from collections.abc import Mapping

    import httpx
    from typing_extensions import Unpack

    from mlclient.api.rest import AsyncRestApi, RestApi


class _ExecutionOptions(TypedDict, total=False):
    """Request options every cts execution method takes as keyword arguments."""

    database: str | None
    """Target content database."""
    txid: str | None
    """Existing transaction identifier."""
    timeout: httpx.Timeout | float | UnsetType | None
    """Request timeout override; None disables the timeout."""
    namespaces: Mapping[str, str] | None
    """Namespace prefix bindings merged with the service bindings."""


class _NativeExecutionOptions(_ExecutionOptions, total=False):
    """Request options of the cts methods that can return raw items."""

    output_type: type[str | bytes] | None
    """Raw item type (str or bytes); None enables automatic decoding."""


_HitT = TypeVar("_HitT", SearchHit, ValueHit)

_Options = TypeVar("_Options", _ExecutionOptions, _NativeExecutionOptions)


class _CtsConstructors:
    """Expose shared constructors without inheriting execution builders."""

    after_query = staticmethod(Cts.after_query)
    and_not_query = staticmethod(Cts.and_not_query)
    and_query = staticmethod(Cts.and_query)
    before_query = staticmethod(Cts.before_query)
    boost_query = staticmethod(Cts.boost_query)
    box = staticmethod(Cts.box)
    circle = staticmethod(Cts.circle)
    collection_query = staticmethod(Cts.collection_query)
    collection_reference = staticmethod(Cts.collection_reference)
    column_range_query = staticmethod(Cts.column_range_query)
    complex_polygon = staticmethod(Cts.complex_polygon)
    confidence_order = staticmethod(Cts.confidence_order)
    directory_query = staticmethod(Cts.directory_query)
    document_format_query = staticmethod(Cts.document_format_query)
    document_fragment_query = staticmethod(Cts.document_fragment_query)
    document_order = staticmethod(Cts.document_order)
    document_permission_query = staticmethod(Cts.document_permission_query)
    document_query = staticmethod(Cts.document_query)
    document_root_query = staticmethod(Cts.document_root_query)
    element_attribute_pair_geospatial_query = staticmethod(
        Cts.element_attribute_pair_geospatial_query,
    )
    element_attribute_range_query = staticmethod(Cts.element_attribute_range_query)
    element_attribute_reference = staticmethod(Cts.element_attribute_reference)
    element_attribute_value_query = staticmethod(Cts.element_attribute_value_query)
    element_attribute_word_query = staticmethod(Cts.element_attribute_word_query)
    element_child_geospatial_query = staticmethod(Cts.element_child_geospatial_query)
    element_geospatial_query = staticmethod(Cts.element_geospatial_query)
    element_pair_geospatial_query = staticmethod(Cts.element_pair_geospatial_query)
    element_query = staticmethod(Cts.element_query)
    element_range_query = staticmethod(Cts.element_range_query)
    element_reference = staticmethod(Cts.element_reference)
    element_value_query = staticmethod(Cts.element_value_query)
    element_word_query = staticmethod(Cts.element_word_query)
    entity = staticmethod(Cts.entity)
    entity_dictionary = staticmethod(Cts.entity_dictionary)
    entity_dictionary_parse = staticmethod(Cts.entity_dictionary_parse)
    false_query = staticmethod(Cts.false_query)
    field_range_query = staticmethod(Cts.field_range_query)
    field_reference = staticmethod(Cts.field_reference)
    field_value_query = staticmethod(Cts.field_value_query)
    field_word_query = staticmethod(Cts.field_word_query)
    fitness_order = staticmethod(Cts.fitness_order)
    geospatial_attribute_pair_reference = staticmethod(
        Cts.geospatial_attribute_pair_reference,
    )
    geospatial_element_child_reference = staticmethod(
        Cts.geospatial_element_child_reference,
    )
    geospatial_element_pair_reference = staticmethod(
        Cts.geospatial_element_pair_reference,
    )
    geospatial_element_reference = staticmethod(Cts.geospatial_element_reference)
    geospatial_json_property_child_reference = staticmethod(
        Cts.geospatial_json_property_child_reference,
    )
    geospatial_json_property_pair_reference = staticmethod(
        Cts.geospatial_json_property_pair_reference,
    )
    geospatial_json_property_reference = staticmethod(
        Cts.geospatial_json_property_reference,
    )
    geospatial_path_reference = staticmethod(Cts.geospatial_path_reference)
    geospatial_region_path_reference = staticmethod(
        Cts.geospatial_region_path_reference,
    )
    geospatial_region_query = staticmethod(Cts.geospatial_region_query)
    index_order = staticmethod(Cts.index_order)
    iri_reference = staticmethod(Cts.iri_reference)
    json_property_child_geospatial_query = staticmethod(
        Cts.json_property_child_geospatial_query,
    )
    json_property_geospatial_query = staticmethod(Cts.json_property_geospatial_query)
    json_property_pair_geospatial_query = staticmethod(
        Cts.json_property_pair_geospatial_query,
    )
    json_property_range_query = staticmethod(Cts.json_property_range_query)
    json_property_reference = staticmethod(Cts.json_property_reference)
    json_property_scope_query = staticmethod(Cts.json_property_scope_query)
    json_property_value_query = staticmethod(Cts.json_property_value_query)
    json_property_word_query = staticmethod(Cts.json_property_word_query)
    linestring = staticmethod(Cts.linestring)
    locks_fragment_query = staticmethod(Cts.locks_fragment_query)
    lsqt_query = staticmethod(Cts.lsqt_query)
    near_query = staticmethod(Cts.near_query)
    not_in_query = staticmethod(Cts.not_in_query)
    not_query = staticmethod(Cts.not_query)
    or_query = staticmethod(Cts.or_query)
    parse = staticmethod(Cts.parse)
    path_geospatial_query = staticmethod(Cts.path_geospatial_query)
    path_range_query = staticmethod(Cts.path_range_query)
    path_reference = staticmethod(Cts.path_reference)
    period = staticmethod(Cts.period)
    period_compare_query = staticmethod(Cts.period_compare_query)
    period_range_query = staticmethod(Cts.period_range_query)
    point = staticmethod(Cts.point)
    polygon = staticmethod(Cts.polygon)
    properties_fragment_query = staticmethod(Cts.properties_fragment_query)
    quality_order = staticmethod(Cts.quality_order)
    query = staticmethod(Cts.query)
    range_query = staticmethod(Cts.range_query)
    reference_parse = staticmethod(Cts.reference_parse)
    registered_query = staticmethod(Cts.registered_query)
    reverse_query = staticmethod(Cts.reverse_query)
    score_order = staticmethod(Cts.score_order)
    similar_query = staticmethod(Cts.similar_query)
    triple_range_query = staticmethod(Cts.triple_range_query)
    true_query = staticmethod(Cts.true_query)
    unordered = staticmethod(Cts.unordered)
    uri_reference = staticmethod(Cts.uri_reference)
    word_query = staticmethod(Cts.word_query)


class CtsService(_CtsConstructors):
    """Executes cts search, lexicon and estimate queries via ``/v1/eval``."""

    def __init__(
        self,
        rest: RestApi,
        *,
        namespaces: Mapping[str, str] | None = None,
    ) -> None:
        """Create search utilities using the client's REST API.

        Parameters
        ----------
        rest : RestApi
            REST API used by the expression evaluator; no request is made here.
        namespaces : dict[str, str] | None
            Default XQuery namespace declarations, copied at construction. The
            empty prefix sets the default element namespace. All execution
            methods accept namespaces overrides through keyword arguments.
        """
        self._namespaces = namespace_bindings(namespaces)
        self._rest = rest

    def search(
        self,
        expression: str | XqyExpression | None = None,
        query: str | XqyExpression | None = None,
        *,
        options: StringInput = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        xpath: str | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[SearchHit]:
        """Execute ``cts:search`` via ``/v1/eval``.

        Runs a search and returns matching nodes, by default in relevance order.

        Parameters
        ----------
        expression : XqyExpression | list[XqyExpression] | None
            Fully searchable path expression to search over; None searches the whole
            database. Python strings are wrapped internally and validated with the other
            literal paths in the expression before execution.
        query : str | XqyExpression | None
            The query to run; a plain string acts as a word query.
        options : StringInput
            Native option strings; none by default. Options by purpose - evaluation:
            "filtered", "unfiltered", "checked", "unchecked",
            "too-many-positions-error", "faceted", "unfaceted", "relevance-trace",
            "format-FORMAT"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero", "score-bm25", "bm25-length-weight=NUMBER";
            ordering: ``cts:order`` values such as ``cts:index-order`` or
            ``cts:score-order``. The native reference describes each option.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        xpath : str | None
            Restricted extraction XPath applied to each hit after `pos` selection.
            Relative paths start at the hit; absolute paths start at its root.
            Uses the same namespaces as expression and preserves hit order.
            None returns hits unchanged; one hit may yield zero or many nodes.
        kwargs : dict
            Execution options: database, txid, timeout and namespaces.
            Unknown names fail.

        Returns
        -------
        list[SearchHit]
            Always a list; empty sequences return [] and singletons return [item].

        Raises
        ------
        TypeError
            For an unknown execution keyword or invalid input type.
        ValueError
            For invalid positions or ranges.
        MarkLogicError
            For a server error, including missing indexes or unsupported functions.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:search
        """
        expr = _positioned(
            Cts.search(
                expression,
                query,
                options=options,
                quality_weight=quality_weight,
                forest_ids=forest_ids,
            ),
            pos,
        )
        return self._execute(
            _ResultPairs(expr, SearchHit, xpath),
            SearchHit,
            **_execution_options(self._namespaces, kwargs),
        )

    @overload
    def uris(
        self,
        *,
        start: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        output_type: type[bytes],
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[bytes]: ...

    @overload
    def uris(
        self,
        *,
        start: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        output_type: type[str] | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[str]: ...

    def uris(
        self,
        *,
        start: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        output_type: type[str] | type[bytes] | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[str] | list[bytes]:
        """Execute ``cts:uris`` via ``/v1/eval``.

        Lists the entries of the URI lexicon.

        Parameters
        ----------
        start : str | XqyExpression | None
            First value to return, or the empty string for all values; when absent from
            the lexicon, the result starts at the next value.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; result size: "limit=N", "skip=N",
            "sample=N", "truncate=N"; scoring: "score-logtfidf", "score-logtf",
            "score-simple", "score-random", "score-zero"; evaluation: "checked",
            "unchecked", "too-many-positions-error", "eager", "lazy", "concurrent",
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the result to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        output_type : type[str] | type[bytes] | None, default None
            Client-side conversion of URI strings to str or bytes. None keeps
            the native URI strings; this is not a cts function argument.
        kwargs : dict
            Execution options: database, txid, output_type, timeout and namespaces.
            Unknown names fail.

        Returns
        -------
        list[str] | list[bytes]
            URI strings by default, or bytes when output_type=bytes.
            Always a list; empty sequences return [] and singletons return [item].

        Raises
        ------
        TypeError
            For an unknown execution keyword or invalid input type.
        ValueError
            For invalid positions or ranges.
        MarkLogicError
            For a server error, including missing indexes or unsupported functions.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:uris
        """
        expr = _positioned(
            Cts.uris(
                query=query,
                start=start,
                options=options,
                quality_weight=quality_weight,
                forest_ids=forest_ids,
            ),
            pos,
        )
        return cast(
            "list[str] | list[bytes]",
            self._execute_native(
                expr,
                output_type=output_type,
                **_execution_options(self._namespaces, kwargs),
            ),
        )

    def values(
        self,
        range_indexes: XqyExpression | list[XqyExpression] | None,
        *,
        start: str | int | float | bool | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:values`` via ``/v1/eval``.

        Lists the entries of the value lexicon.

        Parameters
        ----------
        range_indexes : XqyExpression | list[XqyExpression] | None
            A sequence of references to range indexes.
        start : str | int | float | bool | XqyExpression | None
            First value to return, of the lexicon's type; when absent from the lexicon,
            the result starts at the next value.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; index selection: "timezone=TZ";
            result size: "limit=N", "skip=N", "sample=N", "truncate=N"; scoring:
            "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent", "map". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered, as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution options: database, txid, timeout and namespaces.
            Unknown names fail.

        Returns
        -------
        list[ValueHit]
            Always a list; empty sequences return [] and singletons return [item].

        Raises
        ------
        TypeError
            For an unknown execution keyword or invalid input type.
        ValueError
            For invalid positions or ranges.
        MarkLogicError
            For a server error, including missing indexes or unsupported functions.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:values
        """
        expr = _positioned(
            Cts.values(
                range_indexes,
                query=query,
                start=start,
                options=options,
                quality_weight=quality_weight,
                forest_ids=forest_ids,
            ),
            pos,
        )
        return self._execute(
            _ResultPairs(expr, ValueHit, options=options),
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def estimate(
        self,
        query: str | XqyExpression | None = None,
        *,
        options: StringInput = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        maximum: float | XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:estimate`` via ``/v1/eval``.

        Returns the number of fragments selected by a search.

        Parameters
        ----------
        query : str | XqyExpression | None
            Query to estimate. None supplies the required empty query slot.
        options : StringInput
            Search options as for ``cts:search``; none by default.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        maximum : float | XqyExpression | None
            Upper bound for the estimate; counting stops once it is reached.
        kwargs : dict
            Execution options: database, txid, output_type, timeout and namespaces.
            Unknown names fail.

        Returns
        -------
        list
            One aggregate result, optionally converted with output_type.

        Raises
        ------
        TypeError
            For an unknown execution keyword or invalid input type.
        MarkLogicError
            For a server error, including missing indexes or unsupported functions.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:estimate
        """
        return self._execute_native(
            Cts.estimate(
                query,
                options=options,
                quality_weight=quality_weight,
                forest_ids=forest_ids,
                maximum=maximum,
            ),
            **_execution_options(self._namespaces, kwargs),
        )

    def aggregate(
        self,
        native_plugin: str | XqyExpression,
        aggregate_name: str | XqyExpression,
        range_indexes: XqyExpression | list[XqyExpression] | None,
        *,
        argument: XqyExpression | list[XqyExpression] | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:aggregate`` via ``/v1/eval``.

        Runs a custom aggregate from a native plugin over one value lexicon or a
        co-occurrence of several.

        Parameters
        ----------
        native_plugin : str | XqyExpression
            Location of the native plugin library that implements the aggregate.
        aggregate_name : str | XqyExpression
            Name of the aggregate function inside the plugin.
        range_indexes : XqyExpression | list[XqyExpression] | None
            Range index references to aggregate over; the first one may not be nullable.
        argument : XqyExpression | list[XqyExpression] | None
            Arguments passed to the aggregate; a map can carry several argument
            sequences.
        options : StringInput
            Native option strings; none by default. Options by purpose - fragment kinds:
            "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; co-occurrence: "ordered",
            "proximity=N"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "concurrent". The native reference describes
            each option.
        query : str | XqyExpression | None
            Restricts co-occurrences to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered, so a pair need
            only occur in a selected fragment.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:aggregate
        """
        expr: XqyExpression = Cts.aggregate(
            native_plugin=native_plugin,
            aggregate_name=aggregate_name,
            range_indexes=range_indexes,
            argument=argument,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def avg_aggregate(
        self,
        range_index: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:avg-aggregate`` via ``/v1/eval``.

        Returns the average of the values given a value lexicon.

        Parameters
        ----------
        range_index : XqyExpression
            Reference to a range index.
        options : StringInput
            Aggregate options, as for ``cts:aggregate``.
        query : str | XqyExpression | None
            Restricts the input values to fragments the query selects, as for
            ``cts:aggregate``.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks, as for ``cts:aggregate``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:avg-aggregate
        """
        expr: XqyExpression = Cts.avg_aggregate(
            range_index=range_index,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def classify(
        self,
        data_nodes: XqyExpression | list[XqyExpression] | None,
        classifier: XqyExpression,
        *,
        options: XqyExpression | None = None,
        training_nodes: XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:classify`` via ``/v1/eval``.

        Classifies a sequence of nodes based on training data.

        Parameters
        ----------
        data_nodes : XqyExpression | list[XqyExpression] | None
            The sequence of nodes to be classified.
        classifier : XqyExpression
            Classifier element, usually produced by ``cts:train`` and possibly stored in
            the database.
        options : XqyExpression | None
            Element in the ``cts:classify`` namespace overriding the options embedded in
            the classifier. Its ``thresholds`` child sets a global threshold and/or
            per-class thresholds (for example from ``cts:thresholds``).
        training_nodes : XqyExpression | list[XqyExpression] | None
            Nodes the classifier was trained on; needed for a supports-form classifier,
            ignored for a weights-form one.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:classify
        """
        expr: XqyExpression = Cts.classify(
            data_nodes=data_nodes,
            classifier=classifier,
            options=options,
            training_nodes=training_nodes,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def cluster(
        self,
        nodes: XqyExpression | list[XqyExpression] | None,
        *,
        options: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:cluster`` via ``/v1/eval``.

        Produces a set of clusters from a sequence of nodes.

        Parameters
        ----------
        nodes : XqyExpression | list[XqyExpression] | None
            The sequence of nodes to cluster.
        options : XqyExpression | None
            Element in the ``cts:cluster`` namespace tuning clustering. Settings cover
            hierarchy depth, label size and excluded label words, minimum and maximum
            cluster counts, overlap, term limit, algorithm (``k-means`` or ``lsi``),
            number of runs and whether to use the database index configuration. Indexing
            options from the ``http://marklogic.com/xdmp/database`` namespace choose the
            terms, as for ``cts:distinctive-terms``. Omitted settings use server
            defaults.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:cluster
        """
        expr: XqyExpression = Cts.cluster(nodes=nodes, options=options)
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def collection_match(
        self,
        pattern: str | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:collection-match`` via ``/v1/eval``.

        Lists entries of the collection lexicon that match a pattern.

        Parameters
        ----------
        pattern : str | XqyExpression
            Wildcard pattern to match.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case and
            diacritic; result order: "ascending", "descending", "frequency-order",
            "item-order"; fragment kinds: "any", "document", "properties", "locks";
            result size: "limit=N", "skip=N", "sample=N", "truncate=N"; scoring:
            "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the result to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:collection-match
        """
        expr: XqyExpression = Cts.collection_match(
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def collections(
        self,
        *,
        start: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:collections`` via ``/v1/eval``.

        Lists the entries of the collection lexicon.

        Parameters
        ----------
        start : str | XqyExpression | None
            First value to return; when absent from the lexicon, the result starts at
            the next value.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; result size: "limit=N", "skip=N",
            "sample=N", "truncate=N"; scoring: "score-logtfidf", "score-logtf",
            "score-simple", "score-random", "score-zero"; evaluation: "checked",
            "unchecked", "too-many-positions-error", "eager", "lazy", "concurrent";
            result format: "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the result to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:collections
        """
        expr: XqyExpression = Cts.collections(
            start=start,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def confidence(
        self,
        *,
        node: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:confidence`` via ``/v1/eval``.

        Gives the confidence of the given node, defaulting to the context node.

        Parameters
        ----------
        node : XqyExpression | None
            Node to evaluate, usually a ``cts:search`` result item.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:confidence
        """
        expr: XqyExpression = Cts.confidence(node=node)
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def contains(
        self,
        nodes: XqyExpression | list[XqyExpression] | None,
        query: str | XqyExpression,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:contains`` via ``/v1/eval``.

        Tests whether at least one of the given values matches the query.

        Parameters
        ----------
        nodes : XqyExpression | list[XqyExpression] | None
            Nodes or atomic values to test; atomic values are turned into text nodes
            first, which raises an error when that conversion fails.
        query : str | XqyExpression
            The query to match.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:contains
        """
        expr: XqyExpression = Cts.contains(nodes=nodes, query=query)
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def correlation(
        self,
        value1: XqyExpression,
        value2: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:correlation`` via ``/v1/eval``.

        Returns the frequency-weighted correlation given a 2-way co-occurrence.

        Parameters
        ----------
        value1 : XqyExpression
            Reference to a numeric range index.
        value2 : XqyExpression
            Reference to a numeric range index.
        options : StringInput
            Aggregate options, as for ``cts:aggregate``.
        query : str | XqyExpression | None
            Restricts the input values to fragments the query selects, as for
            ``cts:aggregate``.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks, as for ``cts:aggregate``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:correlation
        """
        expr: XqyExpression = Cts.correlation(
            value1=value1,
            value2=value2,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def count_aggregate(
        self,
        range_index: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:count-aggregate`` via ``/v1/eval``.

        Returns the count of a value lexicon.

        Parameters
        ----------
        range_index : XqyExpression
            Reference to a range index.
        options : StringInput
            Aggregate options, as for ``cts:aggregate``.
        query : str | XqyExpression | None
            Restricts the input values to fragments the query selects, as for
            ``cts:aggregate``.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks, as for ``cts:aggregate``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:count-aggregate
        """
        expr: XqyExpression = Cts.count_aggregate(
            range_index=range_index,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def covariance(
        self,
        value1: XqyExpression,
        value2: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:covariance`` via ``/v1/eval``.

        Computes the frequency-weighted sample covariance of two co-occurring numeric
        lexicons.

        Parameters
        ----------
        value1 : XqyExpression
            Reference to a numeric range index.
        value2 : XqyExpression
            Reference to a numeric range index.
        options : StringInput
            Aggregate options, as for ``cts:aggregate``.
        query : str | XqyExpression | None
            Restricts the input values to fragments the query selects, as for
            ``cts:aggregate``.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks, as for ``cts:aggregate``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:covariance
        """
        expr: XqyExpression = Cts.covariance(
            value1=value1,
            value2=value2,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def covariance_p(
        self,
        value1: XqyExpression,
        value2: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:covariance-p`` via ``/v1/eval``.

        Computes the frequency-weighted population covariance of two co-occurring
        numeric lexicons.

        Parameters
        ----------
        value1 : XqyExpression
            Reference to a numeric range index.
        value2 : XqyExpression
            Reference to a numeric range index.
        options : StringInput
            Aggregate options, as for ``cts:aggregate``.
        query : str | XqyExpression | None
            Restricts the input values to fragments the query selects, as for
            ``cts:aggregate``.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks, as for ``cts:aggregate``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:covariance-p
        """
        expr: XqyExpression = Cts.covariance_p(
            value1=value1,
            value2=value2,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def deregister(
        self,
        id: int | XqyExpression,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:deregister`` via ``/v1/eval``.

        Deregister a registered query, explicitly releasing the associated
        resources.

        Parameters
        ----------
        id : int | XqyExpression
            A registered query identifier.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:deregister
        """
        expr: XqyExpression = Cts.deregister(id=id)
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def distinctive_terms(
        self,
        nodes: XqyExpression | list[XqyExpression] | None,
        *,
        options: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:distinctive-terms`` via ``/v1/eval``.

        Lists the highest-scoring terms found in the given model nodes.

        Parameters
        ----------
        nodes : XqyExpression | list[XqyExpression] | None
            Model nodes to extract terms from.
        options : XqyExpression | None
            Element in the ``cts:distinctive-terms`` namespace (also accepted by
            ``cts:similar-query``, ``cts:train`` and ``cts:cluster``). Settings limit
            the number of terms, set minimum term value and weight, pick the scoring
            method (``logtfidf``, ``logtf`` or ``simple``), include terms without a
            query, and choose whether the database index configuration supplies the
            defaults. Indexing options in the ``http://marklogic.com/xdmp/database``
            namespace (word, stem, phrase, element, wildcard, character, range and field
            settings) decide which kinds of terms are produced.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:distinctive-terms
        """
        expr: XqyExpression = Cts.distinctive_terms(nodes=nodes, options=options)
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def element_attribute_pair_geospatial_boxes(
        self,
        parent_element_names: str
        | list[str]
        | XqyExpression
        | list[XqyExpression]
        | None,
        latitude_names: StringInput,
        longitude_names: StringInput,
        *,
        latitude_bounds: float
        | list[float]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        longitude_bounds: float
        | list[float]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-attribute-pair-geospatial-boxes`` via ``/v1/eval``.

        Groups the points of an element attribute pair geospatial lexicon into boxes.

        Parameters
        ----------
        parent_element_names : StringInput
            One or more parent element QNames.
        latitude_names : StringInput
            One or more latitude attribute QNames.
        longitude_names : StringInput
            One or more longitude attribute QNames.
        latitude_bounds : FloatInput
            Latitude bucket boundaries, strictly increasing (otherwise an error is
            raised).
        longitude_bounds : FloatInput
            Longitude bucket boundaries, strictly increasing (otherwise an error is
            raised).
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; bucket output:
            "gridded", "empties"; result size: "limit=N", "skip=N", "sample=N",
            "truncate=N"; fragment kinds: "any", "document", "properties", "locks";
            frequency counting: "fragment-frequency", "item-frequency"; index selection:
            "coordinate-system=name", "precision=value"; scoring: "score-logtfidf",
            "score-logtf", "score-simple", "score-random", "score-zero"; evaluation:
            "checked", "unchecked", "too-many-positions-error", "eager", "lazy",
            "concurrent"; result format: "map". The native reference describes each
            option.
        query : str | XqyExpression | None
            Restricts points to fragments the query selects, and frequencies are counted
            over those fragments only. Selection is unfiltered, so a point need only
            occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-pair-geospatial-boxes
        """
        expr: XqyExpression = Cts.element_attribute_pair_geospatial_boxes(
            parent_element_names=parent_element_names,
            latitude_names=latitude_names,
            longitude_names=longitude_names,
            latitude_bounds=latitude_bounds,
            longitude_bounds=longitude_bounds,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def element_attribute_pair_geospatial_value_match(
        self,
        element_names: StringInput,
        latitude_names: StringInput,
        longitude_names: StringInput,
        pattern: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Build an ``element-attribute-pair-geospatial-value-match`` call.

        Lists entries of the element attribute pair geospatial value lexicon that match
        a pattern.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        latitude_names : StringInput
            One or more latitude element QNames.
        longitude_names : StringInput
            One or more longitude element QNames.
        pattern : str | int | float | bool | XqyExpression
            Pattern to match, of the same type as the lexicon.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; index selection:
            "coordinate-system=name", "precision=value"; result size: "limit=N",
            "skip=N", "sample=N", "truncate=N"; scoring: "score-logtfidf",
            "score-logtf", "score-simple", "score-random", "score-zero"; evaluation:
            "checked", "unchecked", "too-many-positions-error", "eager", "lazy",
            "concurrent"; result format: "map". The native reference describes each
            option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-pair-geospatial-value-match
        """
        expr: XqyExpression = Cts.element_attribute_pair_geospatial_value_match(
            element_names=element_names,
            latitude_names=latitude_names,
            longitude_names=longitude_names,
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def element_attribute_pair_geospatial_values(
        self,
        element_names: StringInput,
        latitude_names: StringInput,
        longitude_names: StringInput,
        *,
        start: XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-attribute-pair-geospatial-values`` via ``/v1/eval``.

        Lists the entries of the element-attribute-pair geospatial value lexicon.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        latitude_names : StringInput
            One or more latitude element QNames.
        longitude_names : StringInput
            One or more longitude element QNames.
        start : XqyExpression | None
            First value to return; when absent from the lexicon, the result starts at
            the next value.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; index selection:
            "coordinate-system=name", "precision=value"; result size: "limit=N",
            "skip=N", "sample=N", "truncate=N"; scoring: "score-logtfidf",
            "score-logtf", "score-simple", "score-random", "score-zero"; evaluation:
            "checked", "unchecked", "too-many-positions-error", "eager", "lazy",
            "concurrent"; result format: "map". The native reference describes each
            option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-pair-geospatial-values
        """
        expr: XqyExpression = Cts.element_attribute_pair_geospatial_values(
            element_names=element_names,
            latitude_names=latitude_names,
            longitude_names=longitude_names,
            start=start,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def element_attribute_value_co_occurrences(
        self,
        element_name_1: str | XqyExpression,
        attribute_name_1: str | XqyExpression | None,
        element_name_2: str | XqyExpression,
        attribute_name_2: str | XqyExpression | None,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:element-attribute-value-co-occurrences`` via ``/v1/eval``.

        Lists pairs of element or element-attribute lexicon entries found together in
        one fragment.

        Parameters
        ----------
        element_name_1 : str | XqyExpression
            An element QName.
        attribute_name_1 : str | XqyExpression | None
            Attribute QName; empty selects the element lexicon instead.
        element_name_2 : str | XqyExpression
            An element QName.
        attribute_name_2 : str | XqyExpression | None
            Attribute QName; empty selects the element lexicon instead.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; co-occurrence:
            "ordered", "proximity=N"; fragment kinds: "any", "document", "properties",
            "locks"; frequency counting: "fragment-frequency", "item-frequency"; index
            selection: "type=type", "type-1=type", "type-2=type", "collation=URI",
            "collation-1=URI", "collation-2=URI", "timezone=TZ",
            "coordinate-system=name", "precision=value"; result size: "limit=N",
            "skip=N", "sample=N", "truncate=N"; scoring: "score-logtfidf",
            "score-logtf", "score-simple", "score-random", "score-zero"; evaluation:
            "checked", "unchecked", "too-many-positions-error", "eager", "lazy",
            "concurrent"; result format: "map". The native reference describes each
            option.
        query : str | XqyExpression | None
            Restricts co-occurrences to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered, so a pair need
            only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-value-co-occurrences
        """
        expr: XqyExpression = Cts.element_attribute_value_co_occurrences(
            element_name_1=element_name_1,
            attribute_name_1=attribute_name_1,
            element_name_2=element_name_2,
            attribute_name_2=attribute_name_2,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def element_attribute_value_geospatial_co_occurrences(
        self,
        element_name_1: str | XqyExpression,
        attribute_name_1: str | XqyExpression | None,
        geo_element_name: str | XqyExpression,
        *,
        coord_child_name_1: str | XqyExpression | None = None,
        coord_child_name_2: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Build an ``element-attribute-value-geospatial-co-occurrences`` call.

        Pairs entries of an element-attribute value lexicon with points from a
        geospatial lexicon that occur in the same fragment.

        Parameters
        ----------
        element_name_1 : str | XqyExpression
            Parent element QName of the first (attribute) lexicon.
        attribute_name_1 : str | XqyExpression | None
            Attribute QName under ``element_name_1``.
        geo_element_name : str | XqyExpression
            QName of the second lexicon, which must be geospatial. For child-based
            lexicons give the child QName(s) in ``coord_child_name_*``.
        coord_child_name_1 : str | XqyExpression | None
            Child element, attribute or JSON property of ``geo_element_name`` holding
            the whole point (child lexicon) or the latitude (child pair lexicon); empty
            for other lexicon kinds.
        coord_child_name_2 : str | XqyExpression | None
            Child holding the longitude for a child pair lexicon; empty otherwise.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "geospatial-format=format", "type=type", "collation=URI",
            "coordinate-system=name", "precision=value", "timezone=TZ"; result order:
            "ascending", "descending", "frequency-order", "item-order"; co-occurrence:
            "ordered", "reversed", "proximity=N"; fragment kinds: "any", "document",
            "properties", "locks"; frequency counting: "fragment-frequency",
            "item-frequency"; result size: "limit=N", "skip=N", "sample=N",
            "truncate=N"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts co-occurrences to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered, so a pair need
            only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-value-geospatial-co-occurrences
        """
        expr: XqyExpression = Cts.element_attribute_value_geospatial_co_occurrences(
            element_name_1=element_name_1,
            attribute_name_1=attribute_name_1,
            geo_element_name=geo_element_name,
            coord_child_name_1=coord_child_name_1,
            coord_child_name_2=coord_child_name_2,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def element_attribute_value_match(
        self,
        element_names: StringInput,
        attribute_names: StringInput,
        pattern: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-attribute-value-match`` via ``/v1/eval``.

        Lists entries of the element-attribute value lexicon that match a pattern.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        attribute_names : StringInput
            One or more attribute QNames.
        pattern : str | int | float | bool | XqyExpression
            Pattern to match, of the same type as the lexicon; strings may use
            wildcards.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case and
            diacritic; result order: "ascending", "descending", "frequency-order",
            "item-order"; fragment kinds: "any", "document", "properties", "locks";
            frequency counting: "fragment-frequency", "item-frequency"; index selection:
            "type=type", "collation=URI", "timezone=TZ", "coordinate-system=name",
            "precision=value"; result size: "limit=N", "skip=N", "sample=N",
            "truncate=N"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-value-match
        """
        expr: XqyExpression = Cts.element_attribute_value_match(
            element_names=element_names,
            attribute_names=attribute_names,
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def element_attribute_value_ranges(
        self,
        element_names: StringInput,
        attribute_names: StringInput,
        *,
        bounds: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:element-attribute-value-ranges`` via ``/v1/eval``.

        Groups the entries of the element-attribute value lexicon into buckets.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        attribute_names : StringInput
            One or more attribute QNames.
        bounds : AtomicInput
            Bucket boundaries of the lexicon's type, strictly increasing.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; bucket output:
            "empties"; result size: "limit=N", "skip=N", "sample=N", "truncate=N";
            fragment kinds: "any", "document", "properties", "locks"; frequency
            counting: "fragment-frequency", "item-frequency"; index selection:
            "type=type", "collation=URI", "timezone=TZ", "coordinate-system=name",
            "precision=value"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-value-ranges
        """
        expr: XqyExpression = Cts.element_attribute_value_ranges(
            element_names=element_names,
            attribute_names=attribute_names,
            bounds=bounds,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def element_attribute_values(
        self,
        element_names: StringInput,
        attribute_names: StringInput,
        *,
        start: str | int | float | bool | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-attribute-values`` via ``/v1/eval``.

        Lists the entries of the element-attribute value lexicon.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        attribute_names : StringInput
            One or more attribute QNames.
        start : str | int | float | bool | XqyExpression | None
            First value to return, of the lexicon's type; when absent from the lexicon,
            the result starts at the next value.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; index selection: "type=type",
            "collation=URI", "timezone=TZ", "coordinate-system=name", "precision=value";
            result size: "limit=N", "skip=N", "sample=N", "truncate=N"; scoring:
            "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-values
        """
        expr: XqyExpression = Cts.element_attribute_values(
            element_names=element_names,
            attribute_names=attribute_names,
            start=start,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def element_attribute_word_match(
        self,
        element_names: StringInput,
        attribute_names: StringInput,
        pattern: str | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-attribute-word-match`` via ``/v1/eval``.

        Lists words of the element-attribute word lexicon that match a wildcard pattern.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        attribute_names : StringInput
            One or more attribute QNames.
        pattern : str | XqyExpression
            Wildcard pattern to match.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case and
            diacritic; result order: "ascending", "descending"; fragment kinds: "any",
            "document", "properties", "locks"; index selection: "collation=URI"; result
            size: "limit=N", "skip=N", "sample=N", "truncate=N"; scoring:
            "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "concurrent"; result format: "map". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts words to fragments the query selects. Selection is unfiltered, so
            a word need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-word-match
        """
        expr: XqyExpression = Cts.element_attribute_word_match(
            element_names=element_names,
            attribute_names=attribute_names,
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def element_attribute_words(
        self,
        element_names: StringInput,
        attribute_names: StringInput,
        *,
        start: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-attribute-words`` via ``/v1/eval``.

        Lists the words of the element-attribute word lexicon.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        attribute_names : StringInput
            One or more attribute QNames.
        start : str | XqyExpression | None
            First word to return; when absent from the lexicon, the result starts at the
            next word in lexicon order.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending"; fragment kinds: "any", "document", "properties",
            "locks"; index selection: "collation=URI"; result size: "limit=N", "skip=N",
            "sample=N", "truncate=N"; scoring: "score-logtfidf", "score-logtf",
            "score-simple", "score-random", "score-zero"; evaluation: "checked",
            "unchecked", "too-many-positions-error", "concurrent"; result format: "map".
            The native reference describes each option.
        query : str | XqyExpression | None
            Restricts words to fragments the query selects. Selection is unfiltered, so
            a word need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-words
        """
        expr: XqyExpression = Cts.element_attribute_words(
            element_names=element_names,
            attribute_names=attribute_names,
            start=start,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def element_child_geospatial_boxes(
        self,
        parent_element_names: str
        | list[str]
        | XqyExpression
        | list[XqyExpression]
        | None,
        child_element_names: str
        | list[str]
        | XqyExpression
        | list[XqyExpression]
        | None,
        *,
        latitude_bounds: float
        | list[float]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        longitude_bounds: float
        | list[float]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-child-geospatial-boxes`` via ``/v1/eval``.

        Returns boxes derived from the specified element point lexicon(s).

        Parameters
        ----------
        parent_element_names : StringInput
            One or more element QNames.
        child_element_names : StringInput
            One or more element QNames.
        latitude_bounds : FloatInput
            Latitude bucket boundaries, strictly increasing (otherwise an error is
            raised).
        longitude_bounds : FloatInput
            Longitude bucket boundaries, strictly increasing (otherwise an error is
            raised).
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; bucket output:
            "gridded", "empties"; result size: "limit=N", "skip=N", "sample=N",
            "truncate=N"; fragment kinds: "any", "document", "properties", "locks";
            frequency counting: "fragment-frequency", "item-frequency"; index selection:
            "coordinate-system=name", "precision=value", "type=long-lat-point",
            "type=point"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts points to fragments the query selects, and frequencies are counted
            over those fragments only. Selection is unfiltered, so a point need only
            occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-child-geospatial-boxes
        """
        expr: XqyExpression = Cts.element_child_geospatial_boxes(
            parent_element_names=parent_element_names,
            child_element_names=child_element_names,
            latitude_bounds=latitude_bounds,
            longitude_bounds=longitude_bounds,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def element_child_geospatial_value_match(
        self,
        element_names: StringInput,
        child_names: StringInput,
        pattern: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-child-geospatial-value-match`` via ``/v1/eval``.

        Lists entries of the element child geospatial value lexicon that match a
        pattern.

        Parameters
        ----------
        element_names : StringInput
            Parent element QNames.
        child_names : StringInput
            One or more child element QNames.
        pattern : str | int | float | bool | XqyExpression
            Pattern to match, of the same type as the lexicon.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; index selection:
            "coordinate-system=name", "precision=value", "type=long-lat-point",
            "type=point"; result size: "limit=N", "skip=N", "sample=N", "truncate=N";
            scoring: "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-child-geospatial-value-match
        """
        expr: XqyExpression = Cts.element_child_geospatial_value_match(
            element_names=element_names,
            child_names=child_names,
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def element_child_geospatial_values(
        self,
        element_names: StringInput,
        child_names: StringInput,
        *,
        start: XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-child-geospatial-values`` via ``/v1/eval``.

        Lists the entries of the element-child geospatial value lexicon.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        child_names : StringInput
            One or more child element QNames.
        start : XqyExpression | None
            First value to return; when absent from the lexicon, the result starts at
            the next value.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; index selection:
            "coordinate-system=name", "precision=value", "type=long-lat-point",
            "type=point"; result size: "limit=N", "skip=N", "sample=N", "truncate=N";
            scoring: "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-child-geospatial-values
        """
        expr: XqyExpression = Cts.element_child_geospatial_values(
            element_names=element_names,
            child_names=child_names,
            start=start,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def element_geospatial_boxes(
        self,
        element_names: StringInput,
        *,
        latitude_bounds: float
        | list[float]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        longitude_bounds: float
        | list[float]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-geospatial-boxes`` via ``/v1/eval``.

        Returns boxes derived from the specified element point lexicon(s).

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        latitude_bounds : FloatInput
            Latitude bucket boundaries, strictly increasing (otherwise an error is
            raised).
        longitude_bounds : FloatInput
            Longitude bucket boundaries, strictly increasing (otherwise an error is
            raised).
        options : StringInput
            Native option strings. Options by purpose - result order: "ascending",
            "descending", "frequency-order", "item-order"; bucket output: "gridded",
            "empties"; result size: "limit=N", "skip=N", "sample=N", "truncate=N";
            fragment kinds: "any", "document", "properties", "locks"; frequency
            counting: "fragment-frequency", "item-frequency"; index selection:
            "coordinate-system=name", "precision=value", "type=long-lat-point",
            "type=point"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts points to fragments the query selects, and frequencies are counted
            over those fragments only. Selection is unfiltered, so a point need only
            occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-geospatial-boxes
        """
        expr: XqyExpression = Cts.element_geospatial_boxes(
            element_names=element_names,
            latitude_bounds=latitude_bounds,
            longitude_bounds=longitude_bounds,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def element_geospatial_value_match(
        self,
        element_names: StringInput,
        pattern: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-geospatial-value-match`` via ``/v1/eval``.

        Lists entries of the element geospatial value lexicon that match a pattern.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        pattern : str | int | float | bool | XqyExpression
            Pattern to match, of the same type as the lexicon.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; index selection:
            "coordinate-system=name", "precision=value", "type=long-lat-point",
            "type=point"; result size: "limit=N", "skip=N", "sample=N", "truncate=N";
            scoring: "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-geospatial-value-match
        """
        expr: XqyExpression = Cts.element_geospatial_value_match(
            element_names=element_names,
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def element_geospatial_values(
        self,
        element_names: StringInput,
        *,
        start: XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-geospatial-values`` via ``/v1/eval``.

        Lists the entries of the element geospatial value lexicon.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        start : XqyExpression | None
            First value to return; when absent from the lexicon, the result starts at
            the next value.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; index selection:
            "coordinate-system=name", "precision=value", "type=long-lat-point",
            "type=point"; result size: "limit=N", "skip=N", "sample=N", "truncate=N";
            scoring: "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-geospatial-values
        """
        expr: XqyExpression = Cts.element_geospatial_values(
            element_names=element_names,
            start=start,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def element_pair_geospatial_boxes(
        self,
        parent_element_names: str
        | list[str]
        | XqyExpression
        | list[XqyExpression]
        | None,
        latitude_names: StringInput,
        longitude_names: StringInput,
        *,
        latitude_bounds: float
        | list[float]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        longitude_bounds: float
        | list[float]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-pair-geospatial-boxes`` via ``/v1/eval``.

        Returns boxes derived from the specified element point lexicon(s).

        Parameters
        ----------
        parent_element_names : StringInput
            One or more element QNames.
        latitude_names : StringInput
            One or more element QNames.
        longitude_names : StringInput
            One or more element QNames.
        latitude_bounds : FloatInput
            Latitude bucket boundaries, strictly increasing (otherwise an error is
            raised).
        longitude_bounds : FloatInput
            Longitude bucket boundaries, strictly increasing (otherwise an error is
            raised).
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; bucket output:
            "gridded", "empties"; result size: "limit=N", "skip=N", "sample=N",
            "truncate=N"; fragment kinds: "any", "document", "properties", "locks";
            frequency counting: "fragment-frequency", "item-frequency"; index selection:
            "coordinate-system=name", "precision=value"; scoring: "score-logtfidf",
            "score-logtf", "score-simple", "score-random", "score-zero"; evaluation:
            "checked", "unchecked", "too-many-positions-error", "eager", "lazy",
            "concurrent"; result format: "map". The native reference describes each
            option.
        query : str | XqyExpression | None
            Restricts points to fragments the query selects, and frequencies are counted
            over those fragments only. Selection is unfiltered, so a point need only
            occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-pair-geospatial-boxes
        """
        expr: XqyExpression = Cts.element_pair_geospatial_boxes(
            parent_element_names=parent_element_names,
            latitude_names=latitude_names,
            longitude_names=longitude_names,
            latitude_bounds=latitude_bounds,
            longitude_bounds=longitude_bounds,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def element_pair_geospatial_value_match(
        self,
        element_names: StringInput,
        latitude_names: StringInput,
        longitude_names: StringInput,
        pattern: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-pair-geospatial-value-match`` via ``/v1/eval``.

        Lists entries of the element pair geospatial value lexicon that match a pattern.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        latitude_names : StringInput
            One or more latitude element QNames.
        longitude_names : StringInput
            One or more longitude element QNames.
        pattern : str | int | float | bool | XqyExpression
            Pattern to match, of the same type as the lexicon.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; index selection:
            "coordinate-system=name", "precision=value"; result size: "limit=N",
            "skip=N", "sample=N", "truncate=N"; scoring: "score-logtfidf",
            "score-logtf", "score-simple", "score-random", "score-zero"; evaluation:
            "checked", "unchecked", "too-many-positions-error", "eager", "lazy",
            "concurrent"; result format: "map". The native reference describes each
            option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-pair-geospatial-value-match
        """
        expr: XqyExpression = Cts.element_pair_geospatial_value_match(
            element_names=element_names,
            latitude_names=latitude_names,
            longitude_names=longitude_names,
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def element_pair_geospatial_values(
        self,
        element_names: StringInput,
        latitude_names: StringInput,
        longitude_names: StringInput,
        *,
        start: XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-pair-geospatial-values`` via ``/v1/eval``.

        Lists the entries of the element-pair geospatial value lexicon.

        Parameters
        ----------
        element_names : StringInput
            QNames of the elements that contain the latitude and longitude children.
        latitude_names : StringInput
            One or more latitude element QNames.
        longitude_names : StringInput
            One or more longitude element QNames.
        start : XqyExpression | None
            First value to return; when absent from the lexicon, the result starts at
            the next value.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; index selection:
            "coordinate-system=name", "precision=value"; result size: "limit=N",
            "skip=N", "sample=N", "truncate=N"; scoring: "score-logtfidf",
            "score-logtf", "score-simple", "score-random", "score-zero"; evaluation:
            "checked", "unchecked", "too-many-positions-error", "eager", "lazy",
            "concurrent"; result format: "map". The native reference describes each
            option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-pair-geospatial-values
        """
        expr: XqyExpression = Cts.element_pair_geospatial_values(
            element_names=element_names,
            latitude_names=latitude_names,
            longitude_names=longitude_names,
            start=start,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def element_value_co_occurrences(
        self,
        element_name_1: str | XqyExpression,
        element_name_2: str | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:element-value-co-occurrences`` via ``/v1/eval``.

        Lists pairs of element value lexicon entries found together in one fragment.

        Parameters
        ----------
        element_name_1 : str | XqyExpression
            An element QName.
        element_name_2 : str | XqyExpression
            An element QName.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; co-occurrence:
            "ordered", "proximity=N"; fragment kinds: "any", "document", "properties",
            "locks"; frequency counting: "fragment-frequency", "item-frequency"; index
            selection: "type=type", "type-1=type", "type-2=type", "collation=URI",
            "collation-1=URI", "collation-2=URI", "timezone=TZ",
            "coordinate-system=name", "precision=value"; result size: "limit=N",
            "skip=N", "sample=N", "truncate=N"; scoring: "score-logtfidf",
            "score-logtf", "score-simple", "score-random", "score-zero"; evaluation:
            "checked", "unchecked", "too-many-positions-error", "eager", "lazy",
            "concurrent"; result format: "map". The native reference describes each
            option.
        query : str | XqyExpression | None
            Restricts co-occurrences to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered, so a pair need
            only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-value-co-occurrences
        """
        expr: XqyExpression = Cts.element_value_co_occurrences(
            element_name_1=element_name_1,
            element_name_2=element_name_2,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def element_value_geospatial_co_occurrences(
        self,
        element_name_1: str | XqyExpression,
        geo_element_name: str | XqyExpression,
        *,
        coord_child_name_1: str | XqyExpression | None = None,
        coord_child_name_2: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:element-value-geospatial-co-occurrences`` via ``/v1/eval``.

        Pairs entries of an element value lexicon with points from a geospatial lexicon
        that occur in the same fragment.

        Parameters
        ----------
        element_name_1 : str | XqyExpression
            QName of the first lexicon; if geospatial it must be a plain element
            geospatial lexicon (prefer ``cts:geospatial-co-occurrences`` for two
            geospatial lexicons).
        geo_element_name : str | XqyExpression
            QName of the second lexicon, which must be geospatial. For child-based
            lexicons give the child QName(s) in ``coord_child_name_*``.
        coord_child_name_1 : str | XqyExpression | None
            Child element, attribute or JSON property of ``geo_element_name`` holding
            the whole point (child lexicon) or the latitude (child pair lexicon); empty
            for other lexicon kinds.
        coord_child_name_2 : str | XqyExpression | None
            Child holding the longitude for a child pair lexicon; empty otherwise.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "geospatial-format=format", "type=type", "type-2=type",
            "collation=URI", "coordinate-system=name", "precision=value", "timezone=TZ";
            result order: "ascending", "descending", "frequency-order", "item-order";
            co-occurrence: "ordered", "reversed", "proximity=N"; fragment kinds: "any",
            "document", "properties", "locks"; frequency counting: "fragment-frequency",
            "item-frequency"; result size: "limit=N", "skip=N", "sample=N",
            "truncate=N"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts co-occurrences to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered, so a pair need
            only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-value-geospatial-co-occurrences
        """
        expr: XqyExpression = Cts.element_value_geospatial_co_occurrences(
            element_name_1=element_name_1,
            geo_element_name=geo_element_name,
            coord_child_name_1=coord_child_name_1,
            coord_child_name_2=coord_child_name_2,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def element_value_match(
        self,
        element_names: StringInput,
        pattern: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-value-match`` via ``/v1/eval``.

        Lists entries of the element value lexicon that match a pattern.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        pattern : str | int | float | bool | XqyExpression
            Pattern to match, of the same type as the lexicon; strings may use
            wildcards.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case and
            diacritic; result order: "ascending", "descending", "frequency-order",
            "item-order"; fragment kinds: "any", "document", "properties", "locks";
            frequency counting: "fragment-frequency", "item-frequency"; index selection:
            "type=type", "collation=URI", "timezone=TZ", "coordinate-system=name",
            "precision=value"; result size: "limit=N", "skip=N", "sample=N",
            "truncate=N"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-value-match
        """
        expr: XqyExpression = Cts.element_value_match(
            element_names=element_names,
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def element_value_ranges(
        self,
        element_names: StringInput,
        *,
        bounds: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:element-value-ranges`` via ``/v1/eval``.

        Groups the entries of the element value lexicon into buckets.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        bounds : AtomicInput
            Bucket boundaries of the lexicon's type, strictly increasing (otherwise an
            error is raised).
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; bucket output:
            "empties"; result size: "limit=N", "skip=N", "sample=N", "truncate=N";
            fragment kinds: "any", "document", "properties", "locks"; frequency
            counting: "fragment-frequency", "item-frequency"; index selection:
            "type=type", "collation=URI", "timezone=TZ", "coordinate-system=name",
            "precision=value"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-value-ranges
        """
        expr: XqyExpression = Cts.element_value_ranges(
            element_names=element_names,
            bounds=bounds,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def element_values(
        self,
        element_names: StringInput,
        *,
        start: str | int | float | bool | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-values`` via ``/v1/eval``.

        Lists the entries of the element value lexicon.

        Parameters
        ----------
        element_names : StringInput
            Element QNames; all their lexicons must share one value type.
        start : str | int | float | bool | XqyExpression | None
            First value to return, of the lexicon's type; when absent from the lexicon,
            the result starts at the next value.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; index selection: "type=type",
            "collation=URI", "timezone=TZ", "coordinate-system=name", "precision=value";
            result size: "limit=N", "skip=N", "sample=N", "truncate=N"; scoring:
            "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-values
        """
        expr: XqyExpression = Cts.element_values(
            element_names=element_names,
            start=start,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def element_walk(
        self,
        node: XqyExpression,
        element: StringInput,
        expr: XqyExpression | list[XqyExpression] | None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:element-walk`` via ``/v1/eval``.

        Copies the node, substituting the result of an expression for each matching
        element.

        Parameters
        ----------
        node : XqyExpression
            Document or element node to process (text nodes are not accepted).
        element : StringInput
            The name of elements to replace.
        expr : XqyExpression | list[XqyExpression] | None
            Replacement expression evaluated per match; it can refer to ``$cts:node``
            and ``$cts:action``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-walk
        """
        operation = Cts.element_walk(node=node, element=element, expr=expr)
        return self._execute_native(
            operation,
            **_execution_options(self._namespaces, kwargs),
        )

    def element_word_match(
        self,
        element_names: StringInput,
        pattern: str | XqyExpression | None,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-word-match`` via ``/v1/eval``.

        Lists words of the element word lexicon that match a wildcard pattern.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        pattern : str | XqyExpression | None
            Wildcard pattern to match.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case and
            diacritic; result order: "ascending", "descending"; fragment kinds: "any",
            "document", "properties", "locks"; index selection: "collation=URI"; result
            size: "limit=N", "skip=N", "sample=N", "truncate=N"; scoring:
            "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "concurrent"; result format: "map". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts words to fragments the query selects. Selection is unfiltered, so
            a word need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-word-match
        """
        expr: XqyExpression = Cts.element_word_match(
            element_names=element_names,
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def element_words(
        self,
        element_names: StringInput,
        *,
        start: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-words`` via ``/v1/eval``.

        Lists the words of the element word lexicon.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        start : str | XqyExpression | None
            First word to return; when absent from the lexicon, the result starts at the
            next word in lexicon order.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending"; fragment kinds: "any", "document", "properties",
            "locks"; index selection: "collation=URI"; result size: "limit=N", "skip=N",
            "sample=N", "truncate=N"; scoring: "score-logtfidf", "score-logtf",
            "score-simple", "score-random", "score-zero"; evaluation: "checked",
            "unchecked", "too-many-positions-error", "concurrent"; result format: "map".
            The native reference describes each option.
        query : str | XqyExpression | None
            Restricts words to fragments the query selects. Selection is unfiltered, so
            a word need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-words
        """
        expr: XqyExpression = Cts.element_words(
            element_names=element_names,
            start=start,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def entity_dictionary_get(
        self,
        uri: str | XqyExpression,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:entity-dictionary-get`` via ``/v1/eval``.

        Retrieve an entity dictionary previously cached in the database.

        Parameters
        ----------
        uri : str | XqyExpression
            URI of a previously saved entity dictionary.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:entity-dictionary-get
        """
        expr: XqyExpression = Cts.entity_dictionary_get(uri=uri)
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def entity_highlight(
        self,
        node: XqyExpression,
        expr: XqyExpression | list[XqyExpression] | None,
        *,
        dict: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:entity-highlight`` via ``/v1/eval``.

        Copies the node, substituting the result of an expression for each recognized
        entity.

        Parameters
        ----------
        node : XqyExpression
            Document or element node to process (text nodes are not accepted).
        expr : XqyExpression | list[XqyExpression] | None
            Replacement expression evaluated per entity; it can refer to the ``$cts:*``
            match variables (text, node, entity type, normalized text, start, action).
        dict : XqyExpression | None
            Entity dictionary used to recognize entities; there is currently no default,
            so pass one.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:entity-highlight
        """
        operation = Cts.entity_highlight(node=node, expr=expr, dict=dict)
        return self._execute_native(
            operation,
            **_execution_options(self._namespaces, kwargs),
        )

    def entity_walk(
        self,
        node: XqyExpression,
        expr: XqyExpression | list[XqyExpression] | None,
        *,
        dict: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:entity-walk`` via ``/v1/eval``.

        Visits each recognized entity in a document or element and evaluates an
        expression for it.

        Parameters
        ----------
        node : XqyExpression
            Document or element node to process (text nodes are not accepted).
        expr : XqyExpression | list[XqyExpression] | None
            Expression evaluated per entity; it can refer to the ``$cts:*`` match
            variables (text, node, entity type, normalized text, entity ID, start,
            action).
        dict : XqyExpression | None
            Entity dictionary used to recognize entities; there is currently no default,
            so pass one.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:entity-walk
        """
        operation = Cts.entity_walk(node=node, expr=expr, dict=dict)
        return self._execute_native(
            operation,
            **_execution_options(self._namespaces, kwargs),
        )

    def field_value_co_occurrences(
        self,
        field_name_1: str | XqyExpression,
        field_name_2: str | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:field-value-co-occurrences`` via ``/v1/eval``.

        Lists pairs of field value lexicon entries found together in one fragment.

        Parameters
        ----------
        field_name_1 : str | XqyExpression
            A string.
        field_name_2 : str | XqyExpression
            A string.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; co-occurrence:
            "ordered", "proximity=N"; fragment kinds: "any", "document", "properties",
            "locks"; frequency counting: "fragment-frequency", "item-frequency"; index
            selection: "type=type", "type-1=type", "type-2=type", "collation=URI",
            "collation-1=URI", "collation-2=URI", "timezone=TZ",
            "coordinate-system=name", "precision=value"; result size: "limit=N",
            "skip=N", "sample=N", "truncate=N"; scoring: "score-logtfidf",
            "score-logtf", "score-simple", "score-random", "score-zero"; evaluation:
            "checked", "unchecked", "too-many-positions-error", "eager", "lazy",
            "concurrent"; result format: "map". The native reference describes each
            option.
        query : str | XqyExpression | None
            Restricts co-occurrences to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered, so a pair need
            only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:field-value-co-occurrences
        """
        expr: XqyExpression = Cts.field_value_co_occurrences(
            field_name_1=field_name_1,
            field_name_2=field_name_2,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def field_value_match(
        self,
        field_names: StringInput,
        pattern: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:field-value-match`` via ``/v1/eval``.

        Lists entries of the field value lexicon that match a pattern.

        Parameters
        ----------
        field_names : StringInput
            One or more field names.
        pattern : str | int | float | bool | XqyExpression
            Pattern to match, of the same type as the lexicon; strings may use
            wildcards.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case and
            diacritic; result order: "ascending", "descending", "frequency-order",
            "item-order"; fragment kinds: "any", "document", "properties", "locks";
            frequency counting: "fragment-frequency", "item-frequency"; index selection:
            "type=type", "collation=URI", "timezone=TZ", "coordinate-system=name",
            "precision=value"; result size: "limit=N", "skip=N", "sample=N",
            "truncate=N"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:field-value-match
        """
        expr: XqyExpression = Cts.field_value_match(
            field_names=field_names,
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def field_value_ranges(
        self,
        field_names: StringInput,
        *,
        bounds: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:field-value-ranges`` via ``/v1/eval``.

        Groups the entries of the field value lexicon into buckets.

        Parameters
        ----------
        field_names : StringInput
            One or more field names.
        bounds : AtomicInput
            Bucket boundaries of the lexicon's type, strictly increasing (otherwise an
            error is raised).
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; bucket output:
            "empties"; result size: "limit=N", "skip=N", "sample=N", "truncate=N";
            fragment kinds: "any", "document", "properties", "locks"; frequency
            counting: "fragment-frequency", "item-frequency"; index selection:
            "type=type", "collation=URI", "timezone=TZ", "coordinate-system=name",
            "precision=value"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:field-value-ranges
        """
        expr: XqyExpression = Cts.field_value_ranges(
            field_names=field_names,
            bounds=bounds,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def field_values(
        self,
        field_names: StringInput,
        *,
        start: str | int | float | bool | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:field-values`` via ``/v1/eval``.

        Lists the entries of the field value lexicon.

        Parameters
        ----------
        field_names : StringInput
            One or more field names.
        start : str | int | float | bool | XqyExpression | None
            First value to return, of the lexicon's type; when absent from the lexicon,
            the result starts at the next value.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; index selection: "type=type",
            "collation=URI", "timezone=TZ"; result size: "limit=N", "skip=N",
            "sample=N", "truncate=N"; scoring: "score-logtfidf", "score-logtf",
            "score-simple", "score-random", "score-zero"; evaluation: "checked",
            "unchecked", "too-many-positions-error", "eager", "lazy", "concurrent";
            result format: "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:field-values
        """
        expr: XqyExpression = Cts.field_values(
            field_names=field_names,
            start=start,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def field_word_match(
        self,
        field_names: StringInput,
        pattern: str | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:field-word-match`` via ``/v1/eval``.

        Lists words of the field word lexicon that match a wildcard pattern.

        Parameters
        ----------
        field_names : StringInput
            One or more field names.
        pattern : str | XqyExpression
            Wildcard pattern to match.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case and
            diacritic; result order: "ascending", "descending"; fragment kinds: "any",
            "document", "properties", "locks"; index selection: "collation=URI"; result
            size: "limit=N", "skip=N", "sample=N", "truncate=N"; scoring:
            "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "concurrent"; result format: "map". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts words to fragments the query selects. Selection is unfiltered, so
            a word need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:field-word-match
        """
        expr: XqyExpression = Cts.field_word_match(
            field_names=field_names,
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def field_words(
        self,
        field_names: StringInput,
        *,
        start: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:field-words`` via ``/v1/eval``.

        Lists the words of the field word lexicon.

        Parameters
        ----------
        field_names : StringInput
            One or more field names.
        start : str | XqyExpression | None
            First word to return; when absent from the lexicon, the result starts at the
            next word in lexicon order.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending"; fragment kinds: "any", "document", "properties",
            "locks"; index selection: "collation=URI"; result size: "limit=N", "skip=N",
            "sample=N", "truncate=N"; scoring: "score-logtfidf", "score-logtf",
            "score-simple", "score-random", "score-zero"; evaluation: "checked",
            "unchecked", "too-many-positions-error", "concurrent"; result format: "map".
            The native reference describes each option.
        query : str | XqyExpression | None
            Restricts words to fragments the query selects. Selection is unfiltered, so
            a word need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:field-words
        """
        expr: XqyExpression = Cts.field_words(
            field_names=field_names,
            start=start,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def fitness(
        self,
        *,
        node: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:fitness`` via ``/v1/eval``.

        Gives the fitness of the given node, defaulting to the context node.

        Parameters
        ----------
        node : XqyExpression | None
            Node to evaluate, usually a ``cts:search`` result item.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:fitness
        """
        expr: XqyExpression = Cts.fitness(node=node)
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def frequency(
        self,
        value: XqyExpression,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:frequency`` via ``/v1/eval``.

        Gives how often a value returned by a lexicon lookup occurs.

        Parameters
        ----------
        value : XqyExpression
            Value returned by a lexicon function such as ``cts:values`` or
            ``cts:words``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:frequency
        """
        expr: XqyExpression = Cts.frequency(value=value)
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def geospatial_boxes(
        self,
        geo_indexes: XqyExpression | list[XqyExpression] | None,
        *,
        latitude_bounds: float
        | list[float]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        longitude_bounds: float
        | list[float]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:geospatial-boxes`` via ``/v1/eval``.

        Returns boxes derived from the specified point lexicon(s).

        Parameters
        ----------
        geo_indexes : XqyExpression | list[XqyExpression] | None
            A sequence of references to geospatial indexes.
        latitude_bounds : FloatInput
            Latitude bucket boundaries, strictly increasing (otherwise an error is
            raised).
        longitude_bounds : FloatInput
            Longitude bucket boundaries, strictly increasing (otherwise an error is
            raised).
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; bucket output:
            "gridded", "empties"; result size: "limit=N", "skip=N", "sample=N",
            "truncate=N"; fragment kinds: "any", "document", "properties", "locks";
            frequency counting: "fragment-frequency", "item-frequency"; index selection:
            "coordinate-system=name", "precision=value", "type=long-lat-point",
            "type=point"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent", "map". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts points to fragments the query selects, and frequencies are counted
            over those fragments only. Selection is unfiltered, so a point need only
            occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:geospatial-boxes
        """
        expr: XqyExpression = Cts.geospatial_boxes(
            geo_indexes=geo_indexes,
            latitude_bounds=latitude_bounds,
            longitude_bounds=longitude_bounds,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def geospatial_co_occurrences(
        self,
        geo_element_name_1: str | XqyExpression,
        geo_element_name_2: str | XqyExpression,
        *,
        child_1_name_1: str | XqyExpression | None = None,
        child_1_name_2: str | XqyExpression | None = None,
        child_2_name_1: str | XqyExpression | None = None,
        child_2_name_2: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:geospatial-co-occurrences`` via ``/v1/eval``.

        Find value co-occurrences from two geospatial lexicons.

        Parameters
        ----------
        geo_element_name_1 : str | XqyExpression
            QName of the first lexicon, which must be geospatial. For child-based
            lexicons give the child QName(s) in ``child_1_name_*``.
        geo_element_name_2 : str | XqyExpression
            QName of the second lexicon, which must be geospatial. For child-based
            lexicons give the child QName(s) in ``child_2_name_*``.
        child_1_name_1 : str | XqyExpression | None
            Child of ``geo_element_name_1`` holding the whole point (child lexicon) or
            the latitude (child pair lexicon); empty otherwise.
        child_1_name_2 : str | XqyExpression | None
            Longitude child of ``geo_element_name_1`` for a child pair lexicon; empty
            otherwise.
        child_2_name_1 : str | XqyExpression | None
            Child of ``geo_element_name_2`` holding the whole point (child lexicon) or
            the latitude (child pair lexicon); empty otherwise.
        child_2_name_2 : str | XqyExpression | None
            Longitude child of ``geo_element_name_2`` for a child pair lexicon; empty
            otherwise.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "geospatial-format=format", "geospatial-format-1=format",
            "geospatial-format-2=format", "coordinate-system=name",
            "coordinate-system-1=string", "coordinate-system-2=string"; result order:
            "ascending", "descending", "frequency-order", "item-order"; co-occurrence:
            "ordered", "reversed", "proximity=N"; fragment kinds: "any", "document",
            "properties", "locks"; frequency counting: "fragment-frequency",
            "item-frequency"; result size: "limit=N", "skip=N", "sample=N",
            "truncate=N"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent", "map". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts co-occurrences to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered, so a pair need
            only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:geospatial-co-occurrences
        """
        expr: XqyExpression = Cts.geospatial_co_occurrences(
            geo_element_name_1=geo_element_name_1,
            geo_element_name_2=geo_element_name_2,
            child_1_name_1=child_1_name_1,
            child_1_name_2=child_1_name_2,
            child_2_name_1=child_2_name_1,
            child_2_name_2=child_2_name_2,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def highlight(
        self,
        node: XqyExpression,
        query: str | XqyExpression,
        expr: XqyExpression | list[XqyExpression] | None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:highlight`` via ``/v1/eval``.

        Copies the node, substituting the result of an expression for each text match of
        the query.

        Parameters
        ----------
        node : XqyExpression
            Document or element node to process (text nodes are not accepted).
        query : str | XqyExpression
            Query whose text matches are processed; a plain string acts as a word query.
        expr : XqyExpression | list[XqyExpression] | None
            Replacement expression evaluated per match; it can refer to the ``$cts:*``
            match variables (text, node, queries, start, action).
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:highlight
        """
        operation = Cts.highlight(node=node, query=query, expr=expr)
        return self._execute_native(
            operation,
            **_execution_options(self._namespaces, kwargs),
        )

    def json_property_word_match(
        self,
        property_names: StringInput,
        pattern: str | XqyExpression | None,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:json-property-word-match`` via ``/v1/eval``.

        Lists words of the JSON property word lexicon that match a wildcard pattern.

        Parameters
        ----------
        property_names : StringInput
            One or more property names.
        pattern : str | XqyExpression | None
            Wildcard pattern to match.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case and
            diacritic; result order: "ascending", "descending"; fragment kinds: "any",
            "document", "properties", "locks"; index selection: "collation=URI"; result
            size: "limit=N", "skip=N", "sample=N", "truncate=N"; scoring:
            "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "concurrent", "map". The native reference
            describes each option.
        query : str | XqyExpression | None
            Restricts words to fragments the query selects. Selection is unfiltered, so
            a word need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:json-property-word-match
        """
        expr: XqyExpression = Cts.json_property_word_match(
            property_names=property_names,
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def json_property_words(
        self,
        property_names: StringInput,
        *,
        start: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:json-property-words`` via ``/v1/eval``.

        Lists the words of the JSON property word lexicon.

        Parameters
        ----------
        property_names : StringInput
            One or more property names.
        start : str | XqyExpression | None
            First word to return; when absent from the lexicon, the result starts at the
            next word in lexicon order.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending"; fragment kinds: "any", "document", "properties",
            "locks"; index selection: "collation=URI"; result size: "limit=N", "skip=N",
            "sample=N", "truncate=N"; scoring: "score-logtfidf", "score-logtf",
            "score-simple", "score-random", "score-zero"; evaluation: "checked",
            "unchecked", "too-many-positions-error", "concurrent", "map". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts words to fragments the query selects. Selection is unfiltered, so
            a word need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:json-property-words
        """
        expr: XqyExpression = Cts.json_property_words(
            property_names=property_names,
            start=start,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def linear_model(
        self,
        values: XqyExpression | list[XqyExpression] | None,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:linear-model`` via ``/v1/eval``.

        Returns a linear model that fits the frequency-weighted data set.

        Parameters
        ----------
        values : XqyExpression | list[XqyExpression] | None
            Exactly two numeric range index references; any other count yields an empty
            result.
        options : StringInput
            Aggregate options, as for ``cts:aggregate``.
        query : str | XqyExpression | None
            Restricts the input values to fragments the query selects, as for
            ``cts:aggregate``.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks, as for ``cts:aggregate``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:linear-model
        """
        expr: XqyExpression = Cts.linear_model(
            values=values,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def match_regions(
        self,
        range_indexes: XqyExpression | list[XqyExpression] | None,
        operation: str | XqyExpression,
        regions: XqyExpression | list[XqyExpression] | None,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:match-regions`` via ``/v1/eval``.

        Locates regions in documents that relate spatially to the given regions.

        Parameters
        ----------
        range_indexes : XqyExpression | list[XqyExpression] | None
            Range indexes holding serialized regions to compare.
        operation : str | XqyExpression
            Spatial relationship to test: contains, covered-by, covers, crosses,
            disjoint, equals, intersects, overlaps, touches or within.
        regions : XqyExpression | list[XqyExpression] | None
            Regions to compare with; a relationship with any one is enough.
        options : StringInput
            Native option strings. Options by purpose - index selection:
            "coordinate-system=value", "precision=value"; distance units: "units=value";
            result format: "strings"; fragment kinds: "any", "document", "properties",
            "locks"; frequency counting: "fragment-frequency", "item-frequency";
            evaluation: "checked", "unchecked", "too-many-positions-error",
            "concurrent". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the comparison to fragments the query selects, which also scope
            the frequencies. Selection is unfiltered.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:match-regions
        """
        expr: XqyExpression = Cts.match_regions(
            range_indexes=range_indexes,
            operation=operation,
            regions=regions,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def max(
        self,
        range_index: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:max`` via ``/v1/eval``.

        Returns the maximal value given a value lexicon.

        Parameters
        ----------
        range_index : XqyExpression
            Reference to a range index.
        options : StringInput
            Aggregate options, as for ``cts:aggregate``.
        query : str | XqyExpression | None
            Restricts the input values to fragments the query selects, as for
            ``cts:aggregate``.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks, as for ``cts:aggregate``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:max
        """
        expr: XqyExpression = Cts.max(
            range_index=range_index,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def median(
        self,
        arg: FloatInput,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:median`` via ``/v1/eval``.

        Returns a frequency-weighted median of a sequence.

        Parameters
        ----------
        arg : FloatInput
            Values to evaluate, normally obtained from a lexicon lookup.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:median
        """
        expr: XqyExpression = Cts.median(arg=arg)
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def min(
        self,
        range_index: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:min`` via ``/v1/eval``.

        Returns the minimal value given a value lexicon.

        Parameters
        ----------
        range_index : XqyExpression
            Reference to a range index.
        options : StringInput
            Aggregate options, as for ``cts:aggregate``.
        query : str | XqyExpression | None
            Restricts the input values to fragments the query selects, as for
            ``cts:aggregate``.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks, as for ``cts:aggregate``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:min
        """
        expr: XqyExpression = Cts.min(
            range_index=range_index,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def part_of_speech(
        self,
        token: XqyExpression,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:part-of-speech`` via ``/v1/eval``.

        Returns the part of speech for a cts:token, if any.

        Parameters
        ----------
        token : XqyExpression
            A token, as returned from cts:tokenize .
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:part-of-speech
        """
        expr: XqyExpression = Cts.part_of_speech(token=token)
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def percent_rank(
        self,
        arg: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None,
        value: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:percent-rank`` via ``/v1/eval``.

        Gives a value's rank within a data set as a percentage.

        Parameters
        ----------
        arg : AtomicInput
            The sequence of values.
        value : str | int | float | bool | XqyExpression
            The value to be "ranked".
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending" (default), "descending"; index selection: "collation=URI",
            "coordinate-system=name". The native reference describes each option.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:percent-rank
        """
        expr: XqyExpression = Cts.percent_rank(arg=arg, value=value, options=options)
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def percentile(
        self,
        arg: FloatInput,
        p: FloatInput,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:percentile`` via ``/v1/eval``.

        Computes the value at each requested percentage of the data set.

        Parameters
        ----------
        arg : FloatInput
            Values to evaluate, normally obtained from a lexicon lookup.
        p : FloatInput
            The sequence of percentage(s).
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:percentile
        """
        expr: XqyExpression = Cts.percentile(arg=arg, p=p)
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def period_compare(
        self,
        period_1: XqyExpression,
        operator: str | XqyExpression,
        period_2: XqyExpression,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:period-compare`` via ``/v1/eval``.

        Compares two periods using the specified comparison operator.

        Parameters
        ----------
        period_1 : XqyExpression
            The first period to compare.
        operator : str | XqyExpression
            A comparison operator.
        period_2 : XqyExpression
            The second period to compare against the first.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:period-compare
        """
        expr: XqyExpression = Cts.period_compare(
            period_1=period_1,
            operator=operator,
            period_2=period_2,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def quality(
        self,
        *,
        node: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:quality`` via ``/v1/eval``.

        Gives the quality of the given node, defaulting to the context node.

        Parameters
        ----------
        node : XqyExpression | None
            Node to evaluate, usually a ``cts:search`` result item.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:quality
        """
        expr: XqyExpression = Cts.quality(node=node)
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def rank(
        self,
        arg: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None,
        value: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:rank`` via ``/v1/eval``.

        Gives a value's position within a data set.

        Parameters
        ----------
        arg : AtomicInput
            The sequence of values.
        value : str | int | float | bool | XqyExpression
            The value to be "ranked".
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending" (default), "descending"; index selection: "collation=URI",
            "coordinate-system=name". The native reference describes each option.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:rank
        """
        expr: XqyExpression = Cts.rank(arg=arg, value=value, options=options)
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def register(
        self,
        query: str | XqyExpression,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:register`` via ``/v1/eval``.

        Register a query for later use.

        Parameters
        ----------
        query : str | XqyExpression
            A query to register.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:register
        """
        expr: XqyExpression = Cts.register(query=query)
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def relevance_info(
        self,
        *,
        node: XqyExpression | None = None,
        output_kind: str | XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:relevance-info`` via ``/v1/eval``.

        Return the relevance score computation report for a node.

        Parameters
        ----------
        node : XqyExpression | None
            Node to evaluate, usually a ``cts:search`` result item; defaults to the
            context node.
        output_kind : str | XqyExpression | None
            Result shape: "element" (default, XML) or "object" (map).
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:relevance-info
        """
        expr: XqyExpression = Cts.relevance_info(node=node, output_kind=output_kind)
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def remainder(
        self,
        *,
        node: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:remainder`` via ``/v1/eval``.

        Estimates how many results remain from the given node (default: context node)
        onward.

        Parameters
        ----------
        node : XqyExpression | None
            Node to evaluate, usually a ``cts:search`` result; for the first result the
            estimate covers the whole search.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:remainder
        """
        expr: XqyExpression = Cts.remainder(node=node)
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def score(
        self,
        *,
        node: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:score`` via ``/v1/eval``.

        Gives the score of the given node, defaulting to the context node.

        Parameters
        ----------
        node : XqyExpression | None
            Node to evaluate, usually a ``cts:search`` result item.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:score
        """
        expr: XqyExpression = Cts.score(node=node)
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def stddev(
        self,
        range_index: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:stddev`` via ``/v1/eval``.

        Computes the frequency-weighted sample standard deviation of a value lexicon.

        Parameters
        ----------
        range_index : XqyExpression
            Reference to a numeric range index.
        options : StringInput
            Aggregate options, as for ``cts:aggregate``.
        query : str | XqyExpression | None
            Restricts the input values to fragments the query selects, as for
            ``cts:aggregate``.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks, as for ``cts:aggregate``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:stddev
        """
        expr: XqyExpression = Cts.stddev(
            range_index=range_index,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def stddev_p(
        self,
        range_index: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:stddev-p`` via ``/v1/eval``.

        Computes the frequency-weighted standard deviation of the population of a value
        lexicon.

        Parameters
        ----------
        range_index : XqyExpression
            Reference to a numeric range index.
        options : StringInput
            Aggregate options, as for ``cts:aggregate``.
        query : str | XqyExpression | None
            Restricts the input values to fragments the query selects, as for
            ``cts:aggregate``.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks, as for ``cts:aggregate``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:stddev-p
        """
        expr: XqyExpression = Cts.stddev_p(
            range_index=range_index,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def stem(
        self,
        text: str | XqyExpression,
        *,
        language: str | XqyExpression | None = None,
        part_of_speech: str | XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:stem`` via ``/v1/eval``.

        Returns the stem(s) for a word.

        Parameters
        ----------
        text : str | XqyExpression
            A word or phrase to stem.
        language : str | XqyExpression | None
            Stemming language; the database default when omitted.
        part_of_speech : str | XqyExpression | None
            Part of speech for stemming, unspecified by default; meant for testing
            custom stemmers.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:stem
        """
        expr: XqyExpression = Cts.stem(
            text=text,
            language=language,
            part_of_speech=part_of_speech,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def sum_aggregate(
        self,
        range_index: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:sum-aggregate`` via ``/v1/eval``.

        Returns the sum of the values given a value lexicon.

        Parameters
        ----------
        range_index : XqyExpression
            Reference to a range index.
        options : StringInput
            Aggregate options, as for ``cts:aggregate``.
        query : str | XqyExpression | None
            Restricts the input values to fragments the query selects, as for
            ``cts:aggregate``.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks, as for ``cts:aggregate``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:sum-aggregate
        """
        expr: XqyExpression = Cts.sum_aggregate(
            range_index=range_index,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def thresholds(
        self,
        computed_labels: XqyExpression | list[XqyExpression] | None,
        known_labels: XqyExpression | list[XqyExpression] | None,
        *,
        recall_weight: float | XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:thresholds`` via ``/v1/eval``.

        Evaluates classifier output against known labels, giving precision, recall, F
        measure and suggested thresholds per class.

        Parameters
        ----------
        computed_labels : XqyExpression | list[XqyExpression] | None
            Label elements produced by ``cts:classify`` for the evaluation documents.
        known_labels : XqyExpression | list[XqyExpression] | None
            Correct label elements for the same documents.
        recall_weight : float | XqyExpression | None
            Non-negative weight of recall in the F measure: 0 gives precision only, +INF
            recall only, 1 (default) the harmonic mean.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:thresholds
        """
        expr: XqyExpression = Cts.thresholds(
            computed_labels=computed_labels,
            known_labels=known_labels,
            recall_weight=recall_weight,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def tokenize(
        self,
        text: str | XqyExpression,
        *,
        language: str | XqyExpression | None = None,
        field: str | XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:tokenize`` via ``/v1/eval``.

        Tokenizes text into words, punctuation, and spaces.

        Parameters
        ----------
        text : str | XqyExpression
            A word or phrase to tokenize.
        language : str | XqyExpression | None
            Tokenization language; the database default when omitted.
        field : str | XqyExpression | None
            Field whose custom tokenizer overrides apply; default rules otherwise.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:tokenize
        """
        expr: XqyExpression = Cts.tokenize(text=text, language=language, field=field)
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def train(
        self,
        training_nodes: XqyExpression | list[XqyExpression] | None,
        labels: XqyExpression | list[XqyExpression] | None,
        *,
        options: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:train`` via ``/v1/eval``.

        Trains classifiers from labeled example nodes.

        Parameters
        ----------
        training_nodes : XqyExpression | list[XqyExpression] | None
            Example nodes representing class members.
        labels : XqyExpression | list[XqyExpression] | None
            Labels for the training nodes, in the same order.
        options : XqyExpression | None
            Training settings, as a ``cts:train`` namespace element or a map (camelCase
            keys). They cover the classifier form (``weights`` or ``supports``), the
            kernel used to compare documents, per-document term limit, maximum support
            per training node, minimum term weight, solver tolerance, epsilon and
            iteration limit, class thresholds (see ``cts:thresholds``), and whether the
            database index configuration chooses the terms. Indexing options in the
            ``http://marklogic.com/xdmp/database`` namespace select the terms, as for
            ``cts:distinctive-terms``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:train
        """
        expr: XqyExpression = Cts.train(
            training_nodes=training_nodes,
            labels=labels,
            options=options,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def triple_value_statistics(
        self,
        *,
        values: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:triple-value-statistics`` via ``/v1/eval``.

        Returns statistics from the triple index for the values given.

        Parameters
        ----------
        values : AtomicInput
            The values to look up.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:triple-value-statistics
        """
        expr: XqyExpression = Cts.triple_value_statistics(
            values=values,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def triples(
        self,
        *,
        subject: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        predicate: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        object: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        operator: StringInput = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:triples`` via ``/v1/eval``.

        Returns values from the triple index.

        Parameters
        ----------
        subject : AtomicInput
            Subjects to match; any one is enough, and an empty sequence matches every
            value.
        predicate : AtomicInput
            Predicates to match; any one is enough, and an empty sequence matches every
            value.
        object : AtomicInput
            Objects to match; any one is enough, and an empty sequence matches every
            value.
        operator : StringInput
            One operator applied to the objects, or three operators for subjects,
            predicates and objects in turn; "=" when omitted. Accepted operators:
            "sameTerm", "<", "<=", ">", ">=", "=", "!=". The native reference defines
            each comparison.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "order-pso", "order-sop", "order-ops"; result format: "quads"; fragment
            kinds: "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered, as in an
            unfiltered search, so a value need only occur in a selected fragment.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:triples
        """
        expr: XqyExpression = Cts.triples(
            subject=subject,
            predicate=predicate,
            object=object,
            operator=operator,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    @overload
    def uri_match(
        self,
        pattern: str | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        output_type: type[bytes],
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[bytes]: ...

    @overload
    def uri_match(
        self,
        pattern: str | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        output_type: type[str] | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[str]: ...

    def uri_match(
        self,
        pattern: str | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        output_type: type[str] | type[bytes] | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[str] | list[bytes]:
        """Execute ``cts:uri-match`` via ``/v1/eval``.

        Lists entries of the URI lexicon that match a pattern.

        Parameters
        ----------
        pattern : str | XqyExpression
            Wildcard pattern to match.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case and
            diacritic; result order: "ascending", "descending", "frequency-order",
            "item-order"; fragment kinds: "any", "document", "properties", "locks";
            result size: "limit=N", "skip=N", "sample=N", "truncate=N"; scoring:
            "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent", "map". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts the result to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        output_type : type[str] | type[bytes] | None, default None
            Client-side conversion of URI strings to str or bytes. None keeps
            the native URI strings; this is not a cts function argument.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list[str] | list[bytes]
            URI strings by default, or bytes when output_type=bytes.
            Empty when no URIs match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:uri-match
        """
        expr: XqyExpression = Cts.uri_match(
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _positioned(expr, pos)
        return cast(
            "list[str] | list[bytes]",
            self._execute_native(
                expr,
                output_type=output_type,
                **_execution_options(self._namespaces, kwargs),
            ),
        )

    def valid_document_patch_path(
        self,
        string: str | XqyExpression,
        *,
        map: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:valid-document-patch-path`` via ``/v1/eval``.

        Checks whether a path is usable in a document patch, resolving prefixes from the
        optional namespace map.

        Parameters
        ----------
        string : str | XqyExpression
            The path to be tested as a string.
        map : XqyExpression | None
            Map from namespace prefix to namespace URI, added to the in-scope bindings
            used for the path.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:valid-document-patch-path
        """
        expr: XqyExpression = Cts.valid_document_patch_path(string=string, map=map)
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def valid_extract_path(
        self,
        string: str | XqyExpression,
        *,
        map: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:valid-extract-path`` via ``/v1/eval``.

        Checks whether a path is usable for extracting document data, resolving prefixes
        from the optional namespace map.

        Parameters
        ----------
        string : str | XqyExpression
            The path to be tested as a string.
        map : XqyExpression | None
            Map from namespace prefix to namespace URI, added to the in-scope bindings
            used for the path.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:valid-extract-path
        """
        expr: XqyExpression = Cts.valid_extract_path(string=string, map=map)
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def valid_index_path(
        self,
        string: str | XqyExpression,
        ignorens: bool | XqyExpression,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:valid-index-path`` via ``/v1/eval``.

        Checks whether a path is valid for a path index, resolving prefixes from the
        server environment.

        Parameters
        ----------
        string : str | XqyExpression
            The path to be tested as a string.
        ignorens : bool | XqyExpression
            Ignore namespace prefix binding errors.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:valid-index-path
        """
        expr: XqyExpression = Cts.valid_index_path(string=string, ignorens=ignorens)
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def valid_optic_path(
        self,
        string: str | XqyExpression,
        *,
        map: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:valid-optic-path`` via ``/v1/eval``.

        Checks whether a path is usable in an Optic expression, resolving prefixes from
        the optional namespace map.

        Parameters
        ----------
        string : str | XqyExpression
            The path to be tested as a string.
        map : XqyExpression | None
            Map from namespace prefix to namespace URI, added to the in-scope bindings
            used for the path.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:valid-optic-path
        """
        expr: XqyExpression = Cts.valid_optic_path(string=string, map=map)
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def valid_tde_context(
        self,
        string: str | XqyExpression,
        *,
        map: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:valid-tde-context`` via ``/v1/eval``.

        Checks whether a path is usable as a TDE template context, resolving prefixes
        from the optional namespace map.

        Parameters
        ----------
        string : str | XqyExpression
            The path to be tested as a string.
        map : XqyExpression | None
            Map from namespace prefix to namespace URI, added to the in-scope bindings
            used for the path.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:valid-tde-context
        """
        expr: XqyExpression = Cts.valid_tde_context(string=string, map=map)
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def value_co_occurrences(
        self,
        range_index_1: XqyExpression,
        range_index_2: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:value-co-occurrences`` via ``/v1/eval``.

        Lists pairs of value lexicon entries found together in one fragment.

        Parameters
        ----------
        range_index_1 : XqyExpression
            A reference to a range index.
        range_index_2 : XqyExpression
            A reference to a range index.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; co-occurrence:
            "ordered", "proximity=N"; fragment kinds: "any", "document", "properties",
            "locks"; frequency counting: "fragment-frequency", "item-frequency"; index
            selection: "timezone=TZ"; result size: "limit=N", "skip=N", "sample=N",
            "truncate=N"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent", "map". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts co-occurrences to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered, so a pair need
            only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:value-co-occurrences
        """
        expr: XqyExpression = Cts.value_co_occurrences(
            range_index_1=range_index_1,
            range_index_2=range_index_2,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def value_match(
        self,
        range_indexes: XqyExpression | list[XqyExpression] | None,
        pattern: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:value-match`` via ``/v1/eval``.

        Lists entries of the value lexicon that match a pattern.

        Parameters
        ----------
        range_indexes : XqyExpression | list[XqyExpression] | None
            A sequence of references to range indexes.
        pattern : str | int | float | bool | XqyExpression
            Pattern to match, of the same type as the lexicon; strings may use
            wildcards.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case and
            diacritic; result order: "ascending", "descending", "frequency-order",
            "item-order"; fragment kinds: "any", "document", "properties", "locks";
            frequency counting: "fragment-frequency", "item-frequency"; index selection:
            "timezone=TZ"; result size: "limit=N", "skip=N", "sample=N", "truncate=N";
            scoring: "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent", "map". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered, as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:value-match
        """
        expr: XqyExpression = Cts.value_match(
            range_indexes=range_indexes,
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def value_ranges(
        self,
        range_indexes: XqyExpression | list[XqyExpression] | None,
        *,
        bounds: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:value-ranges`` via ``/v1/eval``.

        Groups the entries of the value lexicon into buckets.

        Parameters
        ----------
        range_indexes : XqyExpression | list[XqyExpression] | None
            A sequence of references to range indexes.
        bounds : AtomicInput
            Bucket boundaries of the lexicon's type, strictly increasing (otherwise an
            error is raised).
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; bucket output:
            "empties"; result size: "limit=N", "skip=N", "sample=N", "truncate=N";
            fragment kinds: "any", "document", "properties", "locks"; frequency
            counting: "fragment-frequency", "item-frequency"; index selection:
            "timezone=TZ"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered, as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:value-ranges
        """
        expr: XqyExpression = Cts.value_ranges(
            range_indexes=range_indexes,
            bounds=bounds,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def value_tuples(
        self,
        range_indexes: XqyExpression | list[XqyExpression] | None,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:value-tuples`` via ``/v1/eval``.

        Lists tuples of entries, one per lexicon, that occur together in one fragment.

        Parameters
        ----------
        range_indexes : XqyExpression | list[XqyExpression] | None
            A sequence of references to range indexes.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; co-occurrence:
            "ordered", "proximity=N"; fragment kinds: "any", "document", "properties",
            "locks"; frequency counting: "fragment-frequency", "item-frequency"; index
            selection: "timezone=TZ"; result size: "limit=N", "skip=N", "sample=N",
            "truncate=N"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts tuples to fragments the query selects, and frequencies are counted
            over those fragments only. Selection is unfiltered, so a tuple need only
            occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:value-tuples
        """
        expr: XqyExpression = Cts.value_tuples(
            range_indexes=range_indexes,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def variance(
        self,
        range_index: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:variance`` via ``/v1/eval``.

        Computes the frequency-weighted sample variance of a value lexicon.

        Parameters
        ----------
        range_index : XqyExpression
            Reference to a numeric range index.
        options : StringInput
            Aggregate options, as for ``cts:aggregate``.
        query : str | XqyExpression | None
            Restricts the input values to fragments the query selects, as for
            ``cts:aggregate``.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks, as for ``cts:aggregate``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:variance
        """
        expr: XqyExpression = Cts.variance(
            range_index=range_index,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def variance_p(
        self,
        range_index: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:variance-p`` via ``/v1/eval``.

        Computes the frequency-weighted variance of the population of a value lexicon.

        Parameters
        ----------
        range_index : XqyExpression
            Reference to a numeric range index.
        options : StringInput
            Aggregate options, as for ``cts:aggregate``.
        query : str | XqyExpression | None
            Restricts the input values to fragments the query selects, as for
            ``cts:aggregate``.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks, as for ``cts:aggregate``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:variance-p
        """
        expr: XqyExpression = Cts.variance_p(
            range_index=range_index,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    def walk(
        self,
        node: XqyExpression,
        query: str | XqyExpression,
        expr: XqyExpression | list[XqyExpression] | None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:walk`` via ``/v1/eval``.

        Visits each text match of a query in a node and evaluates an expression for it.

        Parameters
        ----------
        node : XqyExpression
            Document or element node to process (text nodes are not accepted).
        query : str | XqyExpression
            Query whose text matches are processed; a plain string acts as a word query.
        expr : XqyExpression | list[XqyExpression] | None
            Expression evaluated per text match; it can refer to the ``$cts:*`` match
            variables (text, node, queries, start, action).
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:walk
        """
        operation = Cts.walk(node=node, query=query, expr=expr)
        return self._execute_native(
            operation,
            **_execution_options(self._namespaces, kwargs),
        )

    def word_match(
        self,
        pattern: str | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:word-match`` via ``/v1/eval``.

        Returns words from the word lexicon that match the wildcard pattern.

        Parameters
        ----------
        pattern : str | XqyExpression
            A wildcard pattern to match.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case and
            diacritic; result order: "ascending", "descending"; fragment kinds: "any",
            "document", "properties", "locks"; index selection: "collation=URI"; result
            size: "limit=N", "skip=N", "sample=N", "truncate=N"; scoring:
            "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "concurrent", "map". The native reference
            describes each option.
        query : str | XqyExpression | None
            Restricts words to fragments the query selects. Selection is unfiltered, so
            a word need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:word-match
        """
        expr: XqyExpression = Cts.word_match(
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def words(
        self,
        *,
        start: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:words`` via ``/v1/eval``.

        Returns words from the word lexicon.

        Parameters
        ----------
        start : str | XqyExpression | None
            First word to return; when absent from the lexicon, the result starts at the
            next word in lexicon order.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending"; fragment kinds: "any", "document", "properties",
            "locks"; index selection: "collation=URI"; result size: "limit=N", "skip=N",
            "sample=N", "truncate=N"; scoring: "score-logtfidf", "score-logtf",
            "score-simple", "score-random", "score-zero"; evaluation: "checked",
            "unchecked", "too-many-positions-error", "concurrent", "map". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts words to fragments the query selects. Selection is unfiltered, so
            a word need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:words
        """
        expr: XqyExpression = Cts.words(
            start=start,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    def _execute_native(
        self,
        expr: XqyExpression,
        *,
        namespaces: Mapping[str, str] | None = None,
        database: str | None = None,
        txid: str | None = None,
        output_type: type[str | bytes] | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> list:
        """Execute a native expression and retain its result sequence.

        Parameters
        ----------
        expr : XqyExpression
            CTS operation to execute without score/frequency pairing.
        namespaces : dict | None
            Namespace declarations for compilation.
        database : str | None
            Target content database.
        txid : str | None
            Existing transaction identifier.
        output_type : type | None
            Per-item str/bytes conversion, or None for parsed values.
        timeout : float | httpx.Timeout | None
            HTTP timeout override; UNSET inherits client configuration.

        Returns
        -------
        list
            One entry per response part; JSON arrays remain nested lists.

        Raises
        ------
        ValueError
            If output_type is not None, str or bytes.
        MarkLogicError
            If the server rejects the evaluation.
        HTTPStatusError
            If another HTTP failure occurs.
        """
        if output_type not in (None, str, bytes):
            message = "output_type must be None, str or bytes"
            raise ValueError(message)
        code, variables = expr.compile(namespaces=namespaces)
        response = self._rest.eval.post(
            xquery=code,
            variables=variables,
            database=database,
            txid=txid,
            timeout=timeout,
        )
        MLResponseParser.raise_for_status(response)
        if not response.content:
            return []
        parts = MLResponseParser.parse_with_headers(response, output_type)
        if isinstance(parts, tuple):
            parts = [parts]
        return [content for _, content in parts]

    def _execute(
        self,
        expr: XqyExpression,
        model: type[_HitT],
        *,
        namespaces: Mapping[str, str] | None = None,
        database: str | None = None,
        txid: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> list[_HitT]:
        """Execute a service transport expression and decode its paired results.

        Parameters
        ----------
        expr : XqyExpression
            Service expression producing payload/integer pairs.
        model : type[SearchHit] | type[ValueHit]
            SearchHit or ValueHit.
        namespaces : dict | None
            Effective namespace declarations for path validation and execution.
        database : str | None
            Target database.
        txid : str | None
            Existing transaction identifier.
        timeout : float | httpx.Timeout | None
            HTTP timeout override; UNSET inherits the client configuration.

        Returns
        -------
        list[SearchHit] | list[ValueHit]
            A list of result objects, including for a single result.

        Raises
        ------
        ValueError
            If the returned result pairs are malformed.
        MarkLogicError
            If MarkLogic rejects the evaluation.
        HTTPStatusError
            If another HTTP failure occurs.
        """
        code, variables = expr.compile(namespaces=namespaces)
        response = self._rest.eval.post(
            xquery=code,
            variables=variables,
            database=database,
            txid=txid,
            timeout=timeout,
        )
        return _result_pairs(response, model)


class AsyncCtsService(_CtsConstructors):
    """Async execution of cts search, lexicon and estimate queries via ``/v1/eval``."""

    def __init__(
        self,
        rest: AsyncRestApi,
        *,
        namespaces: Mapping[str, str] | None = None,
    ) -> None:
        """Create async search utilities using the client's REST API.

        Parameters
        ----------
        rest : AsyncRestApi
            REST API used by the expression evaluator; no request is made here.
        namespaces : dict[str, str] | None
            Default XQuery namespace declarations, copied at construction. The
            empty prefix sets the default element namespace. All execution
            methods accept namespaces overrides through keyword arguments.
        """
        self._namespaces = namespace_bindings(namespaces)
        self._rest = rest

    async def search(
        self,
        expression: str | XqyExpression | None = None,
        query: str | XqyExpression | None = None,
        *,
        options: StringInput = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        xpath: str | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[SearchHit]:
        """Execute ``cts:search`` via ``/v1/eval``.

        Runs a search and returns matching nodes, by default in relevance order.

        Parameters
        ----------
        expression : XqyExpression | list[XqyExpression] | None
            Fully searchable path expression to search over; None searches the whole
            database. Python strings are wrapped internally and validated with the other
            literal paths in the expression before execution.
        query : str | XqyExpression | None
            The query to run; a plain string acts as a word query.
        options : StringInput
            Native option strings; none by default. Options by purpose - evaluation:
            "filtered", "unfiltered", "checked", "unchecked",
            "too-many-positions-error", "faceted", "unfaceted", "relevance-trace",
            "format-FORMAT"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero", "score-bm25", "bm25-length-weight=NUMBER";
            ordering: ``cts:order`` values such as ``cts:index-order`` or
            ``cts:score-order``. The native reference describes each option.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        xpath : str | None
            Restricted extraction XPath applied to each hit after `pos` selection.
            Relative paths start at the hit; absolute paths start at its root.
            Uses the same namespaces as expression and preserves hit order.
            None returns hits unchanged; one hit may yield zero or many nodes.
        kwargs : dict
            Execution options: database, txid, timeout and namespaces.
            Unknown names fail.

        Returns
        -------
        list[SearchHit]
            Always a list; empty sequences return [] and singletons return [item].

        Raises
        ------
        TypeError
            For an unknown execution keyword or invalid input type.
        ValueError
            For invalid positions or ranges.
        MarkLogicError
            For a server error, including missing indexes or unsupported functions.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:search
        """
        expr = _positioned(
            Cts.search(
                expression,
                query,
                options=options,
                quality_weight=quality_weight,
                forest_ids=forest_ids,
            ),
            pos,
        )
        return await self._execute(
            _ResultPairs(expr, SearchHit, xpath),
            SearchHit,
            **_execution_options(self._namespaces, kwargs),
        )

    @overload
    async def uris(
        self,
        *,
        start: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        output_type: type[bytes],
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[bytes]: ...

    @overload
    async def uris(
        self,
        *,
        start: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        output_type: type[str] | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[str]: ...

    async def uris(
        self,
        *,
        start: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        output_type: type[str] | type[bytes] | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[str] | list[bytes]:
        """Execute ``cts:uris`` via ``/v1/eval``.

        Lists the entries of the URI lexicon.

        Parameters
        ----------
        start : str | XqyExpression | None
            First value to return, or the empty string for all values; when absent from
            the lexicon, the result starts at the next value.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; result size: "limit=N", "skip=N",
            "sample=N", "truncate=N"; scoring: "score-logtfidf", "score-logtf",
            "score-simple", "score-random", "score-zero"; evaluation: "checked",
            "unchecked", "too-many-positions-error", "eager", "lazy", "concurrent",
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the result to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        output_type : type[str] | type[bytes] | None, default None
            Client-side conversion of URI strings to str or bytes. None keeps
            the native URI strings; this is not a cts function argument.
        kwargs : dict
            Execution options: database, txid, output_type, timeout and namespaces.
            Unknown names fail.

        Returns
        -------
        list[str] | list[bytes]
            URI strings by default, or bytes when output_type=bytes.
            Always a list; empty sequences return [] and singletons return [item].

        Raises
        ------
        TypeError
            For an unknown execution keyword or invalid input type.
        ValueError
            For invalid positions or ranges.
        MarkLogicError
            For a server error, including missing indexes or unsupported functions.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:uris
        """
        expr = _positioned(
            Cts.uris(
                query=query,
                start=start,
                options=options,
                quality_weight=quality_weight,
                forest_ids=forest_ids,
            ),
            pos,
        )
        return cast(
            "list[str] | list[bytes]",
            await self._execute_native(
                expr,
                output_type=output_type,
                **_execution_options(self._namespaces, kwargs),
            ),
        )

    async def values(
        self,
        range_indexes: XqyExpression | list[XqyExpression] | None,
        *,
        start: str | int | float | bool | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:values`` via ``/v1/eval``.

        Lists the entries of the value lexicon.

        Parameters
        ----------
        range_indexes : XqyExpression | list[XqyExpression] | None
            A sequence of references to range indexes.
        start : str | int | float | bool | XqyExpression | None
            First value to return, of the lexicon's type; when absent from the lexicon,
            the result starts at the next value.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; index selection: "timezone=TZ";
            result size: "limit=N", "skip=N", "sample=N", "truncate=N"; scoring:
            "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent", "map". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered, as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution options: database, txid, timeout and namespaces.
            Unknown names fail.

        Returns
        -------
        list[ValueHit]
            Always a list; empty sequences return [] and singletons return [item].

        Raises
        ------
        TypeError
            For an unknown execution keyword or invalid input type.
        ValueError
            For invalid positions or ranges.
        MarkLogicError
            For a server error, including missing indexes or unsupported functions.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:values
        """
        expr = _positioned(
            Cts.values(
                range_indexes,
                query=query,
                start=start,
                options=options,
                quality_weight=quality_weight,
                forest_ids=forest_ids,
            ),
            pos,
        )
        return await self._execute(
            _ResultPairs(expr, ValueHit, options=options),
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def estimate(
        self,
        query: str | XqyExpression | None = None,
        *,
        options: StringInput = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        maximum: float | XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:estimate`` via ``/v1/eval``.

        Returns the number of fragments selected by a search.

        Parameters
        ----------
        query : str | XqyExpression | None
            Query to estimate. None supplies the required empty query slot.
        options : StringInput
            Search options as for ``cts:search``; none by default.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        maximum : float | XqyExpression | None
            Upper bound for the estimate; counting stops once it is reached.
        kwargs : dict
            Execution options: database, txid, output_type, timeout and namespaces.
            Unknown names fail.

        Returns
        -------
        list
            One aggregate result, optionally converted with output_type.

        Raises
        ------
        TypeError
            For an unknown execution keyword or invalid input type.
        MarkLogicError
            For a server error, including missing indexes or unsupported functions.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:estimate
        """
        return await self._execute_native(
            Cts.estimate(
                query,
                options=options,
                quality_weight=quality_weight,
                forest_ids=forest_ids,
                maximum=maximum,
            ),
            **_execution_options(self._namespaces, kwargs),
        )

    async def aggregate(
        self,
        native_plugin: str | XqyExpression,
        aggregate_name: str | XqyExpression,
        range_indexes: XqyExpression | list[XqyExpression] | None,
        *,
        argument: XqyExpression | list[XqyExpression] | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:aggregate`` via ``/v1/eval``.

        Runs a custom aggregate from a native plugin over one value lexicon or a
        co-occurrence of several.

        Parameters
        ----------
        native_plugin : str | XqyExpression
            Location of the native plugin library that implements the aggregate.
        aggregate_name : str | XqyExpression
            Name of the aggregate function inside the plugin.
        range_indexes : XqyExpression | list[XqyExpression] | None
            Range index references to aggregate over; the first one may not be nullable.
        argument : XqyExpression | list[XqyExpression] | None
            Arguments passed to the aggregate; a map can carry several argument
            sequences.
        options : StringInput
            Native option strings; none by default. Options by purpose - fragment kinds:
            "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; co-occurrence: "ordered",
            "proximity=N"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "concurrent". The native reference describes
            each option.
        query : str | XqyExpression | None
            Restricts co-occurrences to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered, so a pair need
            only occur in a selected fragment.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:aggregate
        """
        expr: XqyExpression = Cts.aggregate(
            native_plugin=native_plugin,
            aggregate_name=aggregate_name,
            range_indexes=range_indexes,
            argument=argument,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def avg_aggregate(
        self,
        range_index: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:avg-aggregate`` via ``/v1/eval``.

        Returns the average of the values given a value lexicon.

        Parameters
        ----------
        range_index : XqyExpression
            Reference to a range index.
        options : StringInput
            Aggregate options, as for ``cts:aggregate``.
        query : str | XqyExpression | None
            Restricts the input values to fragments the query selects, as for
            ``cts:aggregate``.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks, as for ``cts:aggregate``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:avg-aggregate
        """
        expr: XqyExpression = Cts.avg_aggregate(
            range_index=range_index,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def classify(
        self,
        data_nodes: XqyExpression | list[XqyExpression] | None,
        classifier: XqyExpression,
        *,
        options: XqyExpression | None = None,
        training_nodes: XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:classify`` via ``/v1/eval``.

        Classifies a sequence of nodes based on training data.

        Parameters
        ----------
        data_nodes : XqyExpression | list[XqyExpression] | None
            The sequence of nodes to be classified.
        classifier : XqyExpression
            Classifier element, usually produced by ``cts:train`` and possibly stored in
            the database.
        options : XqyExpression | None
            Element in the ``cts:classify`` namespace overriding the options embedded in
            the classifier. Its ``thresholds`` child sets a global threshold and/or
            per-class thresholds (for example from ``cts:thresholds``).
        training_nodes : XqyExpression | list[XqyExpression] | None
            Nodes the classifier was trained on; needed for a supports-form classifier,
            ignored for a weights-form one.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:classify
        """
        expr: XqyExpression = Cts.classify(
            data_nodes=data_nodes,
            classifier=classifier,
            options=options,
            training_nodes=training_nodes,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def cluster(
        self,
        nodes: XqyExpression | list[XqyExpression] | None,
        *,
        options: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:cluster`` via ``/v1/eval``.

        Produces a set of clusters from a sequence of nodes.

        Parameters
        ----------
        nodes : XqyExpression | list[XqyExpression] | None
            The sequence of nodes to cluster.
        options : XqyExpression | None
            Element in the ``cts:cluster`` namespace tuning clustering. Settings cover
            hierarchy depth, label size and excluded label words, minimum and maximum
            cluster counts, overlap, term limit, algorithm (``k-means`` or ``lsi``),
            number of runs and whether to use the database index configuration. Indexing
            options from the ``http://marklogic.com/xdmp/database`` namespace choose the
            terms, as for ``cts:distinctive-terms``. Omitted settings use server
            defaults.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:cluster
        """
        expr: XqyExpression = Cts.cluster(nodes=nodes, options=options)
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def collection_match(
        self,
        pattern: str | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:collection-match`` via ``/v1/eval``.

        Lists entries of the collection lexicon that match a pattern.

        Parameters
        ----------
        pattern : str | XqyExpression
            Wildcard pattern to match.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case and
            diacritic; result order: "ascending", "descending", "frequency-order",
            "item-order"; fragment kinds: "any", "document", "properties", "locks";
            result size: "limit=N", "skip=N", "sample=N", "truncate=N"; scoring:
            "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the result to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:collection-match
        """
        expr: XqyExpression = Cts.collection_match(
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def collections(
        self,
        *,
        start: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:collections`` via ``/v1/eval``.

        Lists the entries of the collection lexicon.

        Parameters
        ----------
        start : str | XqyExpression | None
            First value to return; when absent from the lexicon, the result starts at
            the next value.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; result size: "limit=N", "skip=N",
            "sample=N", "truncate=N"; scoring: "score-logtfidf", "score-logtf",
            "score-simple", "score-random", "score-zero"; evaluation: "checked",
            "unchecked", "too-many-positions-error", "eager", "lazy", "concurrent";
            result format: "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the result to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:collections
        """
        expr: XqyExpression = Cts.collections(
            start=start,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def confidence(
        self,
        *,
        node: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:confidence`` via ``/v1/eval``.

        Gives the confidence of the given node, defaulting to the context node.

        Parameters
        ----------
        node : XqyExpression | None
            Node to evaluate, usually a ``cts:search`` result item.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:confidence
        """
        expr: XqyExpression = Cts.confidence(node=node)
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def contains(
        self,
        nodes: XqyExpression | list[XqyExpression] | None,
        query: str | XqyExpression,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:contains`` via ``/v1/eval``.

        Tests whether at least one of the given values matches the query.

        Parameters
        ----------
        nodes : XqyExpression | list[XqyExpression] | None
            Nodes or atomic values to test; atomic values are turned into text nodes
            first, which raises an error when that conversion fails.
        query : str | XqyExpression
            The query to match.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:contains
        """
        expr: XqyExpression = Cts.contains(nodes=nodes, query=query)
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def correlation(
        self,
        value1: XqyExpression,
        value2: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:correlation`` via ``/v1/eval``.

        Returns the frequency-weighted correlation given a 2-way co-occurrence.

        Parameters
        ----------
        value1 : XqyExpression
            Reference to a numeric range index.
        value2 : XqyExpression
            Reference to a numeric range index.
        options : StringInput
            Aggregate options, as for ``cts:aggregate``.
        query : str | XqyExpression | None
            Restricts the input values to fragments the query selects, as for
            ``cts:aggregate``.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks, as for ``cts:aggregate``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:correlation
        """
        expr: XqyExpression = Cts.correlation(
            value1=value1,
            value2=value2,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def count_aggregate(
        self,
        range_index: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:count-aggregate`` via ``/v1/eval``.

        Returns the count of a value lexicon.

        Parameters
        ----------
        range_index : XqyExpression
            Reference to a range index.
        options : StringInput
            Aggregate options, as for ``cts:aggregate``.
        query : str | XqyExpression | None
            Restricts the input values to fragments the query selects, as for
            ``cts:aggregate``.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks, as for ``cts:aggregate``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:count-aggregate
        """
        expr: XqyExpression = Cts.count_aggregate(
            range_index=range_index,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def covariance(
        self,
        value1: XqyExpression,
        value2: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:covariance`` via ``/v1/eval``.

        Computes the frequency-weighted sample covariance of two co-occurring numeric
        lexicons.

        Parameters
        ----------
        value1 : XqyExpression
            Reference to a numeric range index.
        value2 : XqyExpression
            Reference to a numeric range index.
        options : StringInput
            Aggregate options, as for ``cts:aggregate``.
        query : str | XqyExpression | None
            Restricts the input values to fragments the query selects, as for
            ``cts:aggregate``.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks, as for ``cts:aggregate``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:covariance
        """
        expr: XqyExpression = Cts.covariance(
            value1=value1,
            value2=value2,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def covariance_p(
        self,
        value1: XqyExpression,
        value2: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:covariance-p`` via ``/v1/eval``.

        Computes the frequency-weighted population covariance of two co-occurring
        numeric lexicons.

        Parameters
        ----------
        value1 : XqyExpression
            Reference to a numeric range index.
        value2 : XqyExpression
            Reference to a numeric range index.
        options : StringInput
            Aggregate options, as for ``cts:aggregate``.
        query : str | XqyExpression | None
            Restricts the input values to fragments the query selects, as for
            ``cts:aggregate``.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks, as for ``cts:aggregate``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:covariance-p
        """
        expr: XqyExpression = Cts.covariance_p(
            value1=value1,
            value2=value2,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def deregister(
        self,
        id: int | XqyExpression,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:deregister`` via ``/v1/eval``.

        Deregister a registered query, explicitly releasing the associated
        resources.

        Parameters
        ----------
        id : int | XqyExpression
            A registered query identifier.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:deregister
        """
        expr: XqyExpression = Cts.deregister(id=id)
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def distinctive_terms(
        self,
        nodes: XqyExpression | list[XqyExpression] | None,
        *,
        options: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:distinctive-terms`` via ``/v1/eval``.

        Lists the highest-scoring terms found in the given model nodes.

        Parameters
        ----------
        nodes : XqyExpression | list[XqyExpression] | None
            Model nodes to extract terms from.
        options : XqyExpression | None
            Element in the ``cts:distinctive-terms`` namespace (also accepted by
            ``cts:similar-query``, ``cts:train`` and ``cts:cluster``). Settings limit
            the number of terms, set minimum term value and weight, pick the scoring
            method (``logtfidf``, ``logtf`` or ``simple``), include terms without a
            query, and choose whether the database index configuration supplies the
            defaults. Indexing options in the ``http://marklogic.com/xdmp/database``
            namespace (word, stem, phrase, element, wildcard, character, range and field
            settings) decide which kinds of terms are produced.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:distinctive-terms
        """
        expr: XqyExpression = Cts.distinctive_terms(nodes=nodes, options=options)
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def element_attribute_pair_geospatial_boxes(
        self,
        parent_element_names: str
        | list[str]
        | XqyExpression
        | list[XqyExpression]
        | None,
        latitude_names: StringInput,
        longitude_names: StringInput,
        *,
        latitude_bounds: float
        | list[float]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        longitude_bounds: float
        | list[float]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-attribute-pair-geospatial-boxes`` via ``/v1/eval``.

        Groups the points of an element attribute pair geospatial lexicon into boxes.

        Parameters
        ----------
        parent_element_names : StringInput
            One or more parent element QNames.
        latitude_names : StringInput
            One or more latitude attribute QNames.
        longitude_names : StringInput
            One or more longitude attribute QNames.
        latitude_bounds : FloatInput
            Latitude bucket boundaries, strictly increasing (otherwise an error is
            raised).
        longitude_bounds : FloatInput
            Longitude bucket boundaries, strictly increasing (otherwise an error is
            raised).
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; bucket output:
            "gridded", "empties"; result size: "limit=N", "skip=N", "sample=N",
            "truncate=N"; fragment kinds: "any", "document", "properties", "locks";
            frequency counting: "fragment-frequency", "item-frequency"; index selection:
            "coordinate-system=name", "precision=value"; scoring: "score-logtfidf",
            "score-logtf", "score-simple", "score-random", "score-zero"; evaluation:
            "checked", "unchecked", "too-many-positions-error", "eager", "lazy",
            "concurrent"; result format: "map". The native reference describes each
            option.
        query : str | XqyExpression | None
            Restricts points to fragments the query selects, and frequencies are counted
            over those fragments only. Selection is unfiltered, so a point need only
            occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-pair-geospatial-boxes
        """
        expr: XqyExpression = Cts.element_attribute_pair_geospatial_boxes(
            parent_element_names=parent_element_names,
            latitude_names=latitude_names,
            longitude_names=longitude_names,
            latitude_bounds=latitude_bounds,
            longitude_bounds=longitude_bounds,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def element_attribute_pair_geospatial_value_match(
        self,
        element_names: StringInput,
        latitude_names: StringInput,
        longitude_names: StringInput,
        pattern: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Build an ``element-attribute-pair-geospatial-value-match`` call.

        Lists entries of the element attribute pair geospatial value lexicon that match
        a pattern.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        latitude_names : StringInput
            One or more latitude element QNames.
        longitude_names : StringInput
            One or more longitude element QNames.
        pattern : str | int | float | bool | XqyExpression
            Pattern to match, of the same type as the lexicon.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; index selection:
            "coordinate-system=name", "precision=value"; result size: "limit=N",
            "skip=N", "sample=N", "truncate=N"; scoring: "score-logtfidf",
            "score-logtf", "score-simple", "score-random", "score-zero"; evaluation:
            "checked", "unchecked", "too-many-positions-error", "eager", "lazy",
            "concurrent"; result format: "map". The native reference describes each
            option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-pair-geospatial-value-match
        """
        expr: XqyExpression = Cts.element_attribute_pair_geospatial_value_match(
            element_names=element_names,
            latitude_names=latitude_names,
            longitude_names=longitude_names,
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def element_attribute_pair_geospatial_values(
        self,
        element_names: StringInput,
        latitude_names: StringInput,
        longitude_names: StringInput,
        *,
        start: XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-attribute-pair-geospatial-values`` via ``/v1/eval``.

        Lists the entries of the element-attribute-pair geospatial value lexicon.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        latitude_names : StringInput
            One or more latitude element QNames.
        longitude_names : StringInput
            One or more longitude element QNames.
        start : XqyExpression | None
            First value to return; when absent from the lexicon, the result starts at
            the next value.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; index selection:
            "coordinate-system=name", "precision=value"; result size: "limit=N",
            "skip=N", "sample=N", "truncate=N"; scoring: "score-logtfidf",
            "score-logtf", "score-simple", "score-random", "score-zero"; evaluation:
            "checked", "unchecked", "too-many-positions-error", "eager", "lazy",
            "concurrent"; result format: "map". The native reference describes each
            option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-pair-geospatial-values
        """
        expr: XqyExpression = Cts.element_attribute_pair_geospatial_values(
            element_names=element_names,
            latitude_names=latitude_names,
            longitude_names=longitude_names,
            start=start,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def element_attribute_value_co_occurrences(
        self,
        element_name_1: str | XqyExpression,
        attribute_name_1: str | XqyExpression | None,
        element_name_2: str | XqyExpression,
        attribute_name_2: str | XqyExpression | None,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:element-attribute-value-co-occurrences`` via ``/v1/eval``.

        Lists pairs of element or element-attribute lexicon entries found together in
        one fragment.

        Parameters
        ----------
        element_name_1 : str | XqyExpression
            An element QName.
        attribute_name_1 : str | XqyExpression | None
            Attribute QName; empty selects the element lexicon instead.
        element_name_2 : str | XqyExpression
            An element QName.
        attribute_name_2 : str | XqyExpression | None
            Attribute QName; empty selects the element lexicon instead.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; co-occurrence:
            "ordered", "proximity=N"; fragment kinds: "any", "document", "properties",
            "locks"; frequency counting: "fragment-frequency", "item-frequency"; index
            selection: "type=type", "type-1=type", "type-2=type", "collation=URI",
            "collation-1=URI", "collation-2=URI", "timezone=TZ",
            "coordinate-system=name", "precision=value"; result size: "limit=N",
            "skip=N", "sample=N", "truncate=N"; scoring: "score-logtfidf",
            "score-logtf", "score-simple", "score-random", "score-zero"; evaluation:
            "checked", "unchecked", "too-many-positions-error", "eager", "lazy",
            "concurrent"; result format: "map". The native reference describes each
            option.
        query : str | XqyExpression | None
            Restricts co-occurrences to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered, so a pair need
            only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-value-co-occurrences
        """
        expr: XqyExpression = Cts.element_attribute_value_co_occurrences(
            element_name_1=element_name_1,
            attribute_name_1=attribute_name_1,
            element_name_2=element_name_2,
            attribute_name_2=attribute_name_2,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def element_attribute_value_geospatial_co_occurrences(
        self,
        element_name_1: str | XqyExpression,
        attribute_name_1: str | XqyExpression | None,
        geo_element_name: str | XqyExpression,
        *,
        coord_child_name_1: str | XqyExpression | None = None,
        coord_child_name_2: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Build an ``element-attribute-value-geospatial-co-occurrences`` call.

        Pairs entries of an element-attribute value lexicon with points from a
        geospatial lexicon that occur in the same fragment.

        Parameters
        ----------
        element_name_1 : str | XqyExpression
            Parent element QName of the first (attribute) lexicon.
        attribute_name_1 : str | XqyExpression | None
            Attribute QName under ``element_name_1``.
        geo_element_name : str | XqyExpression
            QName of the second lexicon, which must be geospatial. For child-based
            lexicons give the child QName(s) in ``coord_child_name_*``.
        coord_child_name_1 : str | XqyExpression | None
            Child element, attribute or JSON property of ``geo_element_name`` holding
            the whole point (child lexicon) or the latitude (child pair lexicon); empty
            for other lexicon kinds.
        coord_child_name_2 : str | XqyExpression | None
            Child holding the longitude for a child pair lexicon; empty otherwise.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "geospatial-format=format", "type=type", "collation=URI",
            "coordinate-system=name", "precision=value", "timezone=TZ"; result order:
            "ascending", "descending", "frequency-order", "item-order"; co-occurrence:
            "ordered", "reversed", "proximity=N"; fragment kinds: "any", "document",
            "properties", "locks"; frequency counting: "fragment-frequency",
            "item-frequency"; result size: "limit=N", "skip=N", "sample=N",
            "truncate=N"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts co-occurrences to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered, so a pair need
            only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-value-geospatial-co-occurrences
        """
        expr: XqyExpression = Cts.element_attribute_value_geospatial_co_occurrences(
            element_name_1=element_name_1,
            attribute_name_1=attribute_name_1,
            geo_element_name=geo_element_name,
            coord_child_name_1=coord_child_name_1,
            coord_child_name_2=coord_child_name_2,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def element_attribute_value_match(
        self,
        element_names: StringInput,
        attribute_names: StringInput,
        pattern: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-attribute-value-match`` via ``/v1/eval``.

        Lists entries of the element-attribute value lexicon that match a pattern.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        attribute_names : StringInput
            One or more attribute QNames.
        pattern : str | int | float | bool | XqyExpression
            Pattern to match, of the same type as the lexicon; strings may use
            wildcards.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case and
            diacritic; result order: "ascending", "descending", "frequency-order",
            "item-order"; fragment kinds: "any", "document", "properties", "locks";
            frequency counting: "fragment-frequency", "item-frequency"; index selection:
            "type=type", "collation=URI", "timezone=TZ", "coordinate-system=name",
            "precision=value"; result size: "limit=N", "skip=N", "sample=N",
            "truncate=N"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-value-match
        """
        expr: XqyExpression = Cts.element_attribute_value_match(
            element_names=element_names,
            attribute_names=attribute_names,
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def element_attribute_value_ranges(
        self,
        element_names: StringInput,
        attribute_names: StringInput,
        *,
        bounds: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:element-attribute-value-ranges`` via ``/v1/eval``.

        Groups the entries of the element-attribute value lexicon into buckets.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        attribute_names : StringInput
            One or more attribute QNames.
        bounds : AtomicInput
            Bucket boundaries of the lexicon's type, strictly increasing.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; bucket output:
            "empties"; result size: "limit=N", "skip=N", "sample=N", "truncate=N";
            fragment kinds: "any", "document", "properties", "locks"; frequency
            counting: "fragment-frequency", "item-frequency"; index selection:
            "type=type", "collation=URI", "timezone=TZ", "coordinate-system=name",
            "precision=value"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-value-ranges
        """
        expr: XqyExpression = Cts.element_attribute_value_ranges(
            element_names=element_names,
            attribute_names=attribute_names,
            bounds=bounds,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def element_attribute_values(
        self,
        element_names: StringInput,
        attribute_names: StringInput,
        *,
        start: str | int | float | bool | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-attribute-values`` via ``/v1/eval``.

        Lists the entries of the element-attribute value lexicon.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        attribute_names : StringInput
            One or more attribute QNames.
        start : str | int | float | bool | XqyExpression | None
            First value to return, of the lexicon's type; when absent from the lexicon,
            the result starts at the next value.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; index selection: "type=type",
            "collation=URI", "timezone=TZ", "coordinate-system=name", "precision=value";
            result size: "limit=N", "skip=N", "sample=N", "truncate=N"; scoring:
            "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-values
        """
        expr: XqyExpression = Cts.element_attribute_values(
            element_names=element_names,
            attribute_names=attribute_names,
            start=start,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def element_attribute_word_match(
        self,
        element_names: StringInput,
        attribute_names: StringInput,
        pattern: str | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-attribute-word-match`` via ``/v1/eval``.

        Lists words of the element-attribute word lexicon that match a wildcard pattern.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        attribute_names : StringInput
            One or more attribute QNames.
        pattern : str | XqyExpression
            Wildcard pattern to match.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case and
            diacritic; result order: "ascending", "descending"; fragment kinds: "any",
            "document", "properties", "locks"; index selection: "collation=URI"; result
            size: "limit=N", "skip=N", "sample=N", "truncate=N"; scoring:
            "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "concurrent"; result format: "map". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts words to fragments the query selects. Selection is unfiltered, so
            a word need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-word-match
        """
        expr: XqyExpression = Cts.element_attribute_word_match(
            element_names=element_names,
            attribute_names=attribute_names,
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def element_attribute_words(
        self,
        element_names: StringInput,
        attribute_names: StringInput,
        *,
        start: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-attribute-words`` via ``/v1/eval``.

        Lists the words of the element-attribute word lexicon.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        attribute_names : StringInput
            One or more attribute QNames.
        start : str | XqyExpression | None
            First word to return; when absent from the lexicon, the result starts at the
            next word in lexicon order.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending"; fragment kinds: "any", "document", "properties",
            "locks"; index selection: "collation=URI"; result size: "limit=N", "skip=N",
            "sample=N", "truncate=N"; scoring: "score-logtfidf", "score-logtf",
            "score-simple", "score-random", "score-zero"; evaluation: "checked",
            "unchecked", "too-many-positions-error", "concurrent"; result format: "map".
            The native reference describes each option.
        query : str | XqyExpression | None
            Restricts words to fragments the query selects. Selection is unfiltered, so
            a word need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-words
        """
        expr: XqyExpression = Cts.element_attribute_words(
            element_names=element_names,
            attribute_names=attribute_names,
            start=start,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def element_child_geospatial_boxes(
        self,
        parent_element_names: str
        | list[str]
        | XqyExpression
        | list[XqyExpression]
        | None,
        child_element_names: str
        | list[str]
        | XqyExpression
        | list[XqyExpression]
        | None,
        *,
        latitude_bounds: float
        | list[float]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        longitude_bounds: float
        | list[float]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-child-geospatial-boxes`` via ``/v1/eval``.

        Returns boxes derived from the specified element point lexicon(s).

        Parameters
        ----------
        parent_element_names : StringInput
            One or more element QNames.
        child_element_names : StringInput
            One or more element QNames.
        latitude_bounds : FloatInput
            Latitude bucket boundaries, strictly increasing (otherwise an error is
            raised).
        longitude_bounds : FloatInput
            Longitude bucket boundaries, strictly increasing (otherwise an error is
            raised).
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; bucket output:
            "gridded", "empties"; result size: "limit=N", "skip=N", "sample=N",
            "truncate=N"; fragment kinds: "any", "document", "properties", "locks";
            frequency counting: "fragment-frequency", "item-frequency"; index selection:
            "coordinate-system=name", "precision=value", "type=long-lat-point",
            "type=point"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts points to fragments the query selects, and frequencies are counted
            over those fragments only. Selection is unfiltered, so a point need only
            occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-child-geospatial-boxes
        """
        expr: XqyExpression = Cts.element_child_geospatial_boxes(
            parent_element_names=parent_element_names,
            child_element_names=child_element_names,
            latitude_bounds=latitude_bounds,
            longitude_bounds=longitude_bounds,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def element_child_geospatial_value_match(
        self,
        element_names: StringInput,
        child_names: StringInput,
        pattern: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-child-geospatial-value-match`` via ``/v1/eval``.

        Lists entries of the element child geospatial value lexicon that match a
        pattern.

        Parameters
        ----------
        element_names : StringInput
            Parent element QNames.
        child_names : StringInput
            One or more child element QNames.
        pattern : str | int | float | bool | XqyExpression
            Pattern to match, of the same type as the lexicon.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; index selection:
            "coordinate-system=name", "precision=value", "type=long-lat-point",
            "type=point"; result size: "limit=N", "skip=N", "sample=N", "truncate=N";
            scoring: "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-child-geospatial-value-match
        """
        expr: XqyExpression = Cts.element_child_geospatial_value_match(
            element_names=element_names,
            child_names=child_names,
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def element_child_geospatial_values(
        self,
        element_names: StringInput,
        child_names: StringInput,
        *,
        start: XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-child-geospatial-values`` via ``/v1/eval``.

        Lists the entries of the element-child geospatial value lexicon.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        child_names : StringInput
            One or more child element QNames.
        start : XqyExpression | None
            First value to return; when absent from the lexicon, the result starts at
            the next value.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; index selection:
            "coordinate-system=name", "precision=value", "type=long-lat-point",
            "type=point"; result size: "limit=N", "skip=N", "sample=N", "truncate=N";
            scoring: "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-child-geospatial-values
        """
        expr: XqyExpression = Cts.element_child_geospatial_values(
            element_names=element_names,
            child_names=child_names,
            start=start,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def element_geospatial_boxes(
        self,
        element_names: StringInput,
        *,
        latitude_bounds: float
        | list[float]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        longitude_bounds: float
        | list[float]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-geospatial-boxes`` via ``/v1/eval``.

        Returns boxes derived from the specified element point lexicon(s).

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        latitude_bounds : FloatInput
            Latitude bucket boundaries, strictly increasing (otherwise an error is
            raised).
        longitude_bounds : FloatInput
            Longitude bucket boundaries, strictly increasing (otherwise an error is
            raised).
        options : StringInput
            Native option strings. Options by purpose - result order: "ascending",
            "descending", "frequency-order", "item-order"; bucket output: "gridded",
            "empties"; result size: "limit=N", "skip=N", "sample=N", "truncate=N";
            fragment kinds: "any", "document", "properties", "locks"; frequency
            counting: "fragment-frequency", "item-frequency"; index selection:
            "coordinate-system=name", "precision=value", "type=long-lat-point",
            "type=point"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts points to fragments the query selects, and frequencies are counted
            over those fragments only. Selection is unfiltered, so a point need only
            occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-geospatial-boxes
        """
        expr: XqyExpression = Cts.element_geospatial_boxes(
            element_names=element_names,
            latitude_bounds=latitude_bounds,
            longitude_bounds=longitude_bounds,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def element_geospatial_value_match(
        self,
        element_names: StringInput,
        pattern: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-geospatial-value-match`` via ``/v1/eval``.

        Lists entries of the element geospatial value lexicon that match a pattern.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        pattern : str | int | float | bool | XqyExpression
            Pattern to match, of the same type as the lexicon.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; index selection:
            "coordinate-system=name", "precision=value", "type=long-lat-point",
            "type=point"; result size: "limit=N", "skip=N", "sample=N", "truncate=N";
            scoring: "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-geospatial-value-match
        """
        expr: XqyExpression = Cts.element_geospatial_value_match(
            element_names=element_names,
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def element_geospatial_values(
        self,
        element_names: StringInput,
        *,
        start: XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-geospatial-values`` via ``/v1/eval``.

        Lists the entries of the element geospatial value lexicon.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        start : XqyExpression | None
            First value to return; when absent from the lexicon, the result starts at
            the next value.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; index selection:
            "coordinate-system=name", "precision=value", "type=long-lat-point",
            "type=point"; result size: "limit=N", "skip=N", "sample=N", "truncate=N";
            scoring: "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-geospatial-values
        """
        expr: XqyExpression = Cts.element_geospatial_values(
            element_names=element_names,
            start=start,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def element_pair_geospatial_boxes(
        self,
        parent_element_names: str
        | list[str]
        | XqyExpression
        | list[XqyExpression]
        | None,
        latitude_names: StringInput,
        longitude_names: StringInput,
        *,
        latitude_bounds: float
        | list[float]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        longitude_bounds: float
        | list[float]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-pair-geospatial-boxes`` via ``/v1/eval``.

        Returns boxes derived from the specified element point lexicon(s).

        Parameters
        ----------
        parent_element_names : StringInput
            One or more element QNames.
        latitude_names : StringInput
            One or more element QNames.
        longitude_names : StringInput
            One or more element QNames.
        latitude_bounds : FloatInput
            Latitude bucket boundaries, strictly increasing (otherwise an error is
            raised).
        longitude_bounds : FloatInput
            Longitude bucket boundaries, strictly increasing (otherwise an error is
            raised).
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; bucket output:
            "gridded", "empties"; result size: "limit=N", "skip=N", "sample=N",
            "truncate=N"; fragment kinds: "any", "document", "properties", "locks";
            frequency counting: "fragment-frequency", "item-frequency"; index selection:
            "coordinate-system=name", "precision=value"; scoring: "score-logtfidf",
            "score-logtf", "score-simple", "score-random", "score-zero"; evaluation:
            "checked", "unchecked", "too-many-positions-error", "eager", "lazy",
            "concurrent"; result format: "map". The native reference describes each
            option.
        query : str | XqyExpression | None
            Restricts points to fragments the query selects, and frequencies are counted
            over those fragments only. Selection is unfiltered, so a point need only
            occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-pair-geospatial-boxes
        """
        expr: XqyExpression = Cts.element_pair_geospatial_boxes(
            parent_element_names=parent_element_names,
            latitude_names=latitude_names,
            longitude_names=longitude_names,
            latitude_bounds=latitude_bounds,
            longitude_bounds=longitude_bounds,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def element_pair_geospatial_value_match(
        self,
        element_names: StringInput,
        latitude_names: StringInput,
        longitude_names: StringInput,
        pattern: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-pair-geospatial-value-match`` via ``/v1/eval``.

        Lists entries of the element pair geospatial value lexicon that match a pattern.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        latitude_names : StringInput
            One or more latitude element QNames.
        longitude_names : StringInput
            One or more longitude element QNames.
        pattern : str | int | float | bool | XqyExpression
            Pattern to match, of the same type as the lexicon.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; index selection:
            "coordinate-system=name", "precision=value"; result size: "limit=N",
            "skip=N", "sample=N", "truncate=N"; scoring: "score-logtfidf",
            "score-logtf", "score-simple", "score-random", "score-zero"; evaluation:
            "checked", "unchecked", "too-many-positions-error", "eager", "lazy",
            "concurrent"; result format: "map". The native reference describes each
            option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-pair-geospatial-value-match
        """
        expr: XqyExpression = Cts.element_pair_geospatial_value_match(
            element_names=element_names,
            latitude_names=latitude_names,
            longitude_names=longitude_names,
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def element_pair_geospatial_values(
        self,
        element_names: StringInput,
        latitude_names: StringInput,
        longitude_names: StringInput,
        *,
        start: XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-pair-geospatial-values`` via ``/v1/eval``.

        Lists the entries of the element-pair geospatial value lexicon.

        Parameters
        ----------
        element_names : StringInput
            QNames of the elements that contain the latitude and longitude children.
        latitude_names : StringInput
            One or more latitude element QNames.
        longitude_names : StringInput
            One or more longitude element QNames.
        start : XqyExpression | None
            First value to return; when absent from the lexicon, the result starts at
            the next value.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; index selection:
            "coordinate-system=name", "precision=value"; result size: "limit=N",
            "skip=N", "sample=N", "truncate=N"; scoring: "score-logtfidf",
            "score-logtf", "score-simple", "score-random", "score-zero"; evaluation:
            "checked", "unchecked", "too-many-positions-error", "eager", "lazy",
            "concurrent"; result format: "map". The native reference describes each
            option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-pair-geospatial-values
        """
        expr: XqyExpression = Cts.element_pair_geospatial_values(
            element_names=element_names,
            latitude_names=latitude_names,
            longitude_names=longitude_names,
            start=start,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def element_value_co_occurrences(
        self,
        element_name_1: str | XqyExpression,
        element_name_2: str | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:element-value-co-occurrences`` via ``/v1/eval``.

        Lists pairs of element value lexicon entries found together in one fragment.

        Parameters
        ----------
        element_name_1 : str | XqyExpression
            An element QName.
        element_name_2 : str | XqyExpression
            An element QName.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; co-occurrence:
            "ordered", "proximity=N"; fragment kinds: "any", "document", "properties",
            "locks"; frequency counting: "fragment-frequency", "item-frequency"; index
            selection: "type=type", "type-1=type", "type-2=type", "collation=URI",
            "collation-1=URI", "collation-2=URI", "timezone=TZ",
            "coordinate-system=name", "precision=value"; result size: "limit=N",
            "skip=N", "sample=N", "truncate=N"; scoring: "score-logtfidf",
            "score-logtf", "score-simple", "score-random", "score-zero"; evaluation:
            "checked", "unchecked", "too-many-positions-error", "eager", "lazy",
            "concurrent"; result format: "map". The native reference describes each
            option.
        query : str | XqyExpression | None
            Restricts co-occurrences to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered, so a pair need
            only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-value-co-occurrences
        """
        expr: XqyExpression = Cts.element_value_co_occurrences(
            element_name_1=element_name_1,
            element_name_2=element_name_2,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def element_value_geospatial_co_occurrences(
        self,
        element_name_1: str | XqyExpression,
        geo_element_name: str | XqyExpression,
        *,
        coord_child_name_1: str | XqyExpression | None = None,
        coord_child_name_2: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:element-value-geospatial-co-occurrences`` via ``/v1/eval``.

        Pairs entries of an element value lexicon with points from a geospatial lexicon
        that occur in the same fragment.

        Parameters
        ----------
        element_name_1 : str | XqyExpression
            QName of the first lexicon; if geospatial it must be a plain element
            geospatial lexicon (prefer ``cts:geospatial-co-occurrences`` for two
            geospatial lexicons).
        geo_element_name : str | XqyExpression
            QName of the second lexicon, which must be geospatial. For child-based
            lexicons give the child QName(s) in ``coord_child_name_*``.
        coord_child_name_1 : str | XqyExpression | None
            Child element, attribute or JSON property of ``geo_element_name`` holding
            the whole point (child lexicon) or the latitude (child pair lexicon); empty
            for other lexicon kinds.
        coord_child_name_2 : str | XqyExpression | None
            Child holding the longitude for a child pair lexicon; empty otherwise.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "geospatial-format=format", "type=type", "type-2=type",
            "collation=URI", "coordinate-system=name", "precision=value", "timezone=TZ";
            result order: "ascending", "descending", "frequency-order", "item-order";
            co-occurrence: "ordered", "reversed", "proximity=N"; fragment kinds: "any",
            "document", "properties", "locks"; frequency counting: "fragment-frequency",
            "item-frequency"; result size: "limit=N", "skip=N", "sample=N",
            "truncate=N"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts co-occurrences to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered, so a pair need
            only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-value-geospatial-co-occurrences
        """
        expr: XqyExpression = Cts.element_value_geospatial_co_occurrences(
            element_name_1=element_name_1,
            geo_element_name=geo_element_name,
            coord_child_name_1=coord_child_name_1,
            coord_child_name_2=coord_child_name_2,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def element_value_match(
        self,
        element_names: StringInput,
        pattern: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-value-match`` via ``/v1/eval``.

        Lists entries of the element value lexicon that match a pattern.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        pattern : str | int | float | bool | XqyExpression
            Pattern to match, of the same type as the lexicon; strings may use
            wildcards.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case and
            diacritic; result order: "ascending", "descending", "frequency-order",
            "item-order"; fragment kinds: "any", "document", "properties", "locks";
            frequency counting: "fragment-frequency", "item-frequency"; index selection:
            "type=type", "collation=URI", "timezone=TZ", "coordinate-system=name",
            "precision=value"; result size: "limit=N", "skip=N", "sample=N",
            "truncate=N"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-value-match
        """
        expr: XqyExpression = Cts.element_value_match(
            element_names=element_names,
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def element_value_ranges(
        self,
        element_names: StringInput,
        *,
        bounds: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:element-value-ranges`` via ``/v1/eval``.

        Groups the entries of the element value lexicon into buckets.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        bounds : AtomicInput
            Bucket boundaries of the lexicon's type, strictly increasing (otherwise an
            error is raised).
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; bucket output:
            "empties"; result size: "limit=N", "skip=N", "sample=N", "truncate=N";
            fragment kinds: "any", "document", "properties", "locks"; frequency
            counting: "fragment-frequency", "item-frequency"; index selection:
            "type=type", "collation=URI", "timezone=TZ", "coordinate-system=name",
            "precision=value"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-value-ranges
        """
        expr: XqyExpression = Cts.element_value_ranges(
            element_names=element_names,
            bounds=bounds,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def element_values(
        self,
        element_names: StringInput,
        *,
        start: str | int | float | bool | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-values`` via ``/v1/eval``.

        Lists the entries of the element value lexicon.

        Parameters
        ----------
        element_names : StringInput
            Element QNames; all their lexicons must share one value type.
        start : str | int | float | bool | XqyExpression | None
            First value to return, of the lexicon's type; when absent from the lexicon,
            the result starts at the next value.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; index selection: "type=type",
            "collation=URI", "timezone=TZ", "coordinate-system=name", "precision=value";
            result size: "limit=N", "skip=N", "sample=N", "truncate=N"; scoring:
            "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-values
        """
        expr: XqyExpression = Cts.element_values(
            element_names=element_names,
            start=start,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def element_walk(
        self,
        node: XqyExpression,
        element: StringInput,
        expr: XqyExpression | list[XqyExpression] | None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:element-walk`` via ``/v1/eval``.

        Copies the node, substituting the result of an expression for each matching
        element.

        Parameters
        ----------
        node : XqyExpression
            Document or element node to process (text nodes are not accepted).
        element : StringInput
            The name of elements to replace.
        expr : XqyExpression | list[XqyExpression] | None
            Replacement expression evaluated per match; it can refer to ``$cts:node``
            and ``$cts:action``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-walk
        """
        operation = Cts.element_walk(node=node, element=element, expr=expr)
        return await self._execute_native(
            operation,
            **_execution_options(self._namespaces, kwargs),
        )

    async def element_word_match(
        self,
        element_names: StringInput,
        pattern: str | XqyExpression | None,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-word-match`` via ``/v1/eval``.

        Lists words of the element word lexicon that match a wildcard pattern.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        pattern : str | XqyExpression | None
            Wildcard pattern to match.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case and
            diacritic; result order: "ascending", "descending"; fragment kinds: "any",
            "document", "properties", "locks"; index selection: "collation=URI"; result
            size: "limit=N", "skip=N", "sample=N", "truncate=N"; scoring:
            "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "concurrent"; result format: "map". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts words to fragments the query selects. Selection is unfiltered, so
            a word need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-word-match
        """
        expr: XqyExpression = Cts.element_word_match(
            element_names=element_names,
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def element_words(
        self,
        element_names: StringInput,
        *,
        start: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:element-words`` via ``/v1/eval``.

        Lists the words of the element word lexicon.

        Parameters
        ----------
        element_names : StringInput
            One or more element QNames.
        start : str | XqyExpression | None
            First word to return; when absent from the lexicon, the result starts at the
            next word in lexicon order.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending"; fragment kinds: "any", "document", "properties",
            "locks"; index selection: "collation=URI"; result size: "limit=N", "skip=N",
            "sample=N", "truncate=N"; scoring: "score-logtfidf", "score-logtf",
            "score-simple", "score-random", "score-zero"; evaluation: "checked",
            "unchecked", "too-many-positions-error", "concurrent"; result format: "map".
            The native reference describes each option.
        query : str | XqyExpression | None
            Restricts words to fragments the query selects. Selection is unfiltered, so
            a word need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-words
        """
        expr: XqyExpression = Cts.element_words(
            element_names=element_names,
            start=start,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def entity_dictionary_get(
        self,
        uri: str | XqyExpression,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:entity-dictionary-get`` via ``/v1/eval``.

        Retrieve an entity dictionary previously cached in the database.

        Parameters
        ----------
        uri : str | XqyExpression
            URI of a previously saved entity dictionary.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:entity-dictionary-get
        """
        expr: XqyExpression = Cts.entity_dictionary_get(uri=uri)
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def entity_highlight(
        self,
        node: XqyExpression,
        expr: XqyExpression | list[XqyExpression] | None,
        *,
        dict: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:entity-highlight`` via ``/v1/eval``.

        Copies the node, substituting the result of an expression for each recognized
        entity.

        Parameters
        ----------
        node : XqyExpression
            Document or element node to process (text nodes are not accepted).
        expr : XqyExpression | list[XqyExpression] | None
            Replacement expression evaluated per entity; it can refer to the ``$cts:*``
            match variables (text, node, entity type, normalized text, start, action).
        dict : XqyExpression | None
            Entity dictionary used to recognize entities; there is currently no default,
            so pass one.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:entity-highlight
        """
        operation = Cts.entity_highlight(node=node, expr=expr, dict=dict)
        return await self._execute_native(
            operation,
            **_execution_options(self._namespaces, kwargs),
        )

    async def entity_walk(
        self,
        node: XqyExpression,
        expr: XqyExpression | list[XqyExpression] | None,
        *,
        dict: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:entity-walk`` via ``/v1/eval``.

        Visits each recognized entity in a document or element and evaluates an
        expression for it.

        Parameters
        ----------
        node : XqyExpression
            Document or element node to process (text nodes are not accepted).
        expr : XqyExpression | list[XqyExpression] | None
            Expression evaluated per entity; it can refer to the ``$cts:*`` match
            variables (text, node, entity type, normalized text, entity ID, start,
            action).
        dict : XqyExpression | None
            Entity dictionary used to recognize entities; there is currently no default,
            so pass one.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:entity-walk
        """
        operation = Cts.entity_walk(node=node, expr=expr, dict=dict)
        return await self._execute_native(
            operation,
            **_execution_options(self._namespaces, kwargs),
        )

    async def field_value_co_occurrences(
        self,
        field_name_1: str | XqyExpression,
        field_name_2: str | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:field-value-co-occurrences`` via ``/v1/eval``.

        Lists pairs of field value lexicon entries found together in one fragment.

        Parameters
        ----------
        field_name_1 : str | XqyExpression
            A string.
        field_name_2 : str | XqyExpression
            A string.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; co-occurrence:
            "ordered", "proximity=N"; fragment kinds: "any", "document", "properties",
            "locks"; frequency counting: "fragment-frequency", "item-frequency"; index
            selection: "type=type", "type-1=type", "type-2=type", "collation=URI",
            "collation-1=URI", "collation-2=URI", "timezone=TZ",
            "coordinate-system=name", "precision=value"; result size: "limit=N",
            "skip=N", "sample=N", "truncate=N"; scoring: "score-logtfidf",
            "score-logtf", "score-simple", "score-random", "score-zero"; evaluation:
            "checked", "unchecked", "too-many-positions-error", "eager", "lazy",
            "concurrent"; result format: "map". The native reference describes each
            option.
        query : str | XqyExpression | None
            Restricts co-occurrences to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered, so a pair need
            only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:field-value-co-occurrences
        """
        expr: XqyExpression = Cts.field_value_co_occurrences(
            field_name_1=field_name_1,
            field_name_2=field_name_2,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def field_value_match(
        self,
        field_names: StringInput,
        pattern: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:field-value-match`` via ``/v1/eval``.

        Lists entries of the field value lexicon that match a pattern.

        Parameters
        ----------
        field_names : StringInput
            One or more field names.
        pattern : str | int | float | bool | XqyExpression
            Pattern to match, of the same type as the lexicon; strings may use
            wildcards.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case and
            diacritic; result order: "ascending", "descending", "frequency-order",
            "item-order"; fragment kinds: "any", "document", "properties", "locks";
            frequency counting: "fragment-frequency", "item-frequency"; index selection:
            "type=type", "collation=URI", "timezone=TZ", "coordinate-system=name",
            "precision=value"; result size: "limit=N", "skip=N", "sample=N",
            "truncate=N"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent"; result format:
            "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:field-value-match
        """
        expr: XqyExpression = Cts.field_value_match(
            field_names=field_names,
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def field_value_ranges(
        self,
        field_names: StringInput,
        *,
        bounds: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:field-value-ranges`` via ``/v1/eval``.

        Groups the entries of the field value lexicon into buckets.

        Parameters
        ----------
        field_names : StringInput
            One or more field names.
        bounds : AtomicInput
            Bucket boundaries of the lexicon's type, strictly increasing (otherwise an
            error is raised).
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; bucket output:
            "empties"; result size: "limit=N", "skip=N", "sample=N", "truncate=N";
            fragment kinds: "any", "document", "properties", "locks"; frequency
            counting: "fragment-frequency", "item-frequency"; index selection:
            "type=type", "collation=URI", "timezone=TZ", "coordinate-system=name",
            "precision=value"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:field-value-ranges
        """
        expr: XqyExpression = Cts.field_value_ranges(
            field_names=field_names,
            bounds=bounds,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def field_values(
        self,
        field_names: StringInput,
        *,
        start: str | int | float | bool | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:field-values`` via ``/v1/eval``.

        Lists the entries of the field value lexicon.

        Parameters
        ----------
        field_names : StringInput
            One or more field names.
        start : str | int | float | bool | XqyExpression | None
            First value to return, of the lexicon's type; when absent from the lexicon,
            the result starts at the next value.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; fragment kinds:
            "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; index selection: "type=type",
            "collation=URI", "timezone=TZ"; result size: "limit=N", "skip=N",
            "sample=N", "truncate=N"; scoring: "score-logtfidf", "score-logtf",
            "score-simple", "score-random", "score-zero"; evaluation: "checked",
            "unchecked", "too-many-positions-error", "eager", "lazy", "concurrent";
            result format: "map". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Fragments are selected as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:field-values
        """
        expr: XqyExpression = Cts.field_values(
            field_names=field_names,
            start=start,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def field_word_match(
        self,
        field_names: StringInput,
        pattern: str | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:field-word-match`` via ``/v1/eval``.

        Lists words of the field word lexicon that match a wildcard pattern.

        Parameters
        ----------
        field_names : StringInput
            One or more field names.
        pattern : str | XqyExpression
            Wildcard pattern to match.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case and
            diacritic; result order: "ascending", "descending"; fragment kinds: "any",
            "document", "properties", "locks"; index selection: "collation=URI"; result
            size: "limit=N", "skip=N", "sample=N", "truncate=N"; scoring:
            "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "concurrent"; result format: "map". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts words to fragments the query selects. Selection is unfiltered, so
            a word need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:field-word-match
        """
        expr: XqyExpression = Cts.field_word_match(
            field_names=field_names,
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def field_words(
        self,
        field_names: StringInput,
        *,
        start: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:field-words`` via ``/v1/eval``.

        Lists the words of the field word lexicon.

        Parameters
        ----------
        field_names : StringInput
            One or more field names.
        start : str | XqyExpression | None
            First word to return; when absent from the lexicon, the result starts at the
            next word in lexicon order.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending"; fragment kinds: "any", "document", "properties",
            "locks"; index selection: "collation=URI"; result size: "limit=N", "skip=N",
            "sample=N", "truncate=N"; scoring: "score-logtfidf", "score-logtf",
            "score-simple", "score-random", "score-zero"; evaluation: "checked",
            "unchecked", "too-many-positions-error", "concurrent"; result format: "map".
            The native reference describes each option.
        query : str | XqyExpression | None
            Restricts words to fragments the query selects. Selection is unfiltered, so
            a word need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:field-words
        """
        expr: XqyExpression = Cts.field_words(
            field_names=field_names,
            start=start,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def fitness(
        self,
        *,
        node: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:fitness`` via ``/v1/eval``.

        Gives the fitness of the given node, defaulting to the context node.

        Parameters
        ----------
        node : XqyExpression | None
            Node to evaluate, usually a ``cts:search`` result item.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:fitness
        """
        expr: XqyExpression = Cts.fitness(node=node)
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def frequency(
        self,
        value: XqyExpression,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:frequency`` via ``/v1/eval``.

        Gives how often a value returned by a lexicon lookup occurs.

        Parameters
        ----------
        value : XqyExpression
            Value returned by a lexicon function such as ``cts:values`` or
            ``cts:words``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:frequency
        """
        expr: XqyExpression = Cts.frequency(value=value)
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def geospatial_boxes(
        self,
        geo_indexes: XqyExpression | list[XqyExpression] | None,
        *,
        latitude_bounds: float
        | list[float]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        longitude_bounds: float
        | list[float]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:geospatial-boxes`` via ``/v1/eval``.

        Returns boxes derived from the specified point lexicon(s).

        Parameters
        ----------
        geo_indexes : XqyExpression | list[XqyExpression] | None
            A sequence of references to geospatial indexes.
        latitude_bounds : FloatInput
            Latitude bucket boundaries, strictly increasing (otherwise an error is
            raised).
        longitude_bounds : FloatInput
            Longitude bucket boundaries, strictly increasing (otherwise an error is
            raised).
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; bucket output:
            "gridded", "empties"; result size: "limit=N", "skip=N", "sample=N",
            "truncate=N"; fragment kinds: "any", "document", "properties", "locks";
            frequency counting: "fragment-frequency", "item-frequency"; index selection:
            "coordinate-system=name", "precision=value", "type=long-lat-point",
            "type=point"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent", "map". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts points to fragments the query selects, and frequencies are counted
            over those fragments only. Selection is unfiltered, so a point need only
            occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:geospatial-boxes
        """
        expr: XqyExpression = Cts.geospatial_boxes(
            geo_indexes=geo_indexes,
            latitude_bounds=latitude_bounds,
            longitude_bounds=longitude_bounds,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def geospatial_co_occurrences(
        self,
        geo_element_name_1: str | XqyExpression,
        geo_element_name_2: str | XqyExpression,
        *,
        child_1_name_1: str | XqyExpression | None = None,
        child_1_name_2: str | XqyExpression | None = None,
        child_2_name_1: str | XqyExpression | None = None,
        child_2_name_2: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:geospatial-co-occurrences`` via ``/v1/eval``.

        Find value co-occurrences from two geospatial lexicons.

        Parameters
        ----------
        geo_element_name_1 : str | XqyExpression
            QName of the first lexicon, which must be geospatial. For child-based
            lexicons give the child QName(s) in ``child_1_name_*``.
        geo_element_name_2 : str | XqyExpression
            QName of the second lexicon, which must be geospatial. For child-based
            lexicons give the child QName(s) in ``child_2_name_*``.
        child_1_name_1 : str | XqyExpression | None
            Child of ``geo_element_name_1`` holding the whole point (child lexicon) or
            the latitude (child pair lexicon); empty otherwise.
        child_1_name_2 : str | XqyExpression | None
            Longitude child of ``geo_element_name_1`` for a child pair lexicon; empty
            otherwise.
        child_2_name_1 : str | XqyExpression | None
            Child of ``geo_element_name_2`` holding the whole point (child lexicon) or
            the latitude (child pair lexicon); empty otherwise.
        child_2_name_2 : str | XqyExpression | None
            Longitude child of ``geo_element_name_2`` for a child pair lexicon; empty
            otherwise.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "geospatial-format=format", "geospatial-format-1=format",
            "geospatial-format-2=format", "coordinate-system=name",
            "coordinate-system-1=string", "coordinate-system-2=string"; result order:
            "ascending", "descending", "frequency-order", "item-order"; co-occurrence:
            "ordered", "reversed", "proximity=N"; fragment kinds: "any", "document",
            "properties", "locks"; frequency counting: "fragment-frequency",
            "item-frequency"; result size: "limit=N", "skip=N", "sample=N",
            "truncate=N"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent", "map". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts co-occurrences to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered, so a pair need
            only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:geospatial-co-occurrences
        """
        expr: XqyExpression = Cts.geospatial_co_occurrences(
            geo_element_name_1=geo_element_name_1,
            geo_element_name_2=geo_element_name_2,
            child_1_name_1=child_1_name_1,
            child_1_name_2=child_1_name_2,
            child_2_name_1=child_2_name_1,
            child_2_name_2=child_2_name_2,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def highlight(
        self,
        node: XqyExpression,
        query: str | XqyExpression,
        expr: XqyExpression | list[XqyExpression] | None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:highlight`` via ``/v1/eval``.

        Copies the node, substituting the result of an expression for each text match of
        the query.

        Parameters
        ----------
        node : XqyExpression
            Document or element node to process (text nodes are not accepted).
        query : str | XqyExpression
            Query whose text matches are processed; a plain string acts as a word query.
        expr : XqyExpression | list[XqyExpression] | None
            Replacement expression evaluated per match; it can refer to the ``$cts:*``
            match variables (text, node, queries, start, action).
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:highlight
        """
        operation = Cts.highlight(node=node, query=query, expr=expr)
        return await self._execute_native(
            operation,
            **_execution_options(self._namespaces, kwargs),
        )

    async def json_property_word_match(
        self,
        property_names: StringInput,
        pattern: str | XqyExpression | None,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:json-property-word-match`` via ``/v1/eval``.

        Lists words of the JSON property word lexicon that match a wildcard pattern.

        Parameters
        ----------
        property_names : StringInput
            One or more property names.
        pattern : str | XqyExpression | None
            Wildcard pattern to match.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case and
            diacritic; result order: "ascending", "descending"; fragment kinds: "any",
            "document", "properties", "locks"; index selection: "collation=URI"; result
            size: "limit=N", "skip=N", "sample=N", "truncate=N"; scoring:
            "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "concurrent", "map". The native reference
            describes each option.
        query : str | XqyExpression | None
            Restricts words to fragments the query selects. Selection is unfiltered, so
            a word need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:json-property-word-match
        """
        expr: XqyExpression = Cts.json_property_word_match(
            property_names=property_names,
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def json_property_words(
        self,
        property_names: StringInput,
        *,
        start: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:json-property-words`` via ``/v1/eval``.

        Lists the words of the JSON property word lexicon.

        Parameters
        ----------
        property_names : StringInput
            One or more property names.
        start : str | XqyExpression | None
            First word to return; when absent from the lexicon, the result starts at the
            next word in lexicon order.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending"; fragment kinds: "any", "document", "properties",
            "locks"; index selection: "collation=URI"; result size: "limit=N", "skip=N",
            "sample=N", "truncate=N"; scoring: "score-logtfidf", "score-logtf",
            "score-simple", "score-random", "score-zero"; evaluation: "checked",
            "unchecked", "too-many-positions-error", "concurrent", "map". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts words to fragments the query selects. Selection is unfiltered, so
            a word need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:json-property-words
        """
        expr: XqyExpression = Cts.json_property_words(
            property_names=property_names,
            start=start,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def linear_model(
        self,
        values: XqyExpression | list[XqyExpression] | None,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:linear-model`` via ``/v1/eval``.

        Returns a linear model that fits the frequency-weighted data set.

        Parameters
        ----------
        values : XqyExpression | list[XqyExpression] | None
            Exactly two numeric range index references; any other count yields an empty
            result.
        options : StringInput
            Aggregate options, as for ``cts:aggregate``.
        query : str | XqyExpression | None
            Restricts the input values to fragments the query selects, as for
            ``cts:aggregate``.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks, as for ``cts:aggregate``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:linear-model
        """
        expr: XqyExpression = Cts.linear_model(
            values=values,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def match_regions(
        self,
        range_indexes: XqyExpression | list[XqyExpression] | None,
        operation: str | XqyExpression,
        regions: XqyExpression | list[XqyExpression] | None,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:match-regions`` via ``/v1/eval``.

        Locates regions in documents that relate spatially to the given regions.

        Parameters
        ----------
        range_indexes : XqyExpression | list[XqyExpression] | None
            Range indexes holding serialized regions to compare.
        operation : str | XqyExpression
            Spatial relationship to test: contains, covered-by, covers, crosses,
            disjoint, equals, intersects, overlaps, touches or within.
        regions : XqyExpression | list[XqyExpression] | None
            Regions to compare with; a relationship with any one is enough.
        options : StringInput
            Native option strings. Options by purpose - index selection:
            "coordinate-system=value", "precision=value"; distance units: "units=value";
            result format: "strings"; fragment kinds: "any", "document", "properties",
            "locks"; frequency counting: "fragment-frequency", "item-frequency";
            evaluation: "checked", "unchecked", "too-many-positions-error",
            "concurrent". The native reference describes each option.
        query : str | XqyExpression | None
            Restricts the comparison to fragments the query selects, which also scope
            the frequencies. Selection is unfiltered.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:match-regions
        """
        expr: XqyExpression = Cts.match_regions(
            range_indexes=range_indexes,
            operation=operation,
            regions=regions,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def max(
        self,
        range_index: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:max`` via ``/v1/eval``.

        Returns the maximal value given a value lexicon.

        Parameters
        ----------
        range_index : XqyExpression
            Reference to a range index.
        options : StringInput
            Aggregate options, as for ``cts:aggregate``.
        query : str | XqyExpression | None
            Restricts the input values to fragments the query selects, as for
            ``cts:aggregate``.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks, as for ``cts:aggregate``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:max
        """
        expr: XqyExpression = Cts.max(
            range_index=range_index,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def median(
        self,
        arg: FloatInput,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:median`` via ``/v1/eval``.

        Returns a frequency-weighted median of a sequence.

        Parameters
        ----------
        arg : FloatInput
            Values to evaluate, normally obtained from a lexicon lookup.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:median
        """
        expr: XqyExpression = Cts.median(arg=arg)
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def min(
        self,
        range_index: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:min`` via ``/v1/eval``.

        Returns the minimal value given a value lexicon.

        Parameters
        ----------
        range_index : XqyExpression
            Reference to a range index.
        options : StringInput
            Aggregate options, as for ``cts:aggregate``.
        query : str | XqyExpression | None
            Restricts the input values to fragments the query selects, as for
            ``cts:aggregate``.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks, as for ``cts:aggregate``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:min
        """
        expr: XqyExpression = Cts.min(
            range_index=range_index,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def part_of_speech(
        self,
        token: XqyExpression,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:part-of-speech`` via ``/v1/eval``.

        Returns the part of speech for a cts:token, if any.

        Parameters
        ----------
        token : XqyExpression
            A token, as returned from cts:tokenize .
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:part-of-speech
        """
        expr: XqyExpression = Cts.part_of_speech(token=token)
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def percent_rank(
        self,
        arg: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None,
        value: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:percent-rank`` via ``/v1/eval``.

        Gives a value's rank within a data set as a percentage.

        Parameters
        ----------
        arg : AtomicInput
            The sequence of values.
        value : str | int | float | bool | XqyExpression
            The value to be "ranked".
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending" (default), "descending"; index selection: "collation=URI",
            "coordinate-system=name". The native reference describes each option.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:percent-rank
        """
        expr: XqyExpression = Cts.percent_rank(arg=arg, value=value, options=options)
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def percentile(
        self,
        arg: FloatInput,
        p: FloatInput,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:percentile`` via ``/v1/eval``.

        Computes the value at each requested percentage of the data set.

        Parameters
        ----------
        arg : FloatInput
            Values to evaluate, normally obtained from a lexicon lookup.
        p : FloatInput
            The sequence of percentage(s).
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:percentile
        """
        expr: XqyExpression = Cts.percentile(arg=arg, p=p)
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def period_compare(
        self,
        period_1: XqyExpression,
        operator: str | XqyExpression,
        period_2: XqyExpression,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:period-compare`` via ``/v1/eval``.

        Compares two periods using the specified comparison operator.

        Parameters
        ----------
        period_1 : XqyExpression
            The first period to compare.
        operator : str | XqyExpression
            A comparison operator.
        period_2 : XqyExpression
            The second period to compare against the first.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:period-compare
        """
        expr: XqyExpression = Cts.period_compare(
            period_1=period_1,
            operator=operator,
            period_2=period_2,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def quality(
        self,
        *,
        node: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:quality`` via ``/v1/eval``.

        Gives the quality of the given node, defaulting to the context node.

        Parameters
        ----------
        node : XqyExpression | None
            Node to evaluate, usually a ``cts:search`` result item.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:quality
        """
        expr: XqyExpression = Cts.quality(node=node)
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def rank(
        self,
        arg: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None,
        value: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:rank`` via ``/v1/eval``.

        Gives a value's position within a data set.

        Parameters
        ----------
        arg : AtomicInput
            The sequence of values.
        value : str | int | float | bool | XqyExpression
            The value to be "ranked".
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending" (default), "descending"; index selection: "collation=URI",
            "coordinate-system=name". The native reference describes each option.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:rank
        """
        expr: XqyExpression = Cts.rank(arg=arg, value=value, options=options)
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def register(
        self,
        query: str | XqyExpression,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:register`` via ``/v1/eval``.

        Register a query for later use.

        Parameters
        ----------
        query : str | XqyExpression
            A query to register.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:register
        """
        expr: XqyExpression = Cts.register(query=query)
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def relevance_info(
        self,
        *,
        node: XqyExpression | None = None,
        output_kind: str | XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:relevance-info`` via ``/v1/eval``.

        Return the relevance score computation report for a node.

        Parameters
        ----------
        node : XqyExpression | None
            Node to evaluate, usually a ``cts:search`` result item; defaults to the
            context node.
        output_kind : str | XqyExpression | None
            Result shape: "element" (default, XML) or "object" (map).
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:relevance-info
        """
        expr: XqyExpression = Cts.relevance_info(node=node, output_kind=output_kind)
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def remainder(
        self,
        *,
        node: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:remainder`` via ``/v1/eval``.

        Estimates how many results remain from the given node (default: context node)
        onward.

        Parameters
        ----------
        node : XqyExpression | None
            Node to evaluate, usually a ``cts:search`` result; for the first result the
            estimate covers the whole search.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:remainder
        """
        expr: XqyExpression = Cts.remainder(node=node)
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def score(
        self,
        *,
        node: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:score`` via ``/v1/eval``.

        Gives the score of the given node, defaulting to the context node.

        Parameters
        ----------
        node : XqyExpression | None
            Node to evaluate, usually a ``cts:search`` result item.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:score
        """
        expr: XqyExpression = Cts.score(node=node)
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def stddev(
        self,
        range_index: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:stddev`` via ``/v1/eval``.

        Computes the frequency-weighted sample standard deviation of a value lexicon.

        Parameters
        ----------
        range_index : XqyExpression
            Reference to a numeric range index.
        options : StringInput
            Aggregate options, as for ``cts:aggregate``.
        query : str | XqyExpression | None
            Restricts the input values to fragments the query selects, as for
            ``cts:aggregate``.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks, as for ``cts:aggregate``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:stddev
        """
        expr: XqyExpression = Cts.stddev(
            range_index=range_index,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def stddev_p(
        self,
        range_index: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:stddev-p`` via ``/v1/eval``.

        Computes the frequency-weighted standard deviation of the population of a value
        lexicon.

        Parameters
        ----------
        range_index : XqyExpression
            Reference to a numeric range index.
        options : StringInput
            Aggregate options, as for ``cts:aggregate``.
        query : str | XqyExpression | None
            Restricts the input values to fragments the query selects, as for
            ``cts:aggregate``.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks, as for ``cts:aggregate``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:stddev-p
        """
        expr: XqyExpression = Cts.stddev_p(
            range_index=range_index,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def stem(
        self,
        text: str | XqyExpression,
        *,
        language: str | XqyExpression | None = None,
        part_of_speech: str | XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:stem`` via ``/v1/eval``.

        Returns the stem(s) for a word.

        Parameters
        ----------
        text : str | XqyExpression
            A word or phrase to stem.
        language : str | XqyExpression | None
            Stemming language; the database default when omitted.
        part_of_speech : str | XqyExpression | None
            Part of speech for stemming, unspecified by default; meant for testing
            custom stemmers.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:stem
        """
        expr: XqyExpression = Cts.stem(
            text=text,
            language=language,
            part_of_speech=part_of_speech,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def sum_aggregate(
        self,
        range_index: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:sum-aggregate`` via ``/v1/eval``.

        Returns the sum of the values given a value lexicon.

        Parameters
        ----------
        range_index : XqyExpression
            Reference to a range index.
        options : StringInput
            Aggregate options, as for ``cts:aggregate``.
        query : str | XqyExpression | None
            Restricts the input values to fragments the query selects, as for
            ``cts:aggregate``.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks, as for ``cts:aggregate``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:sum-aggregate
        """
        expr: XqyExpression = Cts.sum_aggregate(
            range_index=range_index,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def thresholds(
        self,
        computed_labels: XqyExpression | list[XqyExpression] | None,
        known_labels: XqyExpression | list[XqyExpression] | None,
        *,
        recall_weight: float | XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:thresholds`` via ``/v1/eval``.

        Evaluates classifier output against known labels, giving precision, recall, F
        measure and suggested thresholds per class.

        Parameters
        ----------
        computed_labels : XqyExpression | list[XqyExpression] | None
            Label elements produced by ``cts:classify`` for the evaluation documents.
        known_labels : XqyExpression | list[XqyExpression] | None
            Correct label elements for the same documents.
        recall_weight : float | XqyExpression | None
            Non-negative weight of recall in the F measure: 0 gives precision only, +INF
            recall only, 1 (default) the harmonic mean.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:thresholds
        """
        expr: XqyExpression = Cts.thresholds(
            computed_labels=computed_labels,
            known_labels=known_labels,
            recall_weight=recall_weight,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def tokenize(
        self,
        text: str | XqyExpression,
        *,
        language: str | XqyExpression | None = None,
        field: str | XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:tokenize`` via ``/v1/eval``.

        Tokenizes text into words, punctuation, and spaces.

        Parameters
        ----------
        text : str | XqyExpression
            A word or phrase to tokenize.
        language : str | XqyExpression | None
            Tokenization language; the database default when omitted.
        field : str | XqyExpression | None
            Field whose custom tokenizer overrides apply; default rules otherwise.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:tokenize
        """
        expr: XqyExpression = Cts.tokenize(text=text, language=language, field=field)
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def train(
        self,
        training_nodes: XqyExpression | list[XqyExpression] | None,
        labels: XqyExpression | list[XqyExpression] | None,
        *,
        options: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:train`` via ``/v1/eval``.

        Trains classifiers from labeled example nodes.

        Parameters
        ----------
        training_nodes : XqyExpression | list[XqyExpression] | None
            Example nodes representing class members.
        labels : XqyExpression | list[XqyExpression] | None
            Labels for the training nodes, in the same order.
        options : XqyExpression | None
            Training settings, as a ``cts:train`` namespace element or a map (camelCase
            keys). They cover the classifier form (``weights`` or ``supports``), the
            kernel used to compare documents, per-document term limit, maximum support
            per training node, minimum term weight, solver tolerance, epsilon and
            iteration limit, class thresholds (see ``cts:thresholds``), and whether the
            database index configuration chooses the terms. Indexing options in the
            ``http://marklogic.com/xdmp/database`` namespace select the terms, as for
            ``cts:distinctive-terms``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:train
        """
        expr: XqyExpression = Cts.train(
            training_nodes=training_nodes,
            labels=labels,
            options=options,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def triple_value_statistics(
        self,
        *,
        values: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:triple-value-statistics`` via ``/v1/eval``.

        Returns statistics from the triple index for the values given.

        Parameters
        ----------
        values : AtomicInput
            The values to look up.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:triple-value-statistics
        """
        expr: XqyExpression = Cts.triple_value_statistics(
            values=values,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def triples(
        self,
        *,
        subject: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        predicate: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        object: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        operator: StringInput = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:triples`` via ``/v1/eval``.

        Returns values from the triple index.

        Parameters
        ----------
        subject : AtomicInput
            Subjects to match; any one is enough, and an empty sequence matches every
            value.
        predicate : AtomicInput
            Predicates to match; any one is enough, and an empty sequence matches every
            value.
        object : AtomicInput
            Objects to match; any one is enough, and an empty sequence matches every
            value.
        operator : StringInput
            One operator applied to the objects, or three operators for subjects,
            predicates and objects in turn; "=" when omitted. Accepted operators:
            "sameTerm", "<", "<=", ">", ">=", "=", "!=". The native reference defines
            each comparison.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "order-pso", "order-sop", "order-ops"; result format: "quads"; fragment
            kinds: "any", "document", "properties", "locks"; frequency counting:
            "fragment-frequency", "item-frequency"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered, as in an
            unfiltered search, so a value need only occur in a selected fragment.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:triples
        """
        expr: XqyExpression = Cts.triples(
            subject=subject,
            predicate=predicate,
            object=object,
            operator=operator,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    @overload
    async def uri_match(
        self,
        pattern: str | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        output_type: type[bytes],
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[bytes]: ...

    @overload
    async def uri_match(
        self,
        pattern: str | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        output_type: type[str] | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[str]: ...

    async def uri_match(
        self,
        pattern: str | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        output_type: type[str] | type[bytes] | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[str] | list[bytes]:
        """Execute ``cts:uri-match`` via ``/v1/eval``.

        Lists entries of the URI lexicon that match a pattern.

        Parameters
        ----------
        pattern : str | XqyExpression
            Wildcard pattern to match.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case and
            diacritic; result order: "ascending", "descending", "frequency-order",
            "item-order"; fragment kinds: "any", "document", "properties", "locks";
            result size: "limit=N", "skip=N", "sample=N", "truncate=N"; scoring:
            "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent", "map". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts the result to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        output_type : type[str] | type[bytes] | None, default None
            Client-side conversion of URI strings to str or bytes. None keeps
            the native URI strings; this is not a cts function argument.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list[str] | list[bytes]
            URI strings by default, or bytes when output_type=bytes.
            Empty when no URIs match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:uri-match
        """
        expr: XqyExpression = Cts.uri_match(
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _positioned(expr, pos)
        return cast(
            "list[str] | list[bytes]",
            await self._execute_native(
                expr,
                output_type=output_type,
                **_execution_options(self._namespaces, kwargs),
            ),
        )

    async def valid_document_patch_path(
        self,
        string: str | XqyExpression,
        *,
        map: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:valid-document-patch-path`` via ``/v1/eval``.

        Checks whether a path is usable in a document patch, resolving prefixes from the
        optional namespace map.

        Parameters
        ----------
        string : str | XqyExpression
            The path to be tested as a string.
        map : XqyExpression | None
            Map from namespace prefix to namespace URI, added to the in-scope bindings
            used for the path.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:valid-document-patch-path
        """
        expr: XqyExpression = Cts.valid_document_patch_path(string=string, map=map)
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def valid_extract_path(
        self,
        string: str | XqyExpression,
        *,
        map: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:valid-extract-path`` via ``/v1/eval``.

        Checks whether a path is usable for extracting document data, resolving prefixes
        from the optional namespace map.

        Parameters
        ----------
        string : str | XqyExpression
            The path to be tested as a string.
        map : XqyExpression | None
            Map from namespace prefix to namespace URI, added to the in-scope bindings
            used for the path.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:valid-extract-path
        """
        expr: XqyExpression = Cts.valid_extract_path(string=string, map=map)
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def valid_index_path(
        self,
        string: str | XqyExpression,
        ignorens: bool | XqyExpression,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:valid-index-path`` via ``/v1/eval``.

        Checks whether a path is valid for a path index, resolving prefixes from the
        server environment.

        Parameters
        ----------
        string : str | XqyExpression
            The path to be tested as a string.
        ignorens : bool | XqyExpression
            Ignore namespace prefix binding errors.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:valid-index-path
        """
        expr: XqyExpression = Cts.valid_index_path(string=string, ignorens=ignorens)
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def valid_optic_path(
        self,
        string: str | XqyExpression,
        *,
        map: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:valid-optic-path`` via ``/v1/eval``.

        Checks whether a path is usable in an Optic expression, resolving prefixes from
        the optional namespace map.

        Parameters
        ----------
        string : str | XqyExpression
            The path to be tested as a string.
        map : XqyExpression | None
            Map from namespace prefix to namespace URI, added to the in-scope bindings
            used for the path.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:valid-optic-path
        """
        expr: XqyExpression = Cts.valid_optic_path(string=string, map=map)
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def valid_tde_context(
        self,
        string: str | XqyExpression,
        *,
        map: XqyExpression | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:valid-tde-context`` via ``/v1/eval``.

        Checks whether a path is usable as a TDE template context, resolving prefixes
        from the optional namespace map.

        Parameters
        ----------
        string : str | XqyExpression
            The path to be tested as a string.
        map : XqyExpression | None
            Map from namespace prefix to namespace URI, added to the in-scope bindings
            used for the path.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:valid-tde-context
        """
        expr: XqyExpression = Cts.valid_tde_context(string=string, map=map)
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def value_co_occurrences(
        self,
        range_index_1: XqyExpression,
        range_index_2: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:value-co-occurrences`` via ``/v1/eval``.

        Lists pairs of value lexicon entries found together in one fragment.

        Parameters
        ----------
        range_index_1 : XqyExpression
            A reference to a range index.
        range_index_2 : XqyExpression
            A reference to a range index.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; co-occurrence:
            "ordered", "proximity=N"; fragment kinds: "any", "document", "properties",
            "locks"; frequency counting: "fragment-frequency", "item-frequency"; index
            selection: "timezone=TZ"; result size: "limit=N", "skip=N", "sample=N",
            "truncate=N"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent", "map". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts co-occurrences to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered, so a pair need
            only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:value-co-occurrences
        """
        expr: XqyExpression = Cts.value_co_occurrences(
            range_index_1=range_index_1,
            range_index_2=range_index_2,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def value_match(
        self,
        range_indexes: XqyExpression | list[XqyExpression] | None,
        pattern: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:value-match`` via ``/v1/eval``.

        Lists entries of the value lexicon that match a pattern.

        Parameters
        ----------
        range_indexes : XqyExpression | list[XqyExpression] | None
            A sequence of references to range indexes.
        pattern : str | int | float | bool | XqyExpression
            Pattern to match, of the same type as the lexicon; strings may use
            wildcards.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case and
            diacritic; result order: "ascending", "descending", "frequency-order",
            "item-order"; fragment kinds: "any", "document", "properties", "locks";
            frequency counting: "fragment-frequency", "item-frequency"; index selection:
            "timezone=TZ"; result size: "limit=N", "skip=N", "sample=N", "truncate=N";
            scoring: "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent", "map". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered, as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:value-match
        """
        expr: XqyExpression = Cts.value_match(
            range_indexes=range_indexes,
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def value_ranges(
        self,
        range_indexes: XqyExpression | list[XqyExpression] | None,
        *,
        bounds: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:value-ranges`` via ``/v1/eval``.

        Groups the entries of the value lexicon into buckets.

        Parameters
        ----------
        range_indexes : XqyExpression | list[XqyExpression] | None
            A sequence of references to range indexes.
        bounds : AtomicInput
            Bucket boundaries of the lexicon's type, strictly increasing (otherwise an
            error is raised).
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; bucket output:
            "empties"; result size: "limit=N", "skip=N", "sample=N", "truncate=N";
            fragment kinds: "any", "document", "properties", "locks"; frequency
            counting: "fragment-frequency", "item-frequency"; index selection:
            "timezone=TZ"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts the lexicon to fragments the query selects, and frequencies are
            counted over those fragments only. Selection is unfiltered, as in an
            unfiltered search, so a value need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:value-ranges
        """
        expr: XqyExpression = Cts.value_ranges(
            range_indexes=range_indexes,
            bounds=bounds,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def value_tuples(
        self,
        range_indexes: XqyExpression | list[XqyExpression] | None,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:value-tuples`` via ``/v1/eval``.

        Lists tuples of entries, one per lexicon, that occur together in one fragment.

        Parameters
        ----------
        range_indexes : XqyExpression | list[XqyExpression] | None
            A sequence of references to range indexes.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending", "frequency-order", "item-order"; co-occurrence:
            "ordered", "proximity=N"; fragment kinds: "any", "document", "properties",
            "locks"; frequency counting: "fragment-frequency", "item-frequency"; index
            selection: "timezone=TZ"; result size: "limit=N", "skip=N", "sample=N",
            "truncate=N"; scoring: "score-logtfidf", "score-logtf", "score-simple",
            "score-random", "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "eager", "lazy", "concurrent". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts tuples to fragments the query selects, and frequencies are counted
            over those fragments only. Selection is unfiltered, so a tuple need only
            occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:value-tuples
        """
        expr: XqyExpression = Cts.value_tuples(
            range_indexes=range_indexes,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def variance(
        self,
        range_index: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:variance`` via ``/v1/eval``.

        Computes the frequency-weighted sample variance of a value lexicon.

        Parameters
        ----------
        range_index : XqyExpression
            Reference to a numeric range index.
        options : StringInput
            Aggregate options, as for ``cts:aggregate``.
        query : str | XqyExpression | None
            Restricts the input values to fragments the query selects, as for
            ``cts:aggregate``.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks, as for ``cts:aggregate``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:variance
        """
        expr: XqyExpression = Cts.variance(
            range_index=range_index,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def variance_p(
        self,
        range_index: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:variance-p`` via ``/v1/eval``.

        Computes the frequency-weighted variance of the population of a value lexicon.

        Parameters
        ----------
        range_index : XqyExpression
            Reference to a numeric range index.
        options : StringInput
            Aggregate options, as for ``cts:aggregate``.
        query : str | XqyExpression | None
            Restricts the input values to fragments the query selects, as for
            ``cts:aggregate``.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks, as for ``cts:aggregate``.
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:variance-p
        """
        expr: XqyExpression = Cts.variance_p(
            range_index=range_index,
            options=options,
            query=query,
            forest_ids=forest_ids,
        )
        return await self._execute_native(
            expr,
            **_execution_options(self._namespaces, kwargs),
        )

    async def walk(
        self,
        node: XqyExpression,
        query: str | XqyExpression,
        expr: XqyExpression | list[XqyExpression] | None,
        **kwargs: Unpack[_NativeExecutionOptions],
    ) -> list:
        """Execute ``cts:walk`` via ``/v1/eval``.

        Visits each text match of a query in a node and evaluates an expression for it.

        Parameters
        ----------
        node : XqyExpression
            Document or element node to process (text nodes are not accepted).
        query : str | XqyExpression
            Query whose text matches are processed; a plain string acts as a word query.
        expr : XqyExpression | list[XqyExpression] | None
            Expression evaluated per text match; it can refer to the ``$cts:*`` match
            variables (text, node, queries, start, action).
        kwargs : dict
            Execution keywords: database, txid, output_type, timeout and namespaces.

        Returns
        -------
        list
            A list of native parsed results, including for a single result.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:walk
        """
        operation = Cts.walk(node=node, query=query, expr=expr)
        return await self._execute_native(
            operation,
            **_execution_options(self._namespaces, kwargs),
        )

    async def word_match(
        self,
        pattern: str | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:word-match`` via ``/v1/eval``.

        Returns words from the word lexicon that match the wildcard pattern.

        Parameters
        ----------
        pattern : str | XqyExpression
            A wildcard pattern to match.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case and
            diacritic; result order: "ascending", "descending"; fragment kinds: "any",
            "document", "properties", "locks"; index selection: "collation=URI"; result
            size: "limit=N", "skip=N", "sample=N", "truncate=N"; scoring:
            "score-logtfidf", "score-logtf", "score-simple", "score-random",
            "score-zero"; evaluation: "checked", "unchecked",
            "too-many-positions-error", "concurrent", "map". The native reference
            describes each option.
        query : str | XqyExpression | None
            Restricts words to fragments the query selects. Selection is unfiltered, so
            a word need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:word-match
        """
        expr: XqyExpression = Cts.word_match(
            pattern=pattern,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def words(
        self,
        *,
        start: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        pos: Position | PositionRange | None = None,
        **kwargs: Unpack[_ExecutionOptions],
    ) -> list[ValueHit]:
        """Execute ``cts:words`` via ``/v1/eval``.

        Returns words from the word lexicon.

        Parameters
        ----------
        start : str | XqyExpression | None
            First word to return; when absent from the lexicon, the result starts at the
            next word in lexicon order.
        options : StringInput
            Native option strings; none by default. Options by purpose - result order:
            "ascending", "descending"; fragment kinds: "any", "document", "properties",
            "locks"; index selection: "collation=URI"; result size: "limit=N", "skip=N",
            "sample=N", "truncate=N"; scoring: "score-logtfidf", "score-logtf",
            "score-simple", "score-random", "score-zero"; evaluation: "checked",
            "unchecked", "too-many-positions-error", "concurrent", "map". The native
            reference describes each option.
        query : str | XqyExpression | None
            Restricts words to fragments the query selects. Selection is unfiltered, so
            a word need only occur in a selected fragment.
        quality_weight : float | XqyExpression | None
            Multiplier applied to document quality in relevance scores; the server uses
            1.0 when omitted.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.
        pos : Position | PositionRange | None
            One-based position, or an inclusive two-item [start, end] range.
            Positions accept positive integers or fn.last().
        kwargs : dict
            Execution keywords: database, txid, timeout and namespaces.

        Returns
        -------
        list[ValueHit]
            A list of parsed values with frequencies; empty when no values match.

        Raises
        ------
        TypeError
            For unknown keywords or invalid argument types.
        ValueError
            For invalid arguments or malformed paired results.
        MarkLogicError
            For server failures, including unavailable indexes or functions.
        HTTPStatusError
            For HTTP failures without a recognized MarkLogic error.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:words
        """
        expr: XqyExpression = Cts.words(
            start=start,
            options=options,
            query=query,
            quality_weight=quality_weight,
            forest_ids=forest_ids,
        )
        expr = _ResultPairs(_positioned(expr, pos), ValueHit, options=options)
        return await self._execute(
            expr,
            ValueHit,
            **_execution_options(self._namespaces, kwargs),
        )

    async def _execute_native(
        self,
        expr: XqyExpression,
        *,
        namespaces: Mapping[str, str] | None = None,
        database: str | None = None,
        txid: str | None = None,
        output_type: type[str | bytes] | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> list:
        """Execute a native expression and retain its result sequence.

        Parameters
        ----------
        expr : XqyExpression
            CTS operation to execute without score/frequency pairing.
        namespaces : dict | None
            Namespace declarations for compilation.
        database : str | None
            Target content database.
        txid : str | None
            Existing transaction identifier.
        output_type : type | None
            Per-item str/bytes conversion, or None for parsed values.
        timeout : float | httpx.Timeout | None
            HTTP timeout override; UNSET inherits client configuration.

        Returns
        -------
        list
            One entry per response part; JSON arrays remain nested lists.

        Raises
        ------
        ValueError
            If output_type is not None, str or bytes.
        MarkLogicError
            If the server rejects the evaluation.
        HTTPStatusError
            If another HTTP failure occurs.
        """
        if output_type not in (None, str, bytes):
            message = "output_type must be None, str or bytes"
            raise ValueError(message)
        code, variables = expr.compile(namespaces=namespaces)
        response = await self._rest.eval.post(
            xquery=code,
            variables=variables,
            database=database,
            txid=txid,
            timeout=timeout,
        )
        MLResponseParser.raise_for_status(response)
        if not response.content:
            return []
        parts = MLResponseParser.parse_with_headers(response, output_type)
        if isinstance(parts, tuple):
            parts = [parts]
        return [content for _, content in parts]

    async def _execute(
        self,
        expr: XqyExpression,
        model: type[_HitT],
        *,
        namespaces: Mapping[str, str] | None = None,
        database: str | None = None,
        txid: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> list[_HitT]:
        """Await a service transport expression and decode paired results.

        Parameters
        ----------
        expr : XqyExpression
            Service expression producing payload/integer pairs.
        model : type[SearchHit] | type[ValueHit]
            SearchHit or ValueHit.
        namespaces : dict | None
            Effective namespace declarations for path validation and execution.
        database : str | None
            Target database.
        txid : str | None
            Existing transaction identifier.
        timeout : float | httpx.Timeout | None
            HTTP timeout override; UNSET inherits the client configuration.

        Returns
        -------
        list[SearchHit] | list[ValueHit]
            A list of result objects, including for a single result.

        Raises
        ------
        ValueError
            If the returned result pairs are malformed.
        MarkLogicError
            If MarkLogic rejects the evaluation.
        HTTPStatusError
            If another HTTP failure occurs.
        """
        code, variables = expr.compile(namespaces=namespaces)
        response = await self._rest.eval.post(
            xquery=code,
            variables=variables,
            database=database,
            txid=txid,
            timeout=timeout,
        )
        return _result_pairs(response, model)


def _check_lexicon_options(options: StringInput) -> bool:
    """Reject literal map output and report whether options require runtime checking.

    Parameters
    ----------
    options : StringInput
        Native lexicon options, possibly containing nested XQuery expressions.

    Returns
    -------
    bool
        Whether an expression can supply options unknown before execution.

    Raises
    ------
    ValueError
        If a literal map option requests results incompatible with ValueHit.
    """
    if isinstance(options, (list, tuple)):
        dynamic = [_check_lexicon_options(option) for option in options]
        return any(dynamic)
    if isinstance(options, str) and options == "map":
        message = "Map output is not a value sequence; use ml.eval.expression(cts...)"
        raise ValueError(message)
    return isinstance(options, XqyExpression)


class _ResultPairs(XqyExpression):
    """Pair each selected result with its native score or frequency."""

    def __init__(
        self,
        inner: XqyExpression,
        model: type,
        xpath: str | None = None,
        *,
        options: StringInput = None,
    ) -> None:
        """Retain the selected expression and validate its XPath and lexicon options.

        Parameters
        ----------
        inner : XqyExpression
            Native expression after positional selection.
        model : type
            SearchHit or ValueHit determines score versus frequency extraction.
        xpath : str | None
            Optional validated XPath applied to original search hits.
        options : StringInput
            Lexicon options; literal map output is rejected before compilation.

        Raises
        ------
        ValueError
            If XPath is blank or a literal map option is supplied.
        TypeError
            If XPath is not a string.
        """
        self.inner = inner
        self.measure = "score" if model is SearchHit else "frequency"
        self.path = None if xpath is None else xpath_expression(xpath)
        self.check_map = model is ValueHit and _check_lexicon_options(options)

    def render(self, ctx: XqyCompilationContext) -> str:
        """Render pairs with the measure captured before applying result XPath.

        Parameters
        ----------
        ctx : XqyCompilationContext
            Shared external bindings and extraction-path validation.

        Returns
        -------
        str
            One XQuery sequence containing a payload and integer per result.
        """
        source = f"for $res in {self.inner.render(ctx)}\n"
        pairs = f"let $measure := cts:{self.measure}($res)\n"
        if self.path is None:
            pairs += "return ($res, $measure)"
        else:
            pairs += (
                f"for $node in $res ! {self.path.render(ctx)}\nreturn ($node, $measure)"
            )
        if self.check_map:
            return (
                source + "return if ($res instance of map:map) then\n"
                '    fn:error(fn:QName("", "MLCLIENT-LEXICON-MAP"),\n'
                '        "Map output is not a value sequence; '
                'use ml.eval.expression(cts...)")\n'
                "else\n    " + pairs.replace("\n", "\n    ")
            )
        return source + pairs


def _result_pairs(
    response: httpx.Response,
    model: type[_HitT],
) -> list[_HitT]:
    """Parse payload/measure pairs into a list of result objects.

    Parameters
    ----------
    response : httpx.Response
        Eval response produced by the service's paired expression.
    model : type[SearchHit] | type[ValueHit]
        SearchHit or ValueHit to construct from each pair.

    Returns
    -------
    list[SearchHit] | list[ValueHit]
        One object per result; an empty sequence returns an empty list.

    Raises
    ------
    ValueError
        If a payload lacks a score/frequency partner or parsing fails.
    MarkLogicError
        If the response reports a recognized server failure.
    HTTPStatusError
        If the response reports another HTTP failure.
    """
    MLResponseParser.raise_for_status(response)
    if not response.content:
        return []
    parts = MLResponseParser.parse_with_headers(response)
    if isinstance(parts, tuple) or len(parts) % 2:
        message = "CTS response is missing a score/frequency partner"
        raise ValueError(message)
    results: list[SearchHit | ValueHit] = []
    for (headers, content), (_, measure) in zip(parts[::2], parts[1::2]):
        result: SearchHit | ValueHit
        if model is SearchHit:
            result = SearchHit(
                content,
                score=measure,
                source_uri=headers.get("X-URI"),
                source_path=headers.get("X-Path", "/"),
            )
        else:
            result = ValueHit(
                content,
                frequency=measure,
            )
        results.append(result)
    return cast("list[_HitT]", results)


def _positioned(
    expr: XqyExpression,
    pos: Position | PositionRange | None,
) -> XqyExpression:
    """Apply a server-side position or inclusive range."""
    return expr.pos(pos)


def _execution_options(
    default_namespaces: dict[str, str],
    options: _Options,
) -> _Options:
    """Merge per-call namespace overrides without changing service defaults.

    Parameters
    ----------
    default_namespaces : dict[str, str]
        Namespace declarations owned by the CTS service.
    options : _ExecutionOptions
        Per-call evaluator options, optionally including namespaces and, for
        native operations, output_type.

    Returns
    -------
    _ExecutionOptions
        Independent options with namespace overrides applied by prefix; every
        other option, output_type included, is kept.
    """
    return cast(
        "_Options",
        {
            **options,
            "namespaces": {
                **default_namespaces,
                **namespace_bindings(
                    cast("Mapping[str, str] | None", options.get("namespaces")),
                ),
            },
        },
    )
