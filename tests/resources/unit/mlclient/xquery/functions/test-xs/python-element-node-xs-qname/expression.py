from lxml.etree import fromstring

from mlclient.xquery import xs


def run():
    element = fromstring('<report xmlns="https://example.com/reports">blue</report>')
    node = element
    expression = xs.qname(node)
    return expression.compile()
