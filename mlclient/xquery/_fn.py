"""Native fn: expression builders for XQuery composition.

Arguments are data or XqyExpression trees. None passes the empty sequence; omitted
optional arguments retain the native function's context-dependent defaults.
Functions unavailable in XQuery 1.0-ml are excluded.
"""

from __future__ import annotations

import datetime

from mlclient._options import UNSET, UnsetType
from mlclient.xquery.expressions import (
    AtomicInput,
    FunctionCall,
    NodeInput,
    StringInput,
    XqyExpression,
)


def _optional_call(name: str, *arguments: object) -> FunctionCall:
    """Trim omitted trailing arguments; preserve explicit empty sequences.

    Parameters
    ----------
    name : str
        Native function name.
    arguments : object
        Native positional arguments; UNSET marks an omitted optional slot.

    Returns
    -------
    FunctionCall
        Call with interior omissions represented by empty sequences.
    """
    end = len(arguments)
    while end and arguments[end - 1] is UNSET:
        end -= 1
    return FunctionCall(
        name,
        tuple(None if arg is UNSET else arg for arg in arguments[:end]),
    )


class Fn:
    """Pure fn: builders; native context and dialect requirements still apply."""

    @staticmethod
    def abs(arg: float | XqyExpression | None) -> FunctionCall:
        """Build a native XQuery expression.

        Returns the absolute value of $arg.

        Parameters
        ----------
        arg : float | XqyExpression | None
            A numeric value.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:abs``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:abs
        """
        return FunctionCall("fn:abs", (arg,))

    @staticmethod
    def adjust_date_time_to_timezone(
        arg: datetime.datetime | XqyExpression | None,
        *,
        timezone: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Move an xs:dateTime to another timezone, or strip its timezone.

        Parameters
        ----------
        arg : datetime.datetime | XqyExpression | None
            The dateTime to adjust to the new timezone.
        timezone : str | XqyExpression | None, default unset
            The new timezone for the dateTime.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:adjust-dateTime-to-timezone``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:adjust-dateTime-to-timezone
        """
        return _optional_call("fn:adjust-dateTime-to-timezone", arg, timezone)

    @staticmethod
    def adjust_date_to_timezone(
        arg: datetime.date | XqyExpression | None,
        *,
        timezone: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Move an xs:date to another timezone, or strip its timezone.

        Parameters
        ----------
        arg : datetime.date | XqyExpression | None
            The date to adjust to the new timezone.
        timezone : str | XqyExpression | None, default unset
            The new timezone for the date.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:adjust-date-to-timezone``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:adjust-date-to-timezone
        """
        return _optional_call("fn:adjust-date-to-timezone", arg, timezone)

    @staticmethod
    def adjust_time_to_timezone(
        arg: datetime.time | XqyExpression | None,
        *,
        timezone: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Move an xs:time to another timezone, or strip its timezone.

        Parameters
        ----------
        arg : datetime.time | XqyExpression | None
            The time to adjust to the new timezone.
        timezone : str | XqyExpression | None, default unset
            The new timezone for the date.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:adjust-time-to-timezone``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:adjust-time-to-timezone
        """
        return _optional_call("fn:adjust-time-to-timezone", arg, timezone)

    @staticmethod
    def analyze_string(
        in_: str | XqyExpression | None,
        regex: str | XqyExpression,
        *,
        flags: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Return an element that marks up which parts of the input match the regex and
        which do not.

        Parameters
        ----------
        in_ : str | XqyExpression | None
            The string to start with.
        regex : str | XqyExpression
            The regular expression pattern to match.
        flags : str | XqyExpression | None, default unset
            Regex flag letters: any of "s", "m", "i" and "x".
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:analyze-string``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:analyze-string
        """
        return _optional_call("fn:analyze-string", in_, regex, flags)

    @staticmethod
    def avg(
        arg: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Return the arithmetic mean of the input values.

        Parameters
        ----------
        arg : AtomicInput
            The sequence of values to average.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:avg``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:avg
        """
        return FunctionCall("fn:avg", (arg,))

    @staticmethod
    def base_uri(arg: NodeInput | UnsetType = UNSET) -> FunctionCall:
        """Build a native XQuery expression.

        Return the base URI of a node.

        Parameters
        ----------
        arg : NodeInput, default unset
            The node whose base-uri is to be returned.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:base-uri``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:base-uri
        """
        return _optional_call("fn:base-uri", arg)

    @staticmethod
    def boolean(
        arg: AtomicInput,
        *,
        collation: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Computes the effective boolean value of the sequence $arg.

        Parameters
        ----------
        arg : AtomicInput
            A sequence of items.
        collation : str | XqyExpression | None, default unset
            Collation URI for string comparison; the default collation applies when
            omitted.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:boolean``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:boolean
        """
        return _optional_call("fn:boolean", arg, collation)

    @staticmethod
    def ceiling(arg: float | XqyExpression | None) -> FunctionCall:
        """Build a native XQuery expression.

        Round a number up to the nearest whole value.

        Parameters
        ----------
        arg : float | XqyExpression | None
            A numeric value.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:ceiling``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:ceiling
        """
        return FunctionCall("fn:ceiling", (arg,))

    @staticmethod
    def codepoint_equal(
        comparand1: str | XqyExpression | None,
        comparand2: str | XqyExpression | None,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Test whether two strings are equal by Unicode code point.

        Parameters
        ----------
        comparand1 : str | XqyExpression | None
            A string to be compared.
        comparand2 : str | XqyExpression | None
            A string to be compared.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:codepoint-equal``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:codepoint-equal
        """
        return FunctionCall("fn:codepoint-equal", (comparand1, comparand2))

    @staticmethod
    def codepoints_to_string(
        arg: int | list[int] | XqyExpression | list[XqyExpression] | None,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Creates an xs:string from a sequence of Unicode code points.

        Parameters
        ----------
        arg : int | list[int] | XqyExpression | list[XqyExpression] | None
            A sequence of Unicode code points.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:codepoints-to-string``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:codepoints-to-string
        """
        return FunctionCall("fn:codepoints-to-string", (arg,))

    @staticmethod
    def collection(
        uri: StringInput | UnsetType = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Return the documents in one or more collections.

        Parameters
        ----------
        uri : StringInput, default unset
            Collection URI or URIs; documents from all of them are returned. Without it
            every document in the database is returned.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:collection``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:collection
        """
        return _optional_call("fn:collection", uri)

    @staticmethod
    def compare(
        comparand1: str | XqyExpression | None,
        comparand2: str | XqyExpression | None,
        *,
        collation: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Compare two strings under a collation, giving -1, 0 or 1.

        Parameters
        ----------
        comparand1 : str | XqyExpression | None
            A string to be compared.
        comparand2 : str | XqyExpression | None
            A string to be compared.
        collation : str | XqyExpression | None, default unset
            Collation URI for string comparison; the default collation applies when
            omitted.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:compare``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:compare
        """
        return _optional_call("fn:compare", comparand1, comparand2, collation)

    @staticmethod
    def concat(
        parameter1: str | int | float | bool | XqyExpression | None,
        *parameters: str | int | float | bool | XqyExpression,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Join the string values of the arguments into one string.

        Parameters
        ----------
        parameter1 : str | int | float | bool | XqyExpression | None
            A value.
        parameters : str | int | float | bool | XqyExpression
            A value.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:concat``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:concat
        """
        return FunctionCall("fn:concat", (parameter1, *parameters))

    @staticmethod
    def contains(
        parameter1: str | XqyExpression | None,
        parameter2: str | XqyExpression | None,
        *,
        collation: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Test whether the first string contains the second.

        Parameters
        ----------
        parameter1 : str | XqyExpression | None
            The string from which to test.
        parameter2 : str | XqyExpression | None
            The string to test for existence in the first parameter.
        collation : str | XqyExpression | None, default unset
            Collation URI for string comparison; the default collation applies when
            omitted.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:contains``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:contains
        """
        return _optional_call("fn:contains", parameter1, parameter2, collation)

    @staticmethod
    def count(
        sequence: AtomicInput,
        *,
        maximum: float | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Returns the number of items in the value of $arg.

        Parameters
        ----------
        sequence : AtomicInput
            The sequence of items to count.
        maximum : float | XqyExpression | None, default unset
            MarkLogic extension: an upper bound at which counting stops; that bound is
            then returned.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:count``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:count
        """
        return _optional_call("fn:count", sequence, maximum)

    @staticmethod
    def current_date() -> FunctionCall:
        """Build a native XQuery expression.

        Returns xs:date(fn:current-dateTime()).

        Returns
        -------
        FunctionCall
            Composable call to ``fn:current-date``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:current-date
        """
        return FunctionCall("fn:current-date")

    @staticmethod
    def current_date_time() -> FunctionCall:
        """Build a native XQuery expression.

        Returns the current dateTime value (with timezone) from the dynamic context.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:current-dateTime``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:current-dateTime
        """
        return FunctionCall("fn:current-dateTime")

    @staticmethod
    def current_time() -> FunctionCall:
        """Build a native XQuery expression.

        Returns xs:time(fn:current-dateTime()).

        Returns
        -------
        FunctionCall
            Composable call to ``fn:current-time``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:current-time
        """
        return FunctionCall("fn:current-time")

    @staticmethod
    def data(arg: AtomicInput) -> FunctionCall:
        """Build a native XQuery expression.

        Atomize a sequence, giving the typed values of its items.

        Parameters
        ----------
        arg : AtomicInput
            The items whose typed values are to be returned.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:data``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:data
        """
        return FunctionCall("fn:data", (arg,))

    @staticmethod
    def date_time(
        arg1: datetime.date | XqyExpression,
        arg2: datetime.time | XqyExpression,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Build an xs:dateTime from a date and a time.

        Parameters
        ----------
        arg1 : datetime.date | XqyExpression
            The date to be combined with the time argument.
        arg2 : datetime.time | XqyExpression
            The time to be combined with the date argument.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:dateTime``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:dateTime
        """
        return FunctionCall("fn:dateTime", (arg1, arg2))

    @staticmethod
    def day_from_date(arg: datetime.date | XqyExpression | None) -> FunctionCall:
        """Build a native XQuery expression.

        Return the day of the month (1-31) of a date.

        Parameters
        ----------
        arg : datetime.date | XqyExpression | None
            The date whose day component will be returned.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:day-from-date``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:day-from-date
        """
        return FunctionCall("fn:day-from-date", (arg,))

    @staticmethod
    def day_from_date_time(
        arg: datetime.datetime | XqyExpression | None,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Return the day of the month (1-31) of a dateTime.

        Parameters
        ----------
        arg : datetime.datetime | XqyExpression | None
            The dateTime whose day component will be returned.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:day-from-dateTime``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:day-from-dateTime
        """
        return FunctionCall("fn:day-from-dateTime", (arg,))

    @staticmethod
    def days_from_duration(arg: str | XqyExpression | None) -> FunctionCall:
        """Build a native XQuery expression.

        Return the days part of a duration.

        Parameters
        ----------
        arg : str | XqyExpression | None
            The duration whose day component will be returned.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:days-from-duration``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:days-from-duration
        """
        return FunctionCall("fn:days-from-duration", (arg,))

    @staticmethod
    def deep_equal(
        parameter1: AtomicInput,
        parameter2: AtomicInput,
        *,
        collation: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Test two sequences for deep equality.

        Parameters
        ----------
        parameter1 : AtomicInput
            First sequence of atomic values or nodes.
        parameter2 : AtomicInput
            Second sequence of atomic values or nodes.
        collation : str | XqyExpression | None, default unset
            Collation URI for string comparison; the default collation applies when
            omitted.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:deep-equal``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:deep-equal
        """
        return _optional_call("fn:deep-equal", parameter1, parameter2, collation)

    @staticmethod
    def default_collation() -> FunctionCall:
        """Build a native XQuery expression.

        Return the default collation URI of the static context.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:default-collation``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:default-collation
        """
        return FunctionCall("fn:default-collation")

    @staticmethod
    def distinct_values(
        arg: AtomicInput,
        *,
        collation: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Return the input values with duplicates removed.

        Parameters
        ----------
        arg : AtomicInput
            A sequence of items.
        collation : str | XqyExpression | None, default unset
            Collation URI for string comparison; the default collation applies when
            omitted.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:distinct-values``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:distinct-values
        """
        return _optional_call("fn:distinct-values", arg, collation)

    @staticmethod
    def doc(
        uri: StringInput | UnsetType = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Return the documents at one or more URIs.

        Parameters
        ----------
        uri : StringInput, default unset
            Document URI or URIs. Without it every document in the database is returned
            (not allowed in strict XQuery 1.0).
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:doc``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:doc
        """
        return _optional_call("fn:doc", uri)

    @staticmethod
    def doc_available(uri: str | XqyExpression | None) -> FunctionCall:
        """Build a native XQuery expression.

        Test whether fn:doc would return a document for the URI.

        Parameters
        ----------
        uri : str | XqyExpression | None
            The URI of the document to check.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:doc-available``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:doc-available
        """
        return FunctionCall("fn:doc-available", (uri,))

    @staticmethod
    def document(
        uris: XqyExpression | list[XqyExpression] | None,
        *,
        base_node: NodeInput | UnsetType = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Return the documents at one or more URIs, resolving relative ones.

        Parameters
        ----------
        uris : XqyExpression | list[XqyExpression] | None
            Document URIs to fetch; required. Relative URIs are resolved against the
            base node, and a single empty string selects the calling stylesheet (XSLT)
            or all documents (XQuery, not strict 1.0).
        base_node : NodeInput, default unset
            Node whose base URI resolves relative URIs; defaults to the node holding the
            call.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:document``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:document
        """
        return _optional_call("fn:document", uris, base_node)

    @staticmethod
    def document_uri(arg: NodeInput) -> FunctionCall:
        """Build a native XQuery expression.

        Return the document URI of a node.

        Parameters
        ----------
        arg : NodeInput
            The node whose document-uri is to be returned.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:document-uri``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:document-uri
        """
        return FunctionCall("fn:document-uri", (arg,))

    @staticmethod
    def element_available(element_name: str | XqyExpression) -> FunctionCall:
        """Build a native XQuery expression.

        Test whether a name denotes a supported XSLT instruction.

        Parameters
        ----------
        element_name : str | XqyExpression
            The name of the element to test.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:element-available``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:element-available
        """
        return FunctionCall("fn:element-available", (element_name,))

    @staticmethod
    def empty(sequence: AtomicInput) -> FunctionCall:
        """Build a native XQuery expression.

        Test whether a sequence has no items.

        Parameters
        ----------
        sequence : AtomicInput
            A sequence to test.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:empty``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:empty
        """
        return FunctionCall("fn:empty", (sequence,))

    @staticmethod
    def encode_for_uri(uri_part: str | XqyExpression) -> FunctionCall:
        """Build a native XQuery expression.

        Percent-encode a string for use as a URI path segment.

        Parameters
        ----------
        uri_part : str | XqyExpression
            A string representing an unescaped URI.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:encode-for-uri``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:encode-for-uri
        """
        return FunctionCall("fn:encode-for-uri", (uri_part,))

    @staticmethod
    def ends_with(
        parameter1: str | XqyExpression | None,
        parameter2: str | XqyExpression | None,
        *,
        collation: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Test whether the first string ends with the second.

        Parameters
        ----------
        parameter1 : str | XqyExpression | None
            The parameter from which to test.
        parameter2 : str | XqyExpression | None
            Suffix to look for.
        collation : str | XqyExpression | None, default unset
            Collation URI for string comparison; the default collation applies when
            omitted.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:ends-with``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:ends-with
        """
        return _optional_call("fn:ends-with", parameter1, parameter2, collation)

    @staticmethod
    def error(
        error: XqyExpression | UnsetType | None = UNSET,
        description: str | XqyExpression | UnsetType | None = UNSET,
        data: AtomicInput | UnsetType = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Raise an error (XQuery 1.0 and 1.0-ml signature).

        Parameters
        ----------
        error : XqyExpression | None, default unset
            Error code as an xs:QName; not part of the 0.9-ml signature.
            Omit to use the native default; None explicitly passes ().
        description : str | XqyExpression | None, default unset
            String description to be printed with the error.
            Omit to use the native default; None explicitly passes ().
        data : AtomicInput, default unset
            Parameters to the error message.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:error``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:error
        """
        return _optional_call("fn:error", error, description, data)

    @staticmethod
    def escape_html_uri(uri_part: str | XqyExpression) -> FunctionCall:
        """Build a native XQuery expression.

        %-escapes everything except printable ASCII characters.

        Parameters
        ----------
        uri_part : str | XqyExpression
            A string representing an unescaped URI.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:escape-html-uri``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:escape-html-uri
        """
        return FunctionCall("fn:escape-html-uri", (uri_part,))

    @staticmethod
    def escape_uri(
        uri_part: str | XqyExpression,
        escape_reserved: bool | XqyExpression,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Escape a URI using the legacy May 2003 function. Prefer fn:encode-for-uri,
        fn:iri-to-uri, or fn:escape-html-uri for new expressions. Although the native
        reference describes this as 0.9-ml-only, it also executes in 1.0-ml on
        MarkLogic 10.0-11 and 12.1.0.

        Parameters
        ----------
        uri_part : str | XqyExpression
            A string representing an unescaped URI.
        escape_reserved : bool | XqyExpression
            True escapes reserved characters as well; false leaves them as they are.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:escape-uri``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:escape-uri
        """
        return FunctionCall("fn:escape-uri", (uri_part, escape_reserved))

    @staticmethod
    def exactly_one(arg: AtomicInput) -> FunctionCall:
        """Build a native XQuery expression.

        Returns $arg if it contains exactly one item.

        Parameters
        ----------
        arg : AtomicInput
            The sequence of items.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:exactly-one``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:exactly-one
        """
        return FunctionCall("fn:exactly-one", (arg,))

    @staticmethod
    def exists(sequence: AtomicInput) -> FunctionCall:
        """Build a native XQuery expression.

        Test whether a sequence has at least one item.

        Parameters
        ----------
        sequence : AtomicInput
            A sequence to test.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:exists``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:exists
        """
        return FunctionCall("fn:exists", (sequence,))

    @staticmethod
    def false() -> FunctionCall:
        """Build a native XQuery expression.

        Returns the xs:boolean value false.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:false``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:false
        """
        return FunctionCall("fn:false")

    @staticmethod
    def filter(
        function: XqyExpression,
        seq: AtomicInput,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Keep the items of a sequence for which the predicate function is true.

        Parameters
        ----------
        function : XqyExpression
            The function value.
        seq : AtomicInput
            The function value.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:filter``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:filter
        """
        return FunctionCall("fn:filter", (function, seq))

    @staticmethod
    def floor(arg: float | XqyExpression | None) -> FunctionCall:
        """Build a native XQuery expression.

        Round a number down to the nearest whole value.

        Parameters
        ----------
        arg : float | XqyExpression | None
            A numeric value.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:floor``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:floor
        """
        return FunctionCall("fn:floor", (arg,))

    @staticmethod
    def fold_left(
        function: XqyExpression | list[XqyExpression] | None,
        zero: AtomicInput,
        seq: AtomicInput,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Reduce a sequence from the left with an accumulator function.

        Parameters
        ----------
        function : XqyExpression | list[XqyExpression] | None
            The fold function value.
        zero : AtomicInput
            The zero argument.
        seq : AtomicInput
            The sequence to fold

        Returns
        -------
        FunctionCall
            Composable call to ``fn:fold-left``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:fold-left
        """
        return FunctionCall("fn:fold-left", (function, zero, seq))

    @staticmethod
    def fold_right(
        function: XqyExpression | list[XqyExpression] | None,
        zero: AtomicInput,
        seq: AtomicInput,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Reduce a sequence from the right with an accumulator function.

        Parameters
        ----------
        function : XqyExpression | list[XqyExpression] | None
            The fold function value.
        zero : AtomicInput
            The zero argument.
        seq : AtomicInput
            The sequence to fold

        Returns
        -------
        FunctionCall
            Composable call to ``fn:fold-right``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:fold-right
        """
        return FunctionCall("fn:fold-right", (function, zero, seq))

    @staticmethod
    def format_date(
        value: datetime.date | XqyExpression,
        picture: str | XqyExpression,
        *,
        language: str | XqyExpression | UnsetType | None = UNSET,
        calendar: str | XqyExpression | UnsetType | None = UNSET,
        country: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Returns a formatted date value based on the picture argument.

        Parameters
        ----------
        value : datetime.date | XqyExpression
            The given date $value that needs to be formatted.
        picture : str | XqyExpression
            Picture string; its markers select which components appear and how they are
            formatted (XSLT 2.0 date picture syntax).
        language : str | XqyExpression | None, default unset
            The desired language for string representation of the date $value .
            Omit to use the native default; None explicitly passes ().
        calendar : str | XqyExpression | None, default unset
            The only calendar supported at this point is "Gregorian" or "AD".
            Omit to use the native default; None explicitly passes ().
        country : str | XqyExpression | None, default unset
            Country code that selects country-specific conventions in the output.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:format-date``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:format-date
        """
        return _optional_call(
            "fn:format-date",
            value,
            picture,
            language,
            calendar,
            country,
        )

    @staticmethod
    def format_date_time(
        value: datetime.datetime | XqyExpression,
        picture: str | XqyExpression,
        *,
        language: str | XqyExpression | UnsetType | None = UNSET,
        calendar: str | XqyExpression | UnsetType | None = UNSET,
        country: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Returns a formatted dateTime value based on the picture argument.

        Parameters
        ----------
        value : datetime.datetime | XqyExpression
            The given dateTime $value that needs to be formatted.
        picture : str | XqyExpression
            Picture string; its markers select which components appear and how they are
            formatted (XSLT 2.0 date picture syntax).
        language : str | XqyExpression | None, default unset
            The desired language for string representation of the dateTime $value .
            Omit to use the native default; None explicitly passes ().
        calendar : str | XqyExpression | None, default unset
            The only calendar supported at this point is "Gregorian" or "AD".
            Omit to use the native default; None explicitly passes ().
        country : str | XqyExpression | None, default unset
            Country code that selects country-specific conventions in the output.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:format-dateTime``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:format-dateTime
        """
        return _optional_call(
            "fn:format-dateTime",
            value,
            picture,
            language,
            calendar,
            country,
        )

    @staticmethod
    def format_number(
        value: float | XqyExpression,
        picture: str | XqyExpression,
        *,
        decimal_format_name: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Format a number according to a picture string.

        Parameters
        ----------
        value : float | XqyExpression
            The given numeric $value that needs to be formatted.
        picture : str | XqyExpression
            Picture string with digit, separator, percent and similar markers (XSLT 2.0
            format-number syntax).
        decimal_format_name : str | XqyExpression | None, default unset
            Name of an xsl:decimal-format declaration that defines the marker
            characters.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:format-number``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:format-number
        """
        return _optional_call("fn:format-number", value, picture, decimal_format_name)

    @staticmethod
    def format_time(
        value: datetime.time | XqyExpression,
        picture: str | XqyExpression,
        *,
        language: str | XqyExpression | UnsetType | None = UNSET,
        calendar: str | XqyExpression | UnsetType | None = UNSET,
        country: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Returns a formatted time value based on the picture argument.

        Parameters
        ----------
        value : datetime.time | XqyExpression
            The given time $value that needs to be formatted.
        picture : str | XqyExpression
            Picture string; its markers select which components appear and how they are
            formatted (XSLT 2.0 date picture syntax).
        language : str | XqyExpression | None, default unset
            The desired language for string representation of the time $value .
            Omit to use the native default; None explicitly passes ().
        calendar : str | XqyExpression | None, default unset
            The only calendar supported at this point is "Gregorian" or "AD".
            Omit to use the native default; None explicitly passes ().
        country : str | XqyExpression | None, default unset
            Country code that selects country-specific conventions in the output.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:format-time``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:format-time
        """
        return _optional_call(
            "fn:format-time",
            value,
            picture,
            language,
            calendar,
            country,
        )

    @staticmethod
    def function_arity(function: XqyExpression) -> FunctionCall:
        """Build a native XQuery expression.

        Return how many arguments a function item takes.

        Parameters
        ----------
        function : XqyExpression
            The function value.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:function-arity``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:function-arity
        """
        return FunctionCall("fn:function-arity", (function,))

    @staticmethod
    def function_available(
        function_name: str | XqyExpression,
        *,
        arity: int | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Test whether a function with the given name, and optionally arity, is available.

        Parameters
        ----------
        function_name : str | XqyExpression
            Lexical QName of the function; an unprefixed name is in the standard
            function namespace.
        arity : int | XqyExpression | None, default unset
            Required number of arguments; any arity matches when omitted.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:function-available``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:function-available
        """
        return _optional_call("fn:function-available", function_name, arity)

    @staticmethod
    def function_lookup(
        name: XqyExpression,
        arity: int | XqyExpression,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Look up a function by name and arity; empty if there is none.

        Parameters
        ----------
        name : XqyExpression
            The QName of the function.
        arity : int | XqyExpression
            The number of arguments the function takes.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:function-lookup``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:function-lookup
        """
        return FunctionCall("fn:function-lookup", (name, arity))

    @staticmethod
    def function_name(function: XqyExpression) -> FunctionCall:
        """Build a native XQuery expression.

        Return the QName of a function item.

        Parameters
        ----------
        function : XqyExpression
            The function value.
            ---

        Returns
        -------
        FunctionCall
            Composable call to ``fn:function-name``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:function-name
        """
        return FunctionCall("fn:function-name", (function,))

    @staticmethod
    def generate_id(node: NodeInput | UnsetType = UNSET) -> FunctionCall:
        """Build a native XQuery expression.

        Returns a string that uniquely identifies a given node.

        Parameters
        ----------
        node : NodeInput, default unset
            The node whose ID will be generated.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:generate-id``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:generate-id
        """
        return _optional_call("fn:generate-id", node)

    @staticmethod
    def head(seq: AtomicInput) -> FunctionCall:
        """Build a native XQuery expression.

        Returns the first item in a sequence.

        Parameters
        ----------
        seq : AtomicInput
            A sequence of items.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:head``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:head
        """
        return FunctionCall("fn:head", (seq,))

    @staticmethod
    def hours_from_date_time(
        arg: datetime.datetime | XqyExpression | None,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Return the hour (0-23) of a dateTime.

        Parameters
        ----------
        arg : datetime.datetime | XqyExpression | None
            The dateTime whose hours component will be returned.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:hours-from-dateTime``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:hours-from-dateTime
        """
        return FunctionCall("fn:hours-from-dateTime", (arg,))

    @staticmethod
    def hours_from_duration(arg: str | XqyExpression | None) -> FunctionCall:
        """Build a native XQuery expression.

        Return the hours part of a duration.

        Parameters
        ----------
        arg : str | XqyExpression | None
            The duration whose hour component will be returned.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:hours-from-duration``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:hours-from-duration
        """
        return FunctionCall("fn:hours-from-duration", (arg,))

    @staticmethod
    def hours_from_time(arg: datetime.time | XqyExpression | None) -> FunctionCall:
        """Build a native XQuery expression.

        Return the hour (0-23) of a time.

        Parameters
        ----------
        arg : datetime.time | XqyExpression | None
            The time whose hours component will be returned.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:hours-from-time``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:hours-from-time
        """
        return FunctionCall("fn:hours-from-time", (arg,))

    @staticmethod
    def id(
        arg: StringInput,
        *,
        node: NodeInput | UnsetType = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Return the elements whose ID matches any of the given IDREF values.

        Parameters
        ----------
        arg : StringInput
            The IDs of the elements to return.
        node : NodeInput, default unset
            The target node.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:id``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:id
        """
        return _optional_call("fn:id", arg, node)

    @staticmethod
    def idref(
        arg: StringInput,
        *,
        node: NodeInput | UnsetType = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Return the elements and attributes whose IDREF matches any of the given IDs.

        Parameters
        ----------
        arg : StringInput
            The IDREFs of the elements and attributes to return.
        node : NodeInput, default unset
            The target node.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:idref``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:idref
        """
        return _optional_call("fn:idref", arg, node)

    @staticmethod
    def implicit_timezone() -> FunctionCall:
        """Build a native XQuery expression.

        Return the implicit timezone of the dynamic context.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:implicit-timezone``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:implicit-timezone
        """
        return FunctionCall("fn:implicit-timezone")

    @staticmethod
    def in_scope_prefixes(element: NodeInput) -> FunctionCall:
        """Build a native XQuery expression.

        Returns the prefixes of the in-scope namespaces for $element.

        Parameters
        ----------
        element : NodeInput
            The element whose in-scope prefixes will be returned.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:in-scope-prefixes``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:in-scope-prefixes
        """
        return FunctionCall("fn:in-scope-prefixes", (element,))

    @staticmethod
    def index_of(
        seq_param: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None,
        srch_param: str | int | float | bool | XqyExpression,
        *,
        collation_literal: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Return the 1-based positions of a value in a sequence.

        Parameters
        ----------
        seq_param : AtomicInput
            A sequence of values.
        srch_param : str | int | float | bool | XqyExpression
            A value to find on the list.
        collation_literal : str | XqyExpression | None, default unset
            A collation identifier.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:index-of``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:index-of
        """
        return _optional_call("fn:index-of", seq_param, srch_param, collation_literal)

    @staticmethod
    def insert_before(
        target: AtomicInput,
        position: int | XqyExpression,
        inserts: AtomicInput,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Return a copy of a sequence with items inserted at a position.

        Parameters
        ----------
        target : AtomicInput
            Original sequence.
        position : int | XqyExpression
            1-based insertion position.
        inserts : AtomicInput
            The items to insert into the target sequence.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:insert-before``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:insert-before
        """
        return FunctionCall("fn:insert-before", (target, position, inserts))

    @staticmethod
    def iri_to_uri(uri_part: str | XqyExpression) -> FunctionCall:
        """Build a native XQuery expression.

        Idempotent function that escapes non-URI characters.

        Parameters
        ----------
        uri_part : str | XqyExpression
            A string representing an unescaped URI.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:iri-to-uri``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:iri-to-uri
        """
        return FunctionCall("fn:iri-to-uri", (uri_part,))

    @staticmethod
    def key(
        key_name: str | XqyExpression,
        key_value: str | XqyExpression,
        *,
        top: NodeInput | UnsetType = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Return the nodes indexed by an XSLT key for the given value.

        Parameters
        ----------
        key_name : str | XqyExpression
            The name of the key.
        key_value : str | XqyExpression
            The value of the key.
        top : NodeInput, default unset
            The subtree to limit the results to.
            ---
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:key``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:key
        """
        return _optional_call("fn:key", key_name, key_value, top)

    @staticmethod
    def lang(
        testlang: str | XqyExpression | None,
        *,
        node: NodeInput | UnsetType = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Test whether a node's xml:lang language matches, or is a sublanguage of, the
        given language.

        Parameters
        ----------
        testlang : str | XqyExpression | None
            The language against which to test the node.
        node : NodeInput, default unset
            The node to test.
            ---
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:lang``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:lang
        """
        return _optional_call("fn:lang", testlang, node)

    @staticmethod
    def last() -> FunctionCall:
        """Build a native XQuery expression.

        Returns the context size from the dynamic context.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:last``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:last
        """
        return FunctionCall("fn:last")

    @staticmethod
    def local_name(arg: NodeInput | UnsetType = UNSET) -> FunctionCall:
        """Build a native XQuery expression.

        Return the local name of a node, or an empty string.

        Parameters
        ----------
        arg : NodeInput, default unset
            The node whose local name is to be returned.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:local-name``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:local-name
        """
        return _optional_call("fn:local-name", arg)

    @staticmethod
    def local_name_from_qname(arg: XqyExpression | None) -> FunctionCall:
        """Build a native XQuery expression.

        Returns an xs:NCName representing the local part of $arg.

        Parameters
        ----------
        arg : XqyExpression | None
            A qualified name.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:local-name-from-QName``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:local-name-from-QName
        """
        return FunctionCall("fn:local-name-from-QName", (arg,))

    @staticmethod
    def lower_case(string: str | XqyExpression | None) -> FunctionCall:
        """Build a native XQuery expression.

        Convert a string to lower case.

        Parameters
        ----------
        string : str | XqyExpression | None
            The string to convert.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:lower-case``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:lower-case
        """
        return FunctionCall("fn:lower-case", (string,))

    @staticmethod
    def map(
        function: XqyExpression | list[XqyExpression] | None,
        seq: AtomicInput,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Apply a function to each item and concatenate the results.

        Parameters
        ----------
        function : XqyExpression | list[XqyExpression] | None
            The function value.
        seq : AtomicInput
            The function value.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:map``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:map
        """
        return FunctionCall("fn:map", (function, seq))

    @staticmethod
    def map_pairs(
        function: XqyExpression | list[XqyExpression] | None,
        seq1: AtomicInput,
        seq2: AtomicInput,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Apply a function to items paired by position from two sequences and concatenate
        the results.

        Parameters
        ----------
        function : XqyExpression | list[XqyExpression] | None
            The map function value.
        seq1 : AtomicInput
            The first sequence argument.
        seq2 : AtomicInput
            The second sequence argument.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:map-pairs``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:map-pairs
        """
        return FunctionCall("fn:map-pairs", (function, seq1, seq2))

    @staticmethod
    def matches(
        input: str | XqyExpression | None,
        pattern: str | XqyExpression,
        *,
        flags: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Test whether a string matches a regular expression.

        Parameters
        ----------
        input : str | XqyExpression | None
            The input from which to match.
        pattern : str | XqyExpression
            The regular expression to match.
        flags : str | XqyExpression | None, default unset
            Regex flag letters: any of "s", "m", "i" and "x".
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:matches``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:matches
        """
        return _optional_call("fn:matches", input, pattern, flags)

    @staticmethod
    def max(
        arg: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None,
        *,
        collation: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Return the largest value in a sequence.

        Parameters
        ----------
        arg : AtomicInput
            The sequence of values whose maximum will be returned.
        collation : str | XqyExpression | None, default unset
            Collation URI for string comparison; the default collation applies when
            omitted.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:max``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:max
        """
        return _optional_call("fn:max", arg, collation)

    @staticmethod
    def min(
        arg: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None,
        *,
        collation: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Return the smallest value in a sequence.

        Parameters
        ----------
        arg : AtomicInput
            The sequence of values whose minimum will be returned.
        collation : str | XqyExpression | None, default unset
            Collation URI for string comparison; the default collation applies when
            omitted.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:min``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:min
        """
        return _optional_call("fn:min", arg, collation)

    @staticmethod
    def minutes_from_date_time(
        arg: datetime.datetime | XqyExpression | None,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Return the minute (0-59) of a dateTime.

        Parameters
        ----------
        arg : datetime.datetime | XqyExpression | None
            The dateTime whose minutes component will be returned.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:minutes-from-dateTime``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:minutes-from-dateTime
        """
        return FunctionCall("fn:minutes-from-dateTime", (arg,))

    @staticmethod
    def minutes_from_duration(arg: str | XqyExpression | None) -> FunctionCall:
        """Build a native XQuery expression.

        Return the minutes part of a duration.

        Parameters
        ----------
        arg : str | XqyExpression | None
            The duration whose minute component will be returned.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:minutes-from-duration``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:minutes-from-duration
        """
        return FunctionCall("fn:minutes-from-duration", (arg,))

    @staticmethod
    def minutes_from_time(arg: datetime.time | XqyExpression | None) -> FunctionCall:
        """Build a native XQuery expression.

        Return the minute (0-59) of a time.

        Parameters
        ----------
        arg : datetime.time | XqyExpression | None
            The time whose minutes component will be returned.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:minutes-from-time``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:minutes-from-time
        """
        return FunctionCall("fn:minutes-from-time", (arg,))

    @staticmethod
    def month_from_date(arg: datetime.date | XqyExpression | None) -> FunctionCall:
        """Build a native XQuery expression.

        Return the month (1-12) of a date.

        Parameters
        ----------
        arg : datetime.date | XqyExpression | None
            The date whose month component will be returned.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:month-from-date``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:month-from-date
        """
        return FunctionCall("fn:month-from-date", (arg,))

    @staticmethod
    def month_from_date_time(
        arg: datetime.datetime | XqyExpression | None,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Return the month (1-12) of a dateTime.

        Parameters
        ----------
        arg : datetime.datetime | XqyExpression | None
            The dateTime whose month component will be returned.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:month-from-dateTime``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:month-from-dateTime
        """
        return FunctionCall("fn:month-from-dateTime", (arg,))

    @staticmethod
    def months_from_duration(arg: str | XqyExpression | None) -> FunctionCall:
        """Build a native XQuery expression.

        Return the months part of a duration.

        Parameters
        ----------
        arg : str | XqyExpression | None
            The duration whose month component will be returned.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:months-from-duration``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:months-from-duration
        """
        return FunctionCall("fn:months-from-duration", (arg,))

    @staticmethod
    def name(arg: NodeInput | UnsetType = UNSET) -> FunctionCall:
        """Build a native XQuery expression.

        Return the name of a node as a lexical QName, or an empty string.

        Parameters
        ----------
        arg : NodeInput, default unset
            The node whose name is to be returned.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:name``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:name
        """
        return _optional_call("fn:name", arg)

    @staticmethod
    def namespace_uri(arg: NodeInput | UnsetType = UNSET) -> FunctionCall:
        """Build a native XQuery expression.

        Return the namespace URI of a node's name.

        Parameters
        ----------
        arg : NodeInput, default unset
            The node whose namespace URI is to be returned.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:namespace-uri``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:namespace-uri
        """
        return _optional_call("fn:namespace-uri", arg)

    @staticmethod
    def namespace_uri_for_prefix(
        prefix: str | XqyExpression | None,
        element: NodeInput,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Resolve a prefix to a namespace URI using an element's in-scope namespaces.

        Parameters
        ----------
        prefix : str | XqyExpression | None
            A namespace prefix to look up.
        element : NodeInput
            An element node providing namespace context.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:namespace-uri-for-prefix``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:namespace-uri-for-prefix
        """
        return FunctionCall("fn:namespace-uri-for-prefix", (prefix, element))

    @staticmethod
    def namespace_uri_from_qname(arg: XqyExpression | None) -> FunctionCall:
        """Build a native XQuery expression.

        Returns the namespace URI for $arg as an xs:string.

        Parameters
        ----------
        arg : XqyExpression | None
            A qualified name.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:namespace-uri-from-QName``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:namespace-uri-from-QName
        """
        return FunctionCall("fn:namespace-uri-from-QName", (arg,))

    @staticmethod
    def nilled(arg: NodeInput) -> FunctionCall:
        """Build a native XQuery expression.

        Test whether a node is nilled (xsi:nil).

        Parameters
        ----------
        arg : NodeInput
            The node to test for nilled status.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:nilled``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:nilled
        """
        return FunctionCall("fn:nilled", (arg,))

    @staticmethod
    def node_name(arg: NodeInput) -> FunctionCall:
        """Build a native XQuery expression.

        Returns an expanded-QName for node kinds that can have names.

        Parameters
        ----------
        arg : NodeInput
            The node whose name is to be returned.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:node-name``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:node-name
        """
        return FunctionCall("fn:node-name", (arg,))

    @staticmethod
    def normalize_space(
        input: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Trim a string and collapse internal whitespace runs to single spaces.

        Parameters
        ----------
        input : str | XqyExpression | None, default unset
            The string from which to normalize whitespace.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:normalize-space``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:normalize-space
        """
        return _optional_call("fn:normalize-space", input)

    @staticmethod
    def normalize_unicode(
        arg: str | XqyExpression | None,
        *,
        normalization_form: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Apply Unicode normalization to a string.

        Parameters
        ----------
        arg : str | XqyExpression | None
            The string to normalize.
        normalization_form : str | XqyExpression | None, default unset
            Normalization form: "NFC", "NFD", "NFKC" or "NFKD".
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:normalize-unicode``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:normalize-unicode
        """
        return _optional_call("fn:normalize-unicode", arg, normalization_form)

    @staticmethod
    def not_(arg: AtomicInput) -> FunctionCall:
        """Build a native XQuery expression.

        Negate the effective boolean value of the argument.

        Parameters
        ----------
        arg : AtomicInput
            The expression to negate.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:not``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:not
        """
        return FunctionCall("fn:not", (arg,))

    @staticmethod
    def number(
        arg: str | int | float | bool | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Convert a value, or the context item, to xs:double.

        Parameters
        ----------
        arg : str | int | float | bool | XqyExpression | None, default unset
            The value to be returned as an xs:double value.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:number``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:number
        """
        return _optional_call("fn:number", arg)

    @staticmethod
    def one_or_more(arg: AtomicInput) -> FunctionCall:
        """Build a native XQuery expression.

        Returns $arg if it contains one or more items.

        Parameters
        ----------
        arg : AtomicInput
            The sequence of items.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:one-or-more``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:one-or-more
        """
        return FunctionCall("fn:one-or-more", (arg,))

    @staticmethod
    def position() -> FunctionCall:
        """Build a native XQuery expression.

        Returns the context position from the dynamic context.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:position``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:position
        """
        return FunctionCall("fn:position")

    @staticmethod
    def prefix_from_qname(arg: XqyExpression | None) -> FunctionCall:
        """Build a native XQuery expression.

        Returns an xs:NCName representing the prefix of $arg.

        Parameters
        ----------
        arg : XqyExpression | None
            A qualified name.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:prefix-from-QName``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:prefix-from-QName
        """
        return FunctionCall("fn:prefix-from-QName", (arg,))

    @staticmethod
    def qname(
        uri: str | XqyExpression | None,
        lexical: str | XqyExpression,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Returns an xs:QName with the namespace URI given in $paramURI.

        Parameters
        ----------
        uri : str | XqyExpression | None
            A namespace URI, as a string.
        lexical : str | XqyExpression
            Name as "prefix:local" or "local".

        Returns
        -------
        FunctionCall
            Composable call to ``fn:QName``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:QName
        """
        return FunctionCall("fn:QName", (uri, lexical))

    @staticmethod
    def remove(
        target: AtomicInput,
        position: int | XqyExpression,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Return a copy of a sequence without the item at a position.

        Parameters
        ----------
        target : AtomicInput
            The sequence of items from which items will be removed.
        position : int | XqyExpression
            1-based position of the item to drop.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:remove``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:remove
        """
        return FunctionCall("fn:remove", (target, position))

    @staticmethod
    def replace(
        input: str | XqyExpression | None,
        pattern: str | XqyExpression,
        replacement: str | XqyExpression,
        *,
        flags: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Replace regex matches in a string.

        Parameters
        ----------
        input : str | XqyExpression | None
            The string to start with.
        pattern : str | XqyExpression
            Regular expression; the input is returned unchanged when nothing matches.
        replacement : str | XqyExpression
            Replacement text, which may reference captured groups as $1, $2 and so on.
        flags : str | XqyExpression | None, default unset
            Regex flag letters: any of "s", "m", "i" and "x".
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:replace``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:replace
        """
        return _optional_call("fn:replace", input, pattern, replacement, flags)

    @staticmethod
    def resolve_qname(
        qname: str | XqyExpression | None,
        element: NodeInput,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Expand a lexical QName using an element's in-scope namespaces.

        Parameters
        ----------
        qname : str | XqyExpression | None
            A string of the form "prefix:local-name".
        element : NodeInput
            Element whose namespaces resolve the prefix.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:resolve-QName``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:resolve-QName
        """
        return FunctionCall("fn:resolve-QName", (qname, element))

    @staticmethod
    def resolve_uri(
        relative: str | XqyExpression | None,
        *,
        base: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Resolves a relative URI against an absolute URI.

        Parameters
        ----------
        relative : str | XqyExpression | None
            A URI reference to resolve against the base.
        base : str | XqyExpression | None, default unset
            An absolute URI to use as the base of the resolution.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:resolve-uri``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:resolve-uri
        """
        return _optional_call("fn:resolve-uri", relative, base)

    @staticmethod
    def reverse(target: AtomicInput) -> FunctionCall:
        """Build a native XQuery expression.

        Reverses the order of items in a sequence.

        Parameters
        ----------
        target : AtomicInput
            The sequence of items to be reversed.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:reverse``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:reverse
        """
        return FunctionCall("fn:reverse", (target,))

    @staticmethod
    def root(arg: NodeInput | UnsetType = UNSET) -> FunctionCall:
        """Build a native XQuery expression.

        Returns the root of the tree to which $arg belongs.

        Parameters
        ----------
        arg : NodeInput, default unset
            The node whose root node will be returned.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:root``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:root
        """
        return _optional_call("fn:root", arg)

    @staticmethod
    def round(arg: float | XqyExpression | None) -> FunctionCall:
        """Build a native XQuery expression.

        Round a number to the nearest whole value.

        Parameters
        ----------
        arg : float | XqyExpression | None
            A numeric value to round.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:round``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:round
        """
        return FunctionCall("fn:round", (arg,))

    @staticmethod
    def round_half_to_even(
        arg: float | XqyExpression | None,
        *,
        precision: int | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Round a number using banker's rounding at the given precision.

        Parameters
        ----------
        arg : float | XqyExpression | None
            A numeric value to round.
        precision : int | XqyExpression | None, default unset
            Number of decimal places to keep; 0 (whole numbers) when omitted.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:round-half-to-even``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:round-half-to-even
        """
        return _optional_call("fn:round-half-to-even", arg, precision)

    @staticmethod
    def seconds_from_date_time(
        arg: datetime.datetime | XqyExpression | None,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Return the seconds, with fraction, of a dateTime.

        Parameters
        ----------
        arg : datetime.datetime | XqyExpression | None
            The dateTime whose seconds component will be returned.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:seconds-from-dateTime``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:seconds-from-dateTime
        """
        return FunctionCall("fn:seconds-from-dateTime", (arg,))

    @staticmethod
    def seconds_from_duration(arg: str | XqyExpression | None) -> FunctionCall:
        """Build a native XQuery expression.

        Return the seconds part of a duration.

        Parameters
        ----------
        arg : str | XqyExpression | None
            The duration whose minute component will be returned.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:seconds-from-duration``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:seconds-from-duration
        """
        return FunctionCall("fn:seconds-from-duration", (arg,))

    @staticmethod
    def seconds_from_time(arg: datetime.time | XqyExpression | None) -> FunctionCall:
        """Build a native XQuery expression.

        Return the seconds, with fraction, of a time.

        Parameters
        ----------
        arg : datetime.time | XqyExpression | None
            The time whose seconds component will be returned.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:seconds-from-time``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:seconds-from-time
        """
        return FunctionCall("fn:seconds-from-time", (arg,))

    @staticmethod
    def starts_with(
        parameter1: str | XqyExpression | None,
        parameter2: str | XqyExpression | None,
        *,
        collation: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Test whether the first string starts with the second.

        Parameters
        ----------
        parameter1 : str | XqyExpression | None
            The string from which to test.
        parameter2 : str | XqyExpression | None
            Prefix to look for.
        collation : str | XqyExpression | None, default unset
            Collation URI for string comparison; the default collation applies when
            omitted.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:starts-with``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:starts-with
        """
        return _optional_call("fn:starts-with", parameter1, parameter2, collation)

    @staticmethod
    def static_base_uri() -> FunctionCall:
        """Build a native XQuery expression.

        Return the static base URI.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:static-base-uri``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:static-base-uri
        """
        return FunctionCall("fn:static-base-uri")

    @staticmethod
    def string(arg: AtomicInput | UnsetType = UNSET) -> FunctionCall:
        """Build a native XQuery expression.

        Returns the value of $arg represented as an xs:string.

        Parameters
        ----------
        arg : AtomicInput, default unset
            The item to be rendered as a string.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:string``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:string
        """
        return _optional_call("fn:string", arg)

    @staticmethod
    def string_join(
        parameter1: StringInput,
        parameter2: str | XqyExpression,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Join strings with a separator.

        Parameters
        ----------
        parameter1 : StringInput
            A sequence of strings.
        parameter2 : str | XqyExpression
            A separator string to concatenate between the items in $parameter1.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:string-join``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:string-join
        """
        return FunctionCall("fn:string-join", (parameter1, parameter2))

    @staticmethod
    def string_length(
        source_string: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Returns an integer representing the length of the specified string.

        Parameters
        ----------
        source_string : str | XqyExpression | None, default unset
            The string to calculate the length.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:string-length``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:string-length
        """
        return _optional_call("fn:string-length", source_string)

    @staticmethod
    def string_to_codepoints(arg: str | XqyExpression) -> FunctionCall:
        """Build a native XQuery expression.

        Return the code points of a string as integers.

        Parameters
        ----------
        arg : str | XqyExpression
            A string.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:string-to-codepoints``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:string-to-codepoints
        """
        return FunctionCall("fn:string-to-codepoints", (arg,))

    @staticmethod
    def subsequence(
        source_seq: AtomicInput,
        starting_loc: float | XqyExpression,
        *,
        length: float | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Return a slice of a sequence by start position and optional length.

        Parameters
        ----------
        source_seq : AtomicInput
            The sequence of items from which a subsequence will be selected.
        starting_loc : float | XqyExpression
            The starting position of the start of the subsequence.
        length : float | XqyExpression | None, default unset
            The length of the subsequence.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:subsequence``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:subsequence
        """
        return _optional_call("fn:subsequence", source_seq, starting_loc, length)

    @staticmethod
    def substring(
        source_string: str | XqyExpression | None,
        starting_loc: float | XqyExpression,
        *,
        length: float | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Return part of a string by start position and optional length.

        Parameters
        ----------
        source_string : str | XqyExpression | None
            The string from which to create a substring.
        starting_loc : float | XqyExpression
            The number of characters from the start of the $sourceString.
        length : float | XqyExpression | None, default unset
            The number of characters beyond the $startingLoc.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:substring``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:substring
        """
        return _optional_call("fn:substring", source_string, starting_loc, length)

    @staticmethod
    def substring_after(
        input: str | XqyExpression | None,
        after: str | XqyExpression | None,
        *,
        collation: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Return the part of a string after the first occurrence of another string.

        Parameters
        ----------
        input : str | XqyExpression | None
            The string from which to create the substring.
        after : str | XqyExpression | None
            The string after which the substring is created.
        collation : str | XqyExpression | None, default unset
            Collation URI for string comparison; the default collation applies when
            omitted.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:substring-after``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:substring-after
        """
        return _optional_call("fn:substring-after", input, after, collation)

    @staticmethod
    def substring_before(
        input: str | XqyExpression | None,
        before: str | XqyExpression | None,
        *,
        collation: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Return the part of a string before the first occurrence of another string.

        Parameters
        ----------
        input : str | XqyExpression | None
            The string from which to create the substring.
        before : str | XqyExpression | None
            The string before which the substring is created.
        collation : str | XqyExpression | None, default unset
            Collation URI for string comparison; the default collation applies when
            omitted.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:substring-before``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:substring-before
        """
        return _optional_call("fn:substring-before", input, before, collation)

    @staticmethod
    def sum(
        arg: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None,
        *,
        zero: str | int | float | bool | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Returns a value obtained by adding together the values in $arg.

        Parameters
        ----------
        arg : AtomicInput
            The sequence of values to be summed.
        zero : str | int | float | bool | XqyExpression | None, default unset
            Result for an empty input, 0 when omitted; unavailable in the 0.9-ml
            dialect.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:sum``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:sum
        """
        return _optional_call("fn:sum", arg, zero)

    @staticmethod
    def system_property(property_name: str | XqyExpression) -> FunctionCall:
        """Build a native XQuery expression.

        Return the value of an XSLT system property.

        Parameters
        ----------
        property_name : str | XqyExpression
            Property QName such as "xsl:version", "xsl:vendor" or "xsl:product-name".

        Returns
        -------
        FunctionCall
            Composable call to ``fn:system-property``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:system-property
        """
        return FunctionCall("fn:system-property", (property_name,))

    @staticmethod
    def tail(seq: AtomicInput) -> FunctionCall:
        """Build a native XQuery expression.

        Returns all but the first item in a sequence.

        Parameters
        ----------
        seq : AtomicInput
            The function value.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:tail``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:tail
        """
        return FunctionCall("fn:tail", (seq,))

    @staticmethod
    def timezone_from_date(arg: datetime.date | XqyExpression | None) -> FunctionCall:
        """Build a native XQuery expression.

        Returns the timezone component of $arg if any.

        Parameters
        ----------
        arg : datetime.date | XqyExpression | None
            The date whose timezone component will be returned.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:timezone-from-date``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:timezone-from-date
        """
        return FunctionCall("fn:timezone-from-date", (arg,))

    @staticmethod
    def timezone_from_date_time(
        arg: datetime.datetime | XqyExpression | None,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Returns the timezone component of $arg if any.

        Parameters
        ----------
        arg : datetime.datetime | XqyExpression | None
            The dateTime whose timezone component will be returned.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:timezone-from-dateTime``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:timezone-from-dateTime
        """
        return FunctionCall("fn:timezone-from-dateTime", (arg,))

    @staticmethod
    def timezone_from_time(arg: datetime.time | XqyExpression | None) -> FunctionCall:
        """Build a native XQuery expression.

        Returns the timezone component of $arg if any.

        Parameters
        ----------
        arg : datetime.time | XqyExpression | None
            The time whose timezone component will be returned.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:timezone-from-time``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:timezone-from-time
        """
        return FunctionCall("fn:timezone-from-time", (arg,))

    @staticmethod
    def tokenize(
        input: str | XqyExpression | None,
        pattern: str | XqyExpression,
        *,
        flags: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Split a string at regex matches.

        Parameters
        ----------
        input : str | XqyExpression | None
            The string to tokenize.
        pattern : str | XqyExpression
            The regular expression pattern from which to separate the tokens.
        flags : str | XqyExpression | None, default unset
            Regex flag letters: any of "s", "m", "i" and "x".
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:tokenize``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:tokenize
        """
        return _optional_call("fn:tokenize", input, pattern, flags)

    @staticmethod
    def trace(
        value: AtomicInput,
        label: str | XqyExpression,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Return the value unchanged, logging it to the App Server error log when the
        label is an enabled trace event.

        Parameters
        ----------
        value : AtomicInput
            The values to trace.
        label : str | XqyExpression
            A string label for the trace output.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:trace``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:trace
        """
        return FunctionCall("fn:trace", (value, label))

    @staticmethod
    def translate(
        src: str | XqyExpression | None,
        map_string: str | XqyExpression | None,
        trans_string: str | XqyExpression | None,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Replace characters of a string one by one using a character map.

        Parameters
        ----------
        src : str | XqyExpression | None
            The string to translate characters.
        map_string : str | XqyExpression | None
            The string representing characters to be translated.
        trans_string : str | XqyExpression | None
            Replacement characters, matched by position to map_string.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:translate``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:translate
        """
        return FunctionCall("fn:translate", (src, map_string, trans_string))

    @staticmethod
    def true() -> FunctionCall:
        """Build a native XQuery expression.

        Returns the xs:boolean value true.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:true``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:true
        """
        return FunctionCall("fn:true")

    @staticmethod
    def type_available(type_name: str | XqyExpression) -> FunctionCall:
        """Build a native XQuery expression.

        Test whether a type with the given name is in the static context.

        Parameters
        ----------
        type_name : str | XqyExpression
            Lexical QName of the type; an unprefixed name uses the default namespace.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:type-available``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:type-available
        """
        return FunctionCall("fn:type-available", (type_name,))

    @staticmethod
    def unordered(
        source_seq: AtomicInput,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Returns the items of $sourceSeq in an implementation dependent order.

        Parameters
        ----------
        source_seq : AtomicInput
            The sequence of items.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:unordered``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:unordered
        """
        return FunctionCall("fn:unordered", (source_seq,))

    @staticmethod
    def unparsed_text(
        href: str | XqyExpression,
        *,
        encoding: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Read a text or binary database document as a string.

        Parameters
        ----------
        href : str | XqyExpression
            URI of the database document to read; a relative URI is resolved against the
            static base URI.
        encoding : str | XqyExpression | None, default unset
            Encoding used to decode a binary document, or "auto" to detect it; required
            for binary documents and ignored for text documents, which are stored as
            UTF-8. UTF-8 is assumed when omitted; a failed conversion raises an error.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:unparsed-text``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:unparsed-text
        """
        return _optional_call("fn:unparsed-text", href, encoding)

    @staticmethod
    def unparsed_text_available(
        href: str | XqyExpression,
        *,
        encoding: str | XqyExpression | UnsetType | None = UNSET,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Test whether unparsed-text would succeed for the same arguments.

        Parameters
        ----------
        href : str | XqyExpression
            URI of the database document to read; a relative URI is resolved against the
            static base URI.
        encoding : str | XqyExpression | None, default unset
            Encoding used to decode a binary document; required for binary documents and
            ignored for text documents.
            Omit to use the native default; None explicitly passes ().

        Returns
        -------
        FunctionCall
            Composable call to ``fn:unparsed-text-available``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:unparsed-text-available
        """
        return _optional_call("fn:unparsed-text-available", href, encoding)

    @staticmethod
    def upper_case(string: str | XqyExpression | None) -> FunctionCall:
        """Build a native XQuery expression.

        Convert a string to upper case.

        Parameters
        ----------
        string : str | XqyExpression | None
            The string to upper-case.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:upper-case``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:upper-case
        """
        return FunctionCall("fn:upper-case", (string,))

    @staticmethod
    def year_from_date(arg: datetime.date | XqyExpression | None) -> FunctionCall:
        """Build a native XQuery expression.

        Return the year of a date.

        Parameters
        ----------
        arg : datetime.date | XqyExpression | None
            The date whose year component will be returned.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:year-from-date``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:year-from-date
        """
        return FunctionCall("fn:year-from-date", (arg,))

    @staticmethod
    def year_from_date_time(
        arg: datetime.datetime | XqyExpression | None,
    ) -> FunctionCall:
        """Build a native XQuery expression.

        Return the year of a dateTime.

        Parameters
        ----------
        arg : datetime.datetime | XqyExpression | None
            The dateTime whose year component will be returned.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:year-from-dateTime``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:year-from-dateTime
        """
        return FunctionCall("fn:year-from-dateTime", (arg,))

    @staticmethod
    def years_from_duration(arg: str | XqyExpression | None) -> FunctionCall:
        """Build a native XQuery expression.

        Return the years part of a duration.

        Parameters
        ----------
        arg : str | XqyExpression | None
            The duration whose year component will be returned.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:years-from-duration``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:years-from-duration
        """
        return FunctionCall("fn:years-from-duration", (arg,))

    @staticmethod
    def zero_or_one(arg: AtomicInput) -> FunctionCall:
        """Build a native XQuery expression.

        Returns $arg if it contains zero or one items.

        Parameters
        ----------
        arg : AtomicInput
            The sequence of items.

        Returns
        -------
        FunctionCall
            Composable call to ``fn:zero-or-one``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/fn:zero-or-one
        """
        return FunctionCall("fn:zero-or-one", (arg,))
