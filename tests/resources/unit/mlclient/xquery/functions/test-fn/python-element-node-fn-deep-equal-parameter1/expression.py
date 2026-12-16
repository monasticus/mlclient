from lxml.etree import fromstring

from mlclient.xquery import fn


def run():
    element = fromstring('<report xmlns="https://example.com/reports">blue</report>')
    node = element
    expression = fn.deep_equal(node, fn.string("auxiliary"))
    return expression.compile()
