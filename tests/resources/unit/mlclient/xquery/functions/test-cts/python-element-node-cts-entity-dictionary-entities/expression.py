from lxml.etree import fromstring

from mlclient.xquery import cts


def run():
    element = fromstring('<report xmlns="https://example.com/reports">blue</report>')
    node = element
    expression = cts.entity_dictionary(node)
    return expression.compile()
