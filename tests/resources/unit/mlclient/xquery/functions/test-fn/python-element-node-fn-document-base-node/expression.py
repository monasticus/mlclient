from lxml.etree import fromstring

from mlclient.xquery import fn


def run():
    element = fromstring('<report xmlns="https://example.com/reports">blue</report>')
    node = element
    expression = fn.document(fn.string("auxiliary"), base_node=node)
    return expression.compile()
