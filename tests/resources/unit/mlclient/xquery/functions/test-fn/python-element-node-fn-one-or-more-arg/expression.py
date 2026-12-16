from lxml.etree import fromstring

from mlclient.xquery import fn


def run():
    element = fromstring('<report xmlns="https://example.com/reports">blue</report>')
    node = element
    expression = fn.one_or_more(node)
    return expression.compile()
