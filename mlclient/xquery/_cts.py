# Native signatures retain their parameter names and argument counts.
"""Builders for supported MarkLogic ``cts:`` functions.

The namespace mirrors query constructors, supporting value constructors and
operations that execute searches, lexicon lookups, analytics or text processing.
Accessors that decompose opaque CTS values and deprecated functions are omitted.
Every method returns an :class:`XqyExpression` for later composition or evaluation.
"""

from __future__ import annotations

import datetime

from mlclient.xquery._cts_query import (
    AfterQuery,
    AndNotQuery,
    AndQuery,
    BeforeQuery,
    BoostQuery,
    Box,
    Circle,
    CollectionQuery,
    ColumnRangeQuery,
    DirectoryQuery,
    DocumentFormatQuery,
    DocumentFragmentQuery,
    DocumentPermissionQuery,
    DocumentQuery,
    DocumentRootQuery,
    ElementAttributePairGeospatialQuery,
    ElementAttributeRangeQuery,
    ElementAttributeValueQuery,
    ElementAttributeWordQuery,
    ElementChildGeospatialQuery,
    ElementGeospatialQuery,
    ElementPairGeospatialQuery,
    ElementQuery,
    ElementRangeQuery,
    ElementValueQuery,
    ElementWordQuery,
    FalseQuery,
    FieldRangeQuery,
    FieldValueQuery,
    FieldWordQuery,
    GeospatialRegionQuery,
    JsonPropertyChildGeospatialQuery,
    JsonPropertyGeospatialQuery,
    JsonPropertyPairGeospatialQuery,
    JsonPropertyRangeQuery,
    JsonPropertyScopeQuery,
    JsonPropertyValueQuery,
    JsonPropertyWordQuery,
    LocksFragmentQuery,
    LsqtQuery,
    NearQuery,
    NotInQuery,
    NotQuery,
    OrQuery,
    PathGeospatialQuery,
    PathRangeQuery,
    Period,
    PeriodCompareQuery,
    PeriodRangeQuery,
    Point,
    Polygon,
    PropertiesFragmentQuery,
    RangeQuery,
    RegisteredQuery,
    ReverseQuery,
    RuntimeQuery,
    SimilarQuery,
    TripleRangeQuery,
    TrueQuery,
    WordQuery,
)
from mlclient.xquery._xs import Xs
from mlclient.xquery.expressions import (
    AtomicInput,
    DatabaseRoot,
    FloatInput,
    FunctionCall,
    NodeInput,
    StringInput,
    XqyExpression,
    as_qname,
    as_searchable_expression,
    namespace_map,
)

xs = Xs()


def _double(value: AtomicInput) -> XqyExpression | None:
    """Cast an optional numeric value to the native double type."""
    return xs.double(value) if value is not None else None


class Cts:
    """Pure builders for supported non-deprecated ``cts:`` functions."""

    @staticmethod
    def after_query(timestamp: int | XqyExpression) -> AfterQuery:
        """Build a composable ``cts:after-query`` call.

        Returns a query matching fragments committed after a specified
        timestamp.

        Parameters
        ----------
        timestamp : int | XqyExpression
            A commit timestamp. Database fragments committed after this timestamp are
            matched.

        Returns
        -------
        AfterQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:after-query
        """
        return AfterQuery(
            timestamp,
        )

    @staticmethod
    def aggregate(
        native_plugin: str | XqyExpression,
        aggregate_name: str | XqyExpression,
        range_indexes: XqyExpression | list[XqyExpression] | None,
        *,
        argument: XqyExpression | list[XqyExpression] | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:aggregate`` call.

        Runs a custom aggregate from a native plugin over one value lexicon or a
        co-occurrence of several.

        Parameters
        ----------
        native_plugin : str | XqyExpression
            Location of the native plugin library that implements the aggregate.
        aggregate_name : str | XqyExpression
            Name of the aggregate function inside the plugin.
        range_indexes : XqyExpression | list[XqyExpression] | None
            Range index references to aggregate over; the first one may not be
            nullable.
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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:aggregate``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:aggregate
        """
        return FunctionCall(
            "cts:aggregate",
            (native_plugin, aggregate_name, range_indexes),
            (argument, options, query, forest_ids),
        )

    @staticmethod
    def and_not_query(
        positive_query: str | XqyExpression,
        negative_query: str | XqyExpression,
    ) -> AndNotQuery:
        """Build a composable ``cts:and-not-query`` call.

        Matches what the positive query matches, minus what the negative query
        matches.

        Parameters
        ----------
        positive_query : str | XqyExpression
            A positive query, specifying the search results filtered in.
        negative_query : str | XqyExpression
            A negative query, specifying the search results to filter out.

        Returns
        -------
        AndNotQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:and-not-query
        """
        return AndNotQuery(positive_query, negative_query)

    @staticmethod
    def and_query(
        queries: StringInput,
        *,
        options: StringInput = None,
    ) -> AndQuery:
        """Build a composable ``cts:and-query`` call.

        Matches only what every sub-query matches.

        Parameters
        ----------
        queries : StringInput
            A sequence of sub-queries.
        options : StringInput
            Native option strings; none by default. Recognized options: "ordered",
            "unordered". The native reference describes each option.

        Returns
        -------
        AndQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:and-query
        """
        return AndQuery(queries, options=options)

    @staticmethod
    def avg_aggregate(
        range_index: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:avg-aggregate`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:avg-aggregate``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:avg-aggregate
        """
        return FunctionCall(
            "cts:avg-aggregate",
            (range_index,),
            (options, query, forest_ids),
        )

    @staticmethod
    def before_query(timestamp: int | XqyExpression) -> BeforeQuery:
        """Build a composable ``cts:before-query`` call.

        Matches fragments whose commit timestamp is at or below the given one.

        Parameters
        ----------
        timestamp : int | XqyExpression
            A commit timestamp. Database fragments committed before this timestamp are
            matched.

        Returns
        -------
        BeforeQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:before-query
        """
        return BeforeQuery(
            timestamp,
        )

    @staticmethod
    def boost_query(
        matching_query: str | XqyExpression,
        boosting_query: str | XqyExpression,
    ) -> BoostQuery:
        """Build a composable ``cts:boost-query`` call.

        Scores matches of the matching query higher when they also match the
        boosting query.

        Parameters
        ----------
        matching_query : str | XqyExpression
            Query that decides which results match and contributes to their score.
        boosting_query : str | XqyExpression
            A sub-query that is used only for boosting score.

        Returns
        -------
        BoostQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:boost-query
        """
        return BoostQuery(matching_query, boosting_query)

    @staticmethod
    def box(
        south: float | XqyExpression,
        west: float | XqyExpression,
        north: float | XqyExpression,
        east: float | XqyExpression,
    ) -> Box:
        """Build a composable ``cts:box`` call.

        Returns a geospatial box value.

        Parameters
        ----------
        south : float | XqyExpression
            The southern boundary of the box.
        west : float | XqyExpression
            The western boundary of the box.
        north : float | XqyExpression
            The northern boundary of the box.
        east : float | XqyExpression
            The eastern boundary of the box.

        Returns
        -------
        Box
            Native box that compiles and serializes locally.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:box
        """
        return Box(south, west, north, east)

    @staticmethod
    def circle(radius: float | XqyExpression, center: XqyExpression) -> Circle:
        """Build a composable ``cts:circle`` call.

        Returns a geospatial circle value.

        Parameters
        ----------
        radius : float | XqyExpression
            Circle radius; its unit comes from the query options at runtime (only
            miles is supported).
        center : XqyExpression
            A point representing the center of the circle.

        Returns
        -------
        Circle
            Native circle that compiles and serializes locally.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:circle
        """
        return Circle(radius, center)

    @staticmethod
    def classify(
        data_nodes: NodeInput,
        classifier: NodeInput,
        *,
        options: NodeInput = None,
        training_nodes: NodeInput = None,
    ) -> FunctionCall:
        """Build a composable ``cts:classify`` call.

        Classifies a sequence of nodes based on training data.

        Parameters
        ----------
        data_nodes : NodeInput
            The sequence of nodes to be classified.
        classifier : NodeInput
            Classifier element, usually produced by ``cts:train`` and possibly stored
            in the database.
        options : NodeInput
            Element in the ``cts:classify`` namespace overriding the options embedded
            in the classifier. Its ``thresholds`` child sets a global threshold and/or
            per-class thresholds (for example from ``cts:thresholds``).
        training_nodes : NodeInput
            Nodes the classifier was trained on; needed for a supports-form classifier,
            ignored for a weights-form one.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:classify``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:classify
        """
        return FunctionCall(
            "cts:classify",
            (data_nodes, classifier),
            (options, training_nodes),
        )

    @staticmethod
    def cluster(
        nodes: NodeInput,
        *,
        options: NodeInput = None,
    ) -> FunctionCall:
        """Build a composable ``cts:cluster`` call.

        Produces a set of clusters from a sequence of nodes.

        Parameters
        ----------
        nodes : NodeInput
            The sequence of nodes to cluster.
        options : NodeInput
            Element in the ``cts:cluster`` namespace tuning clustering. Settings cover
            hierarchy depth, label size and excluded label words, minimum and maximum
            cluster counts, overlap, term limit, algorithm (``k-means`` or ``lsi``),
            number of runs and whether to use the database index configuration.
            Indexing options from the ``http://marklogic.com/xdmp/database`` namespace
            choose the terms, as for ``cts:distinctive-terms``. Omitted settings use
            server defaults.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:cluster``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:cluster
        """
        return FunctionCall(
            "cts:cluster",
            (nodes,),
            (options,),
        )

    @staticmethod
    def collection_match(
        pattern: str | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:collection-match`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:collection-match``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:collection-match
        """
        return FunctionCall(
            "cts:collection-match",
            (pattern,),
            (options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def collection_query(
        uris: StringInput,
    ) -> CollectionQuery:
        """Build a composable ``cts:collection-query`` call.

        Matches documents belonging to any of the given collections.

        Parameters
        ----------
        uris : StringInput
            Collection URIs; membership in any one of them is enough to match.

        Returns
        -------
        CollectionQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:collection-query
        """
        return CollectionQuery(uris)

    @staticmethod
    def collection_reference(
        *,
        options: StringInput = None,
    ) -> FunctionCall:
        """Build a composable ``cts:collection-reference`` call.

        References the collection lexicon, e.g. as an input to
        ``cts:value-tuples``.

        Parameters
        ----------
        options : StringInput
            Native option strings; none by default. Recognized options: "nullable",
            "unchecked". The native reference describes each option.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:collection-reference``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:collection-reference
        """
        return FunctionCall(
            "cts:collection-reference",
            (),
            (options,),
        )

    @staticmethod
    def collections(
        *,
        start: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:collections`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:collections``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:collections
        """
        return FunctionCall(
            "cts:collections",
            (),
            (start, options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def column_range_query(
        schema: str | XqyExpression,
        view: str | XqyExpression,
        column: str | XqyExpression,
        value: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None,
        *,
        operator: str | XqyExpression | None = None,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> ColumnRangeQuery:
        """Build a composable ``cts:column-range-query`` call.

        Matches documents whose TDE view column compares to the given value(s).

        Parameters
        ----------
        schema : str | XqyExpression
            The TDE schema name.
        view : str | XqyExpression
            The TDE view name.
        column : str | XqyExpression
            The TDE column name.
        value : AtomicInput
            One or more values used for querying.
        operator : str | XqyExpression | None
            Comparison operator; the server uses "=" when omitted. Accepted operators:
            "<", "<=", ">", ">=", "=", "!=". The native reference defines each
            comparison.
        options : StringInput
            Native option strings; none by default. Options by purpose - evaluation:
            "cached", "uncached"; scoring: "score-function=function",
            "slope-factor=number". The native reference describes each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted.

        Returns
        -------
        ColumnRangeQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:column-range-query
        """
        return ColumnRangeQuery(
            schema,
            view,
            column,
            value,
            operator=operator,
            options=options,
            weight=weight,
        )

    @staticmethod
    def complex_polygon(
        outer: XqyExpression,
        inner: XqyExpression | list[XqyExpression] | None,
    ) -> FunctionCall:
        """Build a composable ``cts:complex-polygon`` call.

        Returns a geospatial complex polygon value.

        Parameters
        ----------
        outer : XqyExpression
            The outer polygon.
        inner : XqyExpression | list[XqyExpression] | None
            The inner (hole) polygons.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:complex-polygon``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:complex-polygon
        """
        return FunctionCall(
            "cts:complex-polygon",
            (outer, inner),
        )

    @staticmethod
    def confidence(*, node: NodeInput = None) -> FunctionCall:
        """Build a composable ``cts:confidence`` call.

        Gives the confidence of the given node, defaulting to the context node.

        Parameters
        ----------
        node : NodeInput
            Node to evaluate, usually a ``cts:search`` result item.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:confidence``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:confidence
        """
        return FunctionCall(
            "cts:confidence",
            (),
            (node,),
        )

    @staticmethod
    def confidence_order(
        *,
        options: StringInput = None,
    ) -> FunctionCall:
        """Build a composable ``cts:confidence-order`` call.

        Builds an ordering clause that sorts ``cts:search`` results by
        confidence.

        Parameters
        ----------
        options : StringInput
            Native option strings. Recognized options: "descending", "ascending". The
            native reference describes each option.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:confidence-order``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:confidence-order
        """
        return FunctionCall(
            "cts:confidence-order",
            (),
            (options,),
        )

    @staticmethod
    def contains(
        nodes: NodeInput,
        query: str | XqyExpression,
    ) -> FunctionCall:
        """Build a composable ``cts:contains`` call.

        Tests whether at least one of the given values matches the query.

        Parameters
        ----------
        nodes : NodeInput
            Nodes or atomic values to test; atomic values are turned into text nodes
            first, which raises an error when that conversion fails.
        query : str | XqyExpression
            The query to match.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:contains``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:contains
        """
        return FunctionCall(
            "cts:contains",
            (nodes, query),
        )

    @staticmethod
    def correlation(
        value1: XqyExpression,
        value2: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:correlation`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:correlation``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:correlation
        """
        return FunctionCall(
            "cts:correlation",
            (value1, value2),
            (options, query, forest_ids),
        )

    @staticmethod
    def count_aggregate(
        range_index: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:count-aggregate`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:count-aggregate``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:count-aggregate
        """
        return FunctionCall(
            "cts:count-aggregate",
            (range_index,),
            (options, query, forest_ids),
        )

    @staticmethod
    def covariance(
        value1: XqyExpression,
        value2: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:covariance`` call.

        Computes the frequency-weighted sample covariance of two co-occurring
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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:covariance``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:covariance
        """
        return FunctionCall(
            "cts:covariance",
            (value1, value2),
            (options, query, forest_ids),
        )

    @staticmethod
    def covariance_p(
        value1: XqyExpression,
        value2: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:covariance-p`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:covariance-p``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:covariance-p
        """
        return FunctionCall(
            "cts:covariance-p",
            (value1, value2),
            (options, query, forest_ids),
        )

    @staticmethod
    def deregister(id: int | XqyExpression) -> FunctionCall:
        """Build a composable ``cts:deregister`` call.

        Deregister a registered query, explicitly releasing the associated
        resources.

        Parameters
        ----------
        id : int | XqyExpression
            A registered query identifier.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:deregister``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:deregister
        """
        return FunctionCall(
            "cts:deregister",
            (id,),
        )

    @staticmethod
    def directory_query(
        uris: StringInput,
        depth: str | XqyExpression = "1",
    ) -> DirectoryQuery:
        """Build a composable ``cts:directory-query`` call.

        Matches documents located in any of the given directories.

        Parameters
        ----------
        uris : StringInput
            One or more directory URIs.
        depth : str | XqyExpression
            ``"1"`` (default) matches only direct children; ``"infinity"`` matches the
            whole subtree.

        Returns
        -------
        DirectoryQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:directory-query
        """
        return DirectoryQuery(uris, depth)

    @staticmethod
    def distinctive_terms(
        nodes: NodeInput,
        *,
        options: NodeInput = None,
    ) -> FunctionCall:
        """Build a composable ``cts:distinctive-terms`` call.

        Lists the highest-scoring terms found in the given model nodes.

        Parameters
        ----------
        nodes : NodeInput
            Model nodes to extract terms from.
        options : NodeInput
            Element in the ``cts:distinctive-terms`` namespace (also accepted by
            ``cts:similar-query``, ``cts:train`` and ``cts:cluster``). Settings limit
            the number of terms, set minimum term value and weight, pick the scoring
            method (``logtfidf``, ``logtf`` or ``simple``), include terms without a
            query, and choose whether the database index configuration supplies the
            defaults. Indexing options in the ``http://marklogic.com/xdmp/database``
            namespace (word, stem, phrase, element, wildcard, character, range and
            field settings) decide which kinds of terms are produced.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:distinctive-terms``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:distinctive-terms
        """
        return FunctionCall(
            "cts:distinctive-terms",
            (nodes,),
            (options,),
        )

    @staticmethod
    def document_format_query(format: str | XqyExpression) -> DocumentFormatQuery:
        """Build a composable ``cts:document-format-query`` call.

        Returns a query matching documents of a given format.

        Parameters
        ----------
        format : str | XqyExpression
            Format name, case-insensitive: ``"json"``, ``"xml"``, ``"text"`` or
            ``"binary"``; anything else raises XDMP-ARG.

        Returns
        -------
        DocumentFormatQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:document-format-query
        """
        return DocumentFormatQuery(
            format,
        )

    @staticmethod
    def document_fragment_query(query: str | XqyExpression) -> DocumentFragmentQuery:
        """Build a composable ``cts:document-fragment-query`` call.

        Matches whole documents in which any fragment matches the given query.

        Parameters
        ----------
        query : str | XqyExpression
            A query to be matched against any document fragment.

        Returns
        -------
        DocumentFragmentQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:document-fragment-query
        """
        return DocumentFragmentQuery(query)

    @staticmethod
    def document_order(
        *,
        options: StringInput = None,
    ) -> FunctionCall:
        """Build a composable ``cts:document-order`` call.

        Builds an ordering clause that sorts ``cts:search`` results in document
        order.

        Parameters
        ----------
        options : StringInput
            Native option strings. Recognized options: "descending", "ascending". The
            native reference describes each option.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:document-order``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:document-order
        """
        return FunctionCall(
            "cts:document-order",
            (),
            (options,),
        )

    @staticmethod
    def document_permission_query(
        role: str | XqyExpression,
        capability: str | XqyExpression,
    ) -> DocumentPermissionQuery:
        """Build a composable ``cts:document-permission-query`` call.

        Returns a query matching documents with a given permission.

        Parameters
        ----------
        role : str | XqyExpression
            The role of the permission.
        capability : str | XqyExpression
            The capability of the permission (read, update, node-update, insert,
            execute).

        Returns
        -------
        DocumentPermissionQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:document-permission-query
        """
        return DocumentPermissionQuery(
            role,
            capability,
        )

    @staticmethod
    def document_query(
        uris: StringInput,
    ) -> DocumentQuery:
        """Build a composable ``cts:document-query`` call.

        Returns a query matching documents with the given URIs.

        Parameters
        ----------
        uris : StringInput
            One or more document URIs.

        Returns
        -------
        DocumentQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:document-query
        """
        return DocumentQuery(uris)

    @staticmethod
    def document_root_query(root: str | XqyExpression) -> DocumentRootQuery:
        """Build a composable ``cts:document-root-query`` call.

        Returns a query matching documents with a given root element.

        Parameters
        ----------
        root : str | XqyExpression
            The root QName to query.

        Returns
        -------
        DocumentRootQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:document-root-query
        """
        return DocumentRootQuery(
            root,
        )

    @staticmethod
    def element_attribute_pair_geospatial_boxes(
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
    ) -> FunctionCall:
        """Build a composable ``cts:element-attribute-pair-geospatial-boxes`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-attribute-pair-geospatial-boxes``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-pair-geospatial-boxes
        """
        return FunctionCall(
            "cts:element-attribute-pair-geospatial-boxes",
            (
                as_qname(parent_element_names),
                as_qname(latitude_names),
                as_qname(longitude_names),
            ),
            (
                latitude_bounds,
                longitude_bounds,
                options,
                query,
                _double(quality_weight),
                forest_ids,
            ),
        )

    @staticmethod
    def element_attribute_pair_geospatial_query(
        element_name: StringInput,
        latitude_attribute_names: str
        | list[str]
        | XqyExpression
        | list[XqyExpression]
        | None,
        longitude_attribute_names: str
        | list[str]
        | XqyExpression
        | list[XqyExpression]
        | None,
        regions: XqyExpression | list[XqyExpression] | None,
        *,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> ElementAttributePairGeospatialQuery:
        """Build a composable ``cts:element-attribute-pair-geospatial-query`` call.

        Matches named elements whose latitude and longitude attributes give a point that
        falls inside, or equals, any of the given regions.

        Parameters
        ----------
        element_name : StringInput
            Parent element QNames to match; any one of them is enough.
        latitude_attribute_names : StringInput
            Latitude attribute names to match; any one is enough, but only the first
            match inside each point is used.
        longitude_attribute_names : StringInput
            Longitude attribute names to match; any one is enough, but only the first
            match inside each point is used.
        regions : XqyExpression | list[XqyExpression] | None
            Boxes, circles, polygons or points to test against; matching any one region
            is enough.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "coordinate-system=string", "precision=value"; distance units:
            "units=value"; geometry boundaries: "boundaries-included",
            "boundaries-excluded" and "boundaries-<part>-excluded" for latitude,
            longitude, south, west, north, east, circle and endpoints; evaluation:
            "cached", "uncached"; scoring: "score-function=function",
            "slope-factor=number"; term matching: "synonym". The native reference
            describes each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted.

        Returns
        -------
        ElementAttributePairGeospatialQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-pair-geospatial-query
        """
        return ElementAttributePairGeospatialQuery(
            element_name,
            latitude_attribute_names,
            longitude_attribute_names,
            regions,
            options=options,
            weight=weight,
        )

    @staticmethod
    def element_attribute_pair_geospatial_value_match(
        element_names: StringInput,
        latitude_names: StringInput,
        longitude_names: StringInput,
        pattern: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-attribute-pair-geospatial-value-match``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-pair-geospatial-value-match
        """
        return FunctionCall(
            "cts:element-attribute-pair-geospatial-value-match",
            (
                as_qname(element_names),
                as_qname(latitude_names),
                as_qname(longitude_names),
                pattern,
            ),
            (options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def element_attribute_pair_geospatial_values(
        element_names: StringInput,
        latitude_names: StringInput,
        longitude_names: StringInput,
        *,
        start: XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:element-attribute-pair-geospatial-values`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-attribute-pair-geospatial-values``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-pair-geospatial-values
        """
        return FunctionCall(
            "cts:element-attribute-pair-geospatial-values",
            (
                as_qname(element_names),
                as_qname(latitude_names),
                as_qname(longitude_names),
            ),
            (start, options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def element_attribute_range_query(
        element_name: StringInput,
        attribute_name: StringInput,
        operator: str | XqyExpression,
        value: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None,
        *,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> ElementAttributeRangeQuery:
        """Build a composable ``cts:element-attribute-range-query`` call.

        Matches named attributes of named elements by comparing their range index values
        with the given value(s).

        Parameters
        ----------
        element_name : StringInput
            Element QNames to match; any one of them is enough.
        attribute_name : StringInput
            Attribute QNames to match; any one of them is enough.
        operator : str | XqyExpression
            Comparison operator. Accepted operators: "<", "<=", ">", ">=", "=", "!=".
            The native reference defines each comparison.
        value : AtomicInput
            Values to match; any one of them is enough.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "collation=URI"; evaluation: "cached", "uncached",
            "cached-incremental"; occurrence counts: "min-occurs=number",
            "max-occurs=number"; scoring: "score-function=function",
            "slope-factor=number"; term matching: "synonym". The native reference
            describes each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted.

        Returns
        -------
        ElementAttributeRangeQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-range-query
        """
        return ElementAttributeRangeQuery(
            element_name,
            attribute_name,
            operator,
            value,
            options=options,
            weight=weight,
        )

    @staticmethod
    def element_attribute_reference(
        element: str | XqyExpression,
        attribute: str | XqyExpression,
        *,
        options: StringInput = None,
    ) -> FunctionCall:
        """Build a composable ``cts:element-attribute-reference`` call.

        References the element attribute value lexicon, e.g. as an input to
        ``cts:value-tuples``.

        Parameters
        ----------
        element : str | XqyExpression
            An element QName.
        attribute : str | XqyExpression
            An attribute QName.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "type=type", "collation=URI", "nullable",
            "coordinate-system=name", "precision=value"; evaluation: "unchecked". The
            native reference describes each option.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-attribute-reference``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-reference
        """
        return FunctionCall(
            "cts:element-attribute-reference",
            (as_qname(element), as_qname(attribute)),
            (options,),
        )

    @staticmethod
    def element_attribute_value_co_occurrences(
        element_name_1: str | XqyExpression,
        attribute_name_1: str | XqyExpression | None,
        element_name_2: str | XqyExpression,
        attribute_name_2: str | XqyExpression | None,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:element-attribute-value-co-occurrences`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-attribute-value-co-occurrences``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-value-co-occurrences
        """
        return FunctionCall(
            "cts:element-attribute-value-co-occurrences",
            (
                as_qname(element_name_1),
                as_qname(attribute_name_1),
                as_qname(element_name_2),
                as_qname(attribute_name_2),
            ),
            (options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def element_attribute_value_geospatial_co_occurrences(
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
    ) -> FunctionCall:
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

        Returns
        -------
        FunctionCall
            Composable ``cts:element-attribute-value-geospatial-co-occurrences``
            call.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-value-geospatial-co-occurrences
        """
        return FunctionCall(
            "cts:element-attribute-value-geospatial-co-occurrences",
            (
                as_qname(element_name_1),
                as_qname(attribute_name_1),
                as_qname(geo_element_name),
            ),
            (
                (
                    as_qname(coord_child_name_1)
                    if coord_child_name_1 is not None
                    else None
                ),
                (
                    as_qname(coord_child_name_2)
                    if coord_child_name_2 is not None
                    else None
                ),
                options,
                query,
                _double(quality_weight),
                forest_ids,
            ),
        )

    @staticmethod
    def element_attribute_value_match(
        element_names: StringInput,
        attribute_names: StringInput,
        pattern: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:element-attribute-value-match`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-attribute-value-match``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-value-match
        """
        return FunctionCall(
            "cts:element-attribute-value-match",
            (as_qname(element_names), as_qname(attribute_names), pattern),
            (options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def element_attribute_value_query(
        element_name: StringInput,
        attribute_name: StringInput,
        text: StringInput,
        *,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> ElementAttributeValueQuery:
        """Build a composable ``cts:element-attribute-value-query`` call.

        Matches named attributes of named elements whose text equals the given phrase.

        Parameters
        ----------
        element_name : StringInput
            Element QNames to match; any one of them is enough.
        attribute_name : StringInput
            Attribute QNames to match; any one of them is enough.
        text : StringInput
            Attribute values to match; any one of them is enough.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case, diacritic,
            punctuation and whitespace; term matching: "stemmed", "unstemmed",
            "wildcarded", "unwildcarded", "exact", "lang=iso639code", "synonym";
            occurrence counts: "min-occurs=number", "max-occurs=number". The native
            reference describes each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted. Keep it
            between -16 and 64: weights above 64 act as 64, and weights closer to zero
            than 0.0625 do not contribute to the score.

        Returns
        -------
        ElementAttributeValueQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-value-query
        """
        return ElementAttributeValueQuery(
            element_name,
            attribute_name,
            text,
            options=options,
            weight=weight,
        )

    @staticmethod
    def element_attribute_value_ranges(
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
    ) -> FunctionCall:
        """Build a composable ``cts:element-attribute-value-ranges`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-attribute-value-ranges``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-value-ranges
        """
        return FunctionCall(
            "cts:element-attribute-value-ranges",
            (as_qname(element_names), as_qname(attribute_names)),
            (bounds, options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def element_attribute_values(
        element_names: StringInput,
        attribute_names: StringInput,
        *,
        start: str | int | float | bool | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:element-attribute-values`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-attribute-values``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-values
        """
        return FunctionCall(
            "cts:element-attribute-values",
            (as_qname(element_names), as_qname(attribute_names)),
            (start, options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def element_attribute_word_match(
        element_names: StringInput,
        attribute_names: StringInput,
        pattern: str | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:element-attribute-word-match`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-attribute-word-match``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-word-match
        """
        return FunctionCall(
            "cts:element-attribute-word-match",
            (as_qname(element_names), as_qname(attribute_names), pattern),
            (options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def element_attribute_word_query(
        element_name: StringInput,
        attribute_name: StringInput,
        text: StringInput,
        *,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> ElementAttributeWordQuery:
        """Build a composable ``cts:element-attribute-word-query`` call.

        Matches named attributes of named elements whose text contains the given phrase.

        Parameters
        ----------
        element_name : StringInput
            Element QNames to match; any one of them is enough.
        attribute_name : StringInput
            Attribute QNames to match; any one of them is enough.
        text : StringInput
            Words or phrases to match; any one of them is enough.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case, diacritic,
            punctuation and whitespace; term matching: "stemmed", "unstemmed",
            "wildcarded", "unwildcarded", "exact", "lang=iso639code", "synonym",
            "lexicon-expand=value", "lexicon-expansion-limit=number", "limit-check",
            "no-limit-check"; occurrence counts: "min-occurs=number",
            "max-occurs=number". The native reference describes each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted. Keep it
            between -16 and 64: weights above 64 act as 64, and weights closer to zero
            than 0.0625 do not contribute to the score.

        Returns
        -------
        ElementAttributeWordQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-word-query
        """
        return ElementAttributeWordQuery(
            element_name,
            attribute_name,
            text,
            options=options,
            weight=weight,
        )

    @staticmethod
    def element_attribute_words(
        element_names: StringInput,
        attribute_names: StringInput,
        *,
        start: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:element-attribute-words`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-attribute-words``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-attribute-words
        """
        return FunctionCall(
            "cts:element-attribute-words",
            (as_qname(element_names), as_qname(attribute_names)),
            (start, options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def element_child_geospatial_boxes(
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
    ) -> FunctionCall:
        """Build a composable ``cts:element-child-geospatial-boxes`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-child-geospatial-boxes``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-child-geospatial-boxes
        """
        return FunctionCall(
            "cts:element-child-geospatial-boxes",
            (as_qname(parent_element_names), as_qname(child_element_names)),
            (
                latitude_bounds,
                longitude_bounds,
                options,
                query,
                _double(quality_weight),
                forest_ids,
            ),
        )

    @staticmethod
    def element_child_geospatial_query(
        parent_element_name: str
        | list[str]
        | XqyExpression
        | list[XqyExpression]
        | None,
        child_element_names: str
        | list[str]
        | XqyExpression
        | list[XqyExpression]
        | None,
        regions: XqyExpression | list[XqyExpression] | None,
        *,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> ElementChildGeospatialQuery:
        """Build a composable ``cts:element-child-geospatial-query`` call.

        Matches named elements with a child element holding a point that falls inside,
        or equals, any of the given regions.

        Parameters
        ----------
        parent_element_name : StringInput
            Parent element QNames to match; any one of them is enough.
        child_element_names : StringInput
            Child element names holding a complete latitude/longitude point; any one is
            enough, but only the first match inside each point is used.
        regions : XqyExpression | list[XqyExpression] | None
            Boxes, circles, polygons or points to test against; matching any one region
            is enough.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "coordinate-system=string", "precision=string"; distance units:
            "units=value"; point format: "type=long-lat-point", "type=point"; geometry
            boundaries: "boundaries-included", "boundaries-excluded" and
            "boundaries-<part>-excluded" for latitude, longitude, south, west, north,
            east, circle and endpoints; evaluation: "cached", "uncached"; scoring:
            "score-function=function", "slope-factor=number"; term matching: "synonym".
            The native reference describes each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted.

        Returns
        -------
        ElementChildGeospatialQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-child-geospatial-query
        """
        return ElementChildGeospatialQuery(
            parent_element_name,
            child_element_names,
            regions,
            options=options,
            weight=weight,
        )

    @staticmethod
    def element_child_geospatial_value_match(
        element_names: StringInput,
        child_names: StringInput,
        pattern: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:element-child-geospatial-value-match`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-child-geospatial-value-match``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-child-geospatial-value-match
        """
        return FunctionCall(
            "cts:element-child-geospatial-value-match",
            (as_qname(element_names), as_qname(child_names), pattern),
            (options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def element_child_geospatial_values(
        element_names: StringInput,
        child_names: StringInput,
        *,
        start: XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:element-child-geospatial-values`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-child-geospatial-values``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-child-geospatial-values
        """
        return FunctionCall(
            "cts:element-child-geospatial-values",
            (as_qname(element_names), as_qname(child_names)),
            (start, options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def element_geospatial_boxes(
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
    ) -> FunctionCall:
        """Build a composable ``cts:element-geospatial-boxes`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-geospatial-boxes``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-geospatial-boxes
        """
        return FunctionCall(
            "cts:element-geospatial-boxes",
            (as_qname(element_names),),
            (
                latitude_bounds,
                longitude_bounds,
                options,
                query,
                _double(quality_weight),
                forest_ids,
            ),
        )

    @staticmethod
    def element_geospatial_query(
        element_name: StringInput,
        regions: XqyExpression | list[XqyExpression] | None,
        *,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> ElementGeospatialQuery:
        """Build a composable ``cts:element-geospatial-query`` call.

        Matches named elements whose content is a point that falls inside, or equals,
        any of the given regions.

        Parameters
        ----------
        element_name : StringInput
            Element QNames to match; any one of them is enough.
        regions : XqyExpression | list[XqyExpression] | None
            Boxes, circles, polygons or points to test against; matching any one region
            is enough.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "coordinate-system=string", "precision=value"; distance units:
            "units=value"; point format: "type=long-lat-point", "type=point"; geometry
            boundaries: "boundaries-included", "boundaries-excluded" and
            "boundaries-<part>-excluded" for latitude, longitude, south, west, north,
            east, circle and endpoints; evaluation: "cached", "uncached"; scoring:
            "score-function=function", "slope-factor=number"; term matching: "synonym".
            The native reference describes each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted.

        Returns
        -------
        ElementGeospatialQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-geospatial-query
        """
        return ElementGeospatialQuery(
            element_name,
            regions,
            options=options,
            weight=weight,
        )

    @staticmethod
    def element_geospatial_value_match(
        element_names: StringInput,
        pattern: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:element-geospatial-value-match`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-geospatial-value-match``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-geospatial-value-match
        """
        return FunctionCall(
            "cts:element-geospatial-value-match",
            (as_qname(element_names), pattern),
            (options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def element_geospatial_values(
        element_names: StringInput,
        *,
        start: XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:element-geospatial-values`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-geospatial-values``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-geospatial-values
        """
        return FunctionCall(
            "cts:element-geospatial-values",
            (as_qname(element_names),),
            (start, options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def element_pair_geospatial_boxes(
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
    ) -> FunctionCall:
        """Build a composable ``cts:element-pair-geospatial-boxes`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-pair-geospatial-boxes``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-pair-geospatial-boxes
        """
        return FunctionCall(
            "cts:element-pair-geospatial-boxes",
            (
                as_qname(parent_element_names),
                as_qname(latitude_names),
                as_qname(longitude_names),
            ),
            (
                latitude_bounds,
                longitude_bounds,
                options,
                query,
                _double(quality_weight),
                forest_ids,
            ),
        )

    @staticmethod
    def element_pair_geospatial_query(
        element_name: StringInput,
        latitude_element_names: str
        | list[str]
        | XqyExpression
        | list[XqyExpression]
        | None,
        longitude_element_names: str
        | list[str]
        | XqyExpression
        | list[XqyExpression]
        | None,
        regions: XqyExpression | list[XqyExpression] | None,
        *,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> ElementPairGeospatialQuery:
        """Build a composable ``cts:element-pair-geospatial-query`` call.

        Matches named elements whose latitude and longitude children give a point that
        falls inside, or equals, any of the given regions.

        Parameters
        ----------
        element_name : StringInput
            Parent element QNames to match; any one of them is enough.
        latitude_element_names : StringInput
            Latitude element names to match; any one is enough, but only the first match
            inside each point is used.
        longitude_element_names : StringInput
            Longitude element names to match; any one is enough, but only the first
            match inside each point is used.
        regions : XqyExpression | list[XqyExpression] | None
            Boxes, circles, polygons or points to test against; matching any one region
            is enough.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "coordinate-system=string", "precision=value"; distance units:
            "units=value"; geometry boundaries: "boundaries-included",
            "boundaries-excluded" and "boundaries-<part>-excluded" for latitude,
            longitude, south, west, north, east, circle and endpoints; evaluation:
            "cached", "uncached"; scoring: "score-function=function",
            "slope-factor=number"; term matching: "synonym". The native reference
            describes each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted.

        Returns
        -------
        ElementPairGeospatialQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-pair-geospatial-query
        """
        return ElementPairGeospatialQuery(
            element_name,
            latitude_element_names,
            longitude_element_names,
            regions,
            options=options,
            weight=weight,
        )

    @staticmethod
    def element_pair_geospatial_value_match(
        element_names: StringInput,
        latitude_names: StringInput,
        longitude_names: StringInput,
        pattern: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:element-pair-geospatial-value-match`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-pair-geospatial-value-match``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-pair-geospatial-value-match
        """
        return FunctionCall(
            "cts:element-pair-geospatial-value-match",
            (
                as_qname(element_names),
                as_qname(latitude_names),
                as_qname(longitude_names),
                pattern,
            ),
            (options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def element_pair_geospatial_values(
        element_names: StringInput,
        latitude_names: StringInput,
        longitude_names: StringInput,
        *,
        start: XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:element-pair-geospatial-values`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-pair-geospatial-values``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-pair-geospatial-values
        """
        return FunctionCall(
            "cts:element-pair-geospatial-values",
            (
                as_qname(element_names),
                as_qname(latitude_names),
                as_qname(longitude_names),
            ),
            (start, options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def element_query(
        element_name: StringInput,
        query: str | XqyExpression,
    ) -> ElementQuery:
        """Build a composable ``cts:element-query`` call.

        Matches named elements whose content satisfies the given sub-query.

        Parameters
        ----------
        element_name : StringInput
            Element QNames to match; any one of them is enough.
        query : str | XqyExpression
            Query the element content must satisfy; a plain string acts as a word query.

        Returns
        -------
        ElementQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-query
        """
        return ElementQuery(
            element_name,
            query,
        )

    @staticmethod
    def element_range_query(
        element_name: StringInput,
        operator: str | XqyExpression,
        value: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None,
        *,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> ElementRangeQuery:
        """Build a composable ``cts:element-range-query`` call.

        Matches named elements by comparing their range index values with the given
        value(s).

        Parameters
        ----------
        element_name : StringInput
            Element QNames to match; any one of them is enough.
        operator : str | XqyExpression
            Comparison operator. Accepted operators: "<", "<=", ">", ">=", "=", "!=".
            The native reference defines each comparison.
        value : AtomicInput
            Element values to match; any one of them is enough.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "collation=URI"; evaluation: "cached", "uncached",
            "cached-incremental"; occurrence counts: "min-occurs=number",
            "max-occurs=number"; scoring: "score-function=function",
            "slope-factor=number"; term matching: "synonym". The native reference
            describes each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted.

        Returns
        -------
        ElementRangeQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-range-query
        """
        return ElementRangeQuery(
            element_name,
            operator,
            value,
            options=options,
            weight=weight,
        )

    @staticmethod
    def element_reference(
        element: str | XqyExpression,
        *,
        options: StringInput = None,
    ) -> FunctionCall:
        """Build a composable ``cts:element-reference`` call.

        References an element value lexicon for any function taking an index reference,
        such as ``cts:value-tuples``.

        Parameters
        ----------
        element : str | XqyExpression
            An element QName.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "type=type", "collation=URI", "nullable",
            "coordinate-system=name", "precision=value"; evaluation: "unchecked". The
            native reference describes each option.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-reference``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-reference
        """
        return FunctionCall(
            "cts:element-reference",
            (as_qname(element),),
            (options,),
        )

    @staticmethod
    def element_value_co_occurrences(
        element_name_1: str | XqyExpression,
        element_name_2: str | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:element-value-co-occurrences`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-value-co-occurrences``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-value-co-occurrences
        """
        return FunctionCall(
            "cts:element-value-co-occurrences",
            (as_qname(element_name_1), as_qname(element_name_2)),
            (options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def element_value_geospatial_co_occurrences(
        element_name_1: str | XqyExpression,
        geo_element_name: str | XqyExpression,
        *,
        coord_child_name_1: str | XqyExpression | None = None,
        coord_child_name_2: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:element-value-geospatial-co-occurrences`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-value-geospatial-co-occurrences``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-value-geospatial-co-occurrences
        """
        return FunctionCall(
            "cts:element-value-geospatial-co-occurrences",
            (as_qname(element_name_1), as_qname(geo_element_name)),
            (
                (
                    as_qname(coord_child_name_1)
                    if coord_child_name_1 is not None
                    else None
                ),
                (
                    as_qname(coord_child_name_2)
                    if coord_child_name_2 is not None
                    else None
                ),
                options,
                query,
                _double(quality_weight),
                forest_ids,
            ),
        )

    @staticmethod
    def element_value_match(
        element_names: StringInput,
        pattern: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:element-value-match`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-value-match``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-value-match
        """
        return FunctionCall(
            "cts:element-value-match",
            (as_qname(element_names), pattern),
            (options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def element_value_query(
        element_name: StringInput,
        text: StringInput = None,
        *,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> ElementValueQuery:
        """Build a composable ``cts:element-value-query`` call.

        Matches named elements whose text equals the given phrase.

        Parameters
        ----------
        element_name : StringInput
            Element QNames to match; any one of them is enough.
        text : StringInput
            Element values to match; any one of them is enough.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case, diacritic,
            punctuation and whitespace; term matching: "stemmed", "unstemmed",
            "wildcarded", "unwildcarded", "exact", "lang=iso639code", "synonym";
            occurrence counts: "min-occurs=number", "max-occurs=number". The native
            reference describes each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted. Keep it
            between -16 and 64: weights above 64 act as 64, and weights closer to zero
            than 0.0625 do not contribute to the score.

        Returns
        -------
        ElementValueQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-value-query
        """
        return ElementValueQuery(
            element_name,
            text=text,
            options=options,
            weight=weight,
        )

    @staticmethod
    def element_value_ranges(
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
    ) -> FunctionCall:
        """Build a composable ``cts:element-value-ranges`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-value-ranges``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-value-ranges
        """
        return FunctionCall(
            "cts:element-value-ranges",
            (as_qname(element_names),),
            (bounds, options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def element_values(
        element_names: StringInput,
        *,
        start: str | int | float | bool | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:element-values`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-values``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-values
        """
        return FunctionCall(
            "cts:element-values",
            (as_qname(element_names),),
            (start, options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def element_walk(
        node: NodeInput,
        element: StringInput,
        expr: XqyExpression | list[XqyExpression] | None,
    ) -> FunctionCall:
        """Build a composable ``cts:element-walk`` call.

        Copies the node, substituting the result of an expression for each matching
        element.

        Parameters
        ----------
        node : NodeInput
            Document or element node to process (text nodes are not accepted).
        element : StringInput
            The name of elements to replace.
        expr : XqyExpression | list[XqyExpression] | None
            Replacement expression evaluated per match; it can refer to ``$cts:node``
            and ``$cts:action``.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-walk``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-walk
        """
        return FunctionCall(
            "cts:element-walk",
            (node, as_qname(element), expr),
        )

    @staticmethod
    def element_word_match(
        element_names: StringInput,
        pattern: str | XqyExpression | None,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:element-word-match`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-word-match``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-word-match
        """
        return FunctionCall(
            "cts:element-word-match",
            (as_qname(element_names), pattern),
            (options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def element_word_query(
        element_name: StringInput,
        text: StringInput,
        *,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> ElementWordQuery:
        """Build a composable ``cts:element-word-query`` call.

        Matches named elements whose text contains the given phrase.

        Parameters
        ----------
        element_name : StringInput
            Element QNames to match; any one of them is enough.
        text : StringInput
            Words or phrases to match; any one of them is enough.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case, diacritic,
            punctuation and whitespace; term matching: "stemmed", "unstemmed",
            "wildcarded", "unwildcarded", "exact", "lang=iso639code", "synonym",
            "lexicon-expand=value", "lexicon-expansion-limit=number", "limit-check",
            "no-limit-check"; scoring: "distance-weight=number"; occurrence counts:
            "min-occurs=number", "max-occurs=number". The native reference describes
            each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted. Keep it
            between -16 and 64: weights above 64 act as 64, and weights closer to zero
            than 0.0625 do not contribute to the score.

        Returns
        -------
        ElementWordQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-word-query
        """
        return ElementWordQuery(
            element_name,
            text,
            options=options,
            weight=weight,
        )

    @staticmethod
    def element_words(
        element_names: StringInput,
        *,
        start: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:element-words`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:element-words``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:element-words
        """
        return FunctionCall(
            "cts:element-words",
            (as_qname(element_names),),
            (start, options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def entity(
        id: str | XqyExpression,
        normalized_text: str | XqyExpression,
        text: str | XqyExpression,
        type: str | XqyExpression,
    ) -> FunctionCall:
        """Build a composable ``cts:entity`` call.

        Returns a cts:entity object.

        Parameters
        ----------
        id : str | XqyExpression
            Identifier shared by all dictionary entries of one entity (e.g. a SKOS
            concept URI); exposed as ``$cts:entity-id`` during highlighting and walking.
        normalized_text : str | XqyExpression
            Canonical form of the entity (e.g. a preferred label); exposed as
            ``$cts:normalized-text``.
        text : str | XqyExpression
            Word or phrase to recognize; matched exactly unless the dictionary is
            case-insensitive.
        type : str | XqyExpression
            Entity type (e.g. a top concept); exposed as ``$cts:entity-type``.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:entity``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:entity
        """
        return FunctionCall(
            "cts:entity",
            (id, normalized_text, text, type),
        )

    @staticmethod
    def entity_dictionary(
        entities: NodeInput,
        *,
        options: StringInput = None,
    ) -> FunctionCall:
        """Build a composable ``cts:entity-dictionary`` call.

        Returns a cts:entity-dictionary object.

        Parameters
        ----------
        entities : NodeInput
            The entities to put into the dictionary.
        options : StringInput
            Native option strings; without them the dictionary is case-sensitive,
            matches whole words only and allows overlapping labels. Options by purpose -
            matching sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case;
            word boundaries: "whole-words", "partial-words"; overlapping labels:
            "allow-overlaps", "remove-overlaps". The native reference describes each
            option.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:entity-dictionary``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:entity-dictionary
        """
        return FunctionCall(
            "cts:entity-dictionary",
            (entities,),
            (options,),
        )

    @staticmethod
    def entity_dictionary_get(uri: str | XqyExpression) -> FunctionCall:
        """Build a composable ``cts:entity-dictionary-get`` call.

        Retrieve an entity dictionary previously cached in the database.

        Parameters
        ----------
        uri : str | XqyExpression
            URI of a previously saved entity dictionary.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:entity-dictionary-get``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:entity-dictionary-get
        """
        return FunctionCall(
            "cts:entity-dictionary-get",
            (uri,),
        )

    @staticmethod
    def entity_dictionary_parse(
        contents: StringInput,
        *,
        options: StringInput = None,
    ) -> FunctionCall:
        """Build a composable ``cts:entity-dictionary-parse`` call.

        Builds an entity dictionary from its text serialization.

        Parameters
        ----------
        contents : StringInput
            Dictionary entries, one per line or string, each with four tab-separated
            fields: ID, normalized text, matched text and type (see ``cts:entity``). All
            inputs are merged into one dictionary.
        options : StringInput
            Native option strings; without them the dictionary is case-sensitive,
            matches whole words only and allows overlapping labels. Options by purpose -
            matching sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case;
            word boundaries: "whole-words", "partial-words"; overlapping labels:
            "allow-overlaps", "remove-overlaps". The native reference describes each
            option.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:entity-dictionary-parse``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:entity-dictionary-parse
        """
        return FunctionCall(
            "cts:entity-dictionary-parse",
            (contents,),
            (options,),
        )

    @staticmethod
    def entity_highlight(
        node: NodeInput,
        expr: XqyExpression | list[XqyExpression] | None,
        *,
        dict: XqyExpression | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:entity-highlight`` call.

        Copies the node, substituting the result of an expression for each recognized
        entity.

        Parameters
        ----------
        node : NodeInput
            Document or element node to process (text nodes are not accepted).
        expr : XqyExpression | list[XqyExpression] | None
            Replacement expression evaluated per entity; it can refer to the ``$cts:*``
            match variables (text, node, entity type, normalized text, start, action).
        dict : XqyExpression | None
            Entity dictionary used to recognize entities; there is currently no default,
            so pass one.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:entity-highlight``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:entity-highlight
        """
        return FunctionCall(
            "cts:entity-highlight",
            (node, expr),
            (dict,),
        )

    @staticmethod
    def entity_walk(
        node: NodeInput,
        expr: XqyExpression | list[XqyExpression] | None,
        *,
        dict: XqyExpression | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:entity-walk`` call.

        Visits each recognized entity in a document or element and evaluates an
        expression for it.

        Parameters
        ----------
        node : NodeInput
            Document or element node to process (text nodes are not accepted).
        expr : XqyExpression | list[XqyExpression] | None
            Expression evaluated per entity; it can refer to the ``$cts:*`` match
            variables (text, node, entity type, normalized text, entity ID, start,
            action).
        dict : XqyExpression | None
            Entity dictionary used to recognize entities; there is currently no default,
            so pass one.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:entity-walk``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:entity-walk
        """
        return FunctionCall(
            "cts:entity-walk",
            (node, expr),
            (dict,),
        )

    @staticmethod
    def estimate(
        query: str | XqyExpression | None = None,
        *,
        options: StringInput = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
        maximum: float | XqyExpression | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:estimate`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:estimate``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:estimate
        """
        return FunctionCall(
            "cts:estimate",
            (query,),
            (options, _double(quality_weight), forest_ids, _double(maximum)),
        )

    @staticmethod
    def false_query() -> FalseQuery:
        """Build a composable ``cts:false-query`` call.

        Returns a query that matches no fragments.

        Returns
        -------
        FalseQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:false-query
        """
        return FalseQuery()

    @staticmethod
    def field_range_query(
        field_name: StringInput,
        operator: str | XqyExpression,
        value: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None,
        *,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> FieldRangeQuery:
        """Build a composable ``cts:field-range-query`` call.

        Matches named fields by comparing their range index values with the given
        value(s).

        Parameters
        ----------
        field_name : StringInput
            Field names to match; any one of them is enough.
        operator : str | XqyExpression
            Comparison operator. Accepted operators: "<", "<=", ">", ">=", "=", "!=".
            The native reference defines each comparison.
        value : AtomicInput
            Field values to compare; any one of them is enough. Their type must match
            the range index.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "collation=URI"; evaluation: "cached", "uncached",
            "cached-incremental"; occurrence counts: "min-occurs=number",
            "max-occurs=number"; scoring: "score-function=function",
            "slope-factor=number"; term matching: "synonym". The native reference
            describes each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted.

        Returns
        -------
        FieldRangeQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:field-range-query
        """
        return FieldRangeQuery(
            field_name,
            operator,
            value,
            options=options,
            weight=weight,
        )

    @staticmethod
    def field_reference(
        field: str | XqyExpression,
        *,
        options: StringInput = None,
    ) -> FunctionCall:
        """Build a composable ``cts:field-reference`` call.

        References the field value lexicon, e.g. as an input to ``cts:value-tuples``.

        Parameters
        ----------
        field : str | XqyExpression
            A field name.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "type=type", "collation=URI", "nullable",
            "coordinate-system=name", "precision=value"; evaluation: "unchecked". The
            native reference describes each option.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:field-reference``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:field-reference
        """
        return FunctionCall(
            "cts:field-reference",
            (field,),
            (options,),
        )

    @staticmethod
    def field_value_co_occurrences(
        field_name_1: str | XqyExpression,
        field_name_2: str | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:field-value-co-occurrences`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:field-value-co-occurrences``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:field-value-co-occurrences
        """
        return FunctionCall(
            "cts:field-value-co-occurrences",
            (field_name_1, field_name_2),
            (options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def field_value_match(
        field_names: StringInput,
        pattern: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:field-value-match`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:field-value-match``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:field-value-match
        """
        return FunctionCall(
            "cts:field-value-match",
            (field_names, pattern),
            (options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def field_value_query(
        field_name: StringInput,
        text: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None,
        *,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> FieldValueQuery:
        """Build a composable ``cts:field-value-query`` call.

        Matches fields whose whole value equals the given text.

        Parameters
        ----------
        field_name : StringInput
            Field names to search; a match in any one of them is enough.
        text : AtomicInput
            Values to match, any one being enough. Use strings for XML and metadata;
            JSON also accepts numbers and booleans, and an empty sequence matches null.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case, diacritic,
            punctuation and whitespace; term matching: "stemmed", "unstemmed",
            "wildcarded", "unwildcarded", "exact", "lang=iso639code", "synonym",
            "lexicon-expansion-limit=number", "limit-check", "no-limit-check"; scoring:
            "distance-weight=number"; occurrence counts: "min-occurs=number",
            "max-occurs=number". The native reference describes each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted. Keep it
            between -16 and 64: weights above 64 act as 64, and weights closer to zero
            than 0.0625 do not contribute to the score.

        Returns
        -------
        FieldValueQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:field-value-query
        """
        return FieldValueQuery(
            field_name,
            text,
            options=options,
            weight=weight,
        )

    @staticmethod
    def field_value_ranges(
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
    ) -> FunctionCall:
        """Build a composable ``cts:field-value-ranges`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:field-value-ranges``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:field-value-ranges
        """
        return FunctionCall(
            "cts:field-value-ranges",
            (field_names,),
            (bounds, options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def field_values(
        field_names: StringInput,
        *,
        start: str | int | float | bool | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:field-values`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:field-values``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:field-values
        """
        return FunctionCall(
            "cts:field-values",
            (field_names,),
            (start, options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def field_word_match(
        field_names: StringInput,
        pattern: str | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:field-word-match`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:field-word-match``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:field-word-match
        """
        return FunctionCall(
            "cts:field-word-match",
            (field_names, pattern),
            (options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def field_word_query(
        field_name: StringInput,
        text: StringInput,
        *,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> FieldWordQuery:
        """Build a composable ``cts:field-word-query`` call.

        Matches fields whose text contains the given phrase.

        Parameters
        ----------
        field_name : StringInput
            Field names to search; a match in any one of them is enough.
        text : StringInput
            Words or phrases to match; any one of them is enough.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case, diacritic,
            punctuation and whitespace; term matching: "stemmed", "unstemmed",
            "wildcarded", "unwildcarded", "exact", "lang=iso639code", "synonym",
            "lexicon-expand=value", "lexicon-expansion-limit=number", "limit-check",
            "no-limit-check"; scoring: "distance-weight=number"; occurrence counts:
            "min-occurs=number", "max-occurs=number". The native reference describes
            each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted. Keep it
            between -16 and 64: weights above 64 act as 64, and weights closer to zero
            than 0.0625 do not contribute to the score.

        Returns
        -------
        FieldWordQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:field-word-query
        """
        return FieldWordQuery(field_name, text, options=options, weight=weight)

    @staticmethod
    def field_words(
        field_names: StringInput,
        *,
        start: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:field-words`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:field-words``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:field-words
        """
        return FunctionCall(
            "cts:field-words",
            (field_names,),
            (start, options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def fitness(*, node: NodeInput = None) -> FunctionCall:
        """Build a composable ``cts:fitness`` call.

        Gives the fitness of the given node, defaulting to the context node.

        Parameters
        ----------
        node : NodeInput
            Node to evaluate, usually a ``cts:search`` result item.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:fitness``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:fitness
        """
        return FunctionCall(
            "cts:fitness",
            (),
            (node,),
        )

    @staticmethod
    def fitness_order(
        *,
        options: StringInput = None,
    ) -> FunctionCall:
        """Build a composable ``cts:fitness-order`` call.

        Builds an ordering clause that sorts ``cts:search`` results by fitness.

        Parameters
        ----------
        options : StringInput
            Native option strings: "descending" or "ascending" fitness order.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:fitness-order``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:fitness-order
        """
        return FunctionCall(
            "cts:fitness-order",
            (),
            (options,),
        )

    @staticmethod
    def frequency(value: XqyExpression) -> FunctionCall:
        """Build a composable ``cts:frequency`` call.

        Gives how often a value returned by a lexicon lookup occurs.

        Parameters
        ----------
        value : XqyExpression
            Value returned by a lexicon function such as ``cts:values`` or
            ``cts:words``.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:frequency``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:frequency
        """
        return FunctionCall(
            "cts:frequency",
            (value,),
        )

    @staticmethod
    def geospatial_attribute_pair_reference(
        element: str | XqyExpression,
        lat: str | XqyExpression,
        long: str | XqyExpression,
        *,
        options: StringInput = None,
    ) -> FunctionCall:
        """Build a composable ``cts:geospatial-attribute-pair-reference`` call.

        References a geospatial attribute-pair range index, e.g. as an input to
        ``cts:value-tuples``; fails if the index is missing.

        Parameters
        ----------
        element : str | XqyExpression
            An element QName name.
        lat : str | XqyExpression
            An attribute QName name.
        long : str | XqyExpression
            An attribute QName name.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "type=type", "coordinate-system=string", "precision=value",
            "nullable"; evaluation: "unchecked". The native reference describes each
            option.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:geospatial-attribute-pair-reference``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:geospatial-attribute-pair-reference
        """
        return FunctionCall(
            "cts:geospatial-attribute-pair-reference",
            (as_qname(element), as_qname(lat), as_qname(long)),
            (options,),
        )

    @staticmethod
    def geospatial_boxes(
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
    ) -> FunctionCall:
        """Build a composable ``cts:geospatial-boxes`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:geospatial-boxes``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:geospatial-boxes
        """
        return FunctionCall(
            "cts:geospatial-boxes",
            (geo_indexes,),
            (
                latitude_bounds,
                longitude_bounds,
                options,
                query,
                _double(quality_weight),
                forest_ids,
            ),
        )

    @staticmethod
    def geospatial_co_occurrences(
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
    ) -> FunctionCall:
        """Build a composable ``cts:geospatial-co-occurrences`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:geospatial-co-occurrences``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:geospatial-co-occurrences
        """
        return FunctionCall(
            "cts:geospatial-co-occurrences",
            (
                as_qname(geo_element_name_1),
                as_qname(child_1_name_1),
                as_qname(child_1_name_2),
                as_qname(geo_element_name_2),
            ),
            (
                as_qname(child_2_name_1) if child_2_name_1 is not None else None,
                as_qname(child_2_name_2) if child_2_name_2 is not None else None,
                options,
                query,
                _double(quality_weight),
                forest_ids,
            ),
        )

    @staticmethod
    def geospatial_element_child_reference(
        element: str | XqyExpression,
        child: str | XqyExpression,
        *,
        options: StringInput = None,
    ) -> FunctionCall:
        """Build a composable ``cts:geospatial-element-child-reference`` call.

        References the geospatial element child range index, e.g. as an input to
        ``cts:value-tuples``.

        Parameters
        ----------
        element : str | XqyExpression
            An element QName name.
        child : str | XqyExpression
            An element QName name.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "type=type", "coordinate-system=string", "precision=value",
            "nullable"; evaluation: "unchecked". The native reference describes each
            option.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:geospatial-element-child-reference``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:geospatial-element-child-reference
        """
        return FunctionCall(
            "cts:geospatial-element-child-reference",
            (as_qname(element), as_qname(child)),
            (options,),
        )

    @staticmethod
    def geospatial_element_pair_reference(
        element: str | XqyExpression,
        lat: str | XqyExpression,
        long: str | XqyExpression,
        *,
        options: StringInput = None,
    ) -> FunctionCall:
        """Build a composable ``cts:geospatial-element-pair-reference`` call.

        References the geospatial element pair range index, e.g. as an input to
        ``cts:value-tuples``.

        Parameters
        ----------
        element : str | XqyExpression
            An element QName name.
        lat : str | XqyExpression
            An element QName name.
        long : str | XqyExpression
            An element QName name.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "type=type", "coordinate-system=string", "precision=value",
            "nullable"; evaluation: "unchecked". The native reference describes each
            option.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:geospatial-element-pair-reference``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:geospatial-element-pair-reference
        """
        return FunctionCall(
            "cts:geospatial-element-pair-reference",
            (as_qname(element), as_qname(lat), as_qname(long)),
            (options,),
        )

    @staticmethod
    def geospatial_element_reference(
        element: str | XqyExpression,
        *,
        options: StringInput = None,
    ) -> FunctionCall:
        """Build a composable ``cts:geospatial-element-reference`` call.

        References the geospatial element range index, e.g. as an input to
        ``cts:value-tuples``.

        Parameters
        ----------
        element : str | XqyExpression
            An element name.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "type=type", "coordinate-system=string", "precision=value",
            "nullable"; evaluation: "unchecked". The native reference describes each
            option.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:geospatial-element-reference``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:geospatial-element-reference
        """
        return FunctionCall(
            "cts:geospatial-element-reference",
            (as_qname(element),),
            (options,),
        )

    @staticmethod
    def geospatial_json_property_child_reference(
        property: str | XqyExpression,
        child: str | XqyExpression,
        *,
        options: StringInput = None,
    ) -> FunctionCall:
        """Build a composable ``cts:geospatial-json-property-child-reference`` call.

        References the geospatial JSON property child range index, e.g. as an input to
        ``cts:value-tuples``.

        Parameters
        ----------
        property : str | XqyExpression
            A JSON property name.
        child : str | XqyExpression
            A JSON property name.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "type=type", "coordinate-system=string", "precision=value",
            "nullable"; evaluation: "unchecked". The native reference describes each
            option.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:geospatial-json-property-child-reference``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:geospatial-json-property-child-reference
        """
        return FunctionCall(
            "cts:geospatial-json-property-child-reference",
            (property, child),
            (options,),
        )

    @staticmethod
    def geospatial_json_property_pair_reference(
        property: str | XqyExpression,
        lat: str | XqyExpression,
        long: str | XqyExpression,
        *,
        options: StringInput = None,
    ) -> FunctionCall:
        """Build a composable ``cts:geospatial-json-property-pair-reference`` call.

        References the geospatial JSON property pair range index, e.g. as an input to
        ``cts:value-tuples``.

        Parameters
        ----------
        property : str | XqyExpression
            A JSON property name.
        lat : str | XqyExpression
            A JSON property name.
        long : str | XqyExpression
            A JSON property name.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "type=type", "coordinate-system=name", "precision=value",
            "nullable"; evaluation: "unchecked". The native reference describes each
            option.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:geospatial-json-property-pair-reference``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:geospatial-json-property-pair-reference
        """
        return FunctionCall(
            "cts:geospatial-json-property-pair-reference",
            (property, lat, long),
            (options,),
        )

    @staticmethod
    def geospatial_json_property_reference(
        property: str | XqyExpression,
        *,
        options: StringInput = None,
    ) -> FunctionCall:
        """Build a composable ``cts:geospatial-json-property-reference`` call.

        References the geospatial JSON property range index, e.g. as an input to
        ``cts:value-tuples``.

        Parameters
        ----------
        property : str | XqyExpression
            A JSON property name.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "type=type", "coordinate-system=string", "precision=value",
            "nullable"; evaluation: "unchecked". The native reference describes each
            option.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:geospatial-json-property-reference``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:geospatial-json-property-reference
        """
        return FunctionCall(
            "cts:geospatial-json-property-reference",
            (property,),
            (options,),
        )

    @staticmethod
    def geospatial_path_reference(
        path_expression: str | XqyExpression,
        *,
        options: StringInput = None,
        map: XqyExpression | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:geospatial-path-reference`` call.

        References the geospatial path range index, e.g. as an input to
        ``cts:value-tuples``.

        Parameters
        ----------
        path_expression : str | XqyExpression
            A path expression.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "type=type", "coordinate-system=string", "precision=value",
            "nullable"; evaluation: "unchecked". The native reference describes each
            option.
        map : XqyExpression | None
            Map from namespace prefix to namespace URI, added to the in-scope bindings
            used for the path.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:geospatial-path-reference``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:geospatial-path-reference
        """
        bindings = namespace_map(map)
        return FunctionCall(
            "cts:geospatial-path-reference",
            (path_expression,),
            (options, bindings),
        )

    @staticmethod
    def geospatial_region_path_reference(
        path_expression: str | XqyExpression,
        *,
        options: StringInput = None,
        namespaces: XqyExpression | None = None,
        geohash_precision: int | XqyExpression | None = None,
        units: str | XqyExpression | None = None,
        invalid_values: str | XqyExpression | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:geospatial-region-path-reference`` call.

        References a geospatial region path index, e.g. for
        ``cts:geospatial-region-query``.

        Parameters
        ----------
        path_expression : str | XqyExpression
            The XPath expression specified in the index configuration.
        options : StringInput
            Native option strings matching the index configuration; none by default.
            Options by purpose - index selection: "coordinate-system=string",
            "precision=value"; evaluation: "unchecked". The native reference describes
            each option.
        namespaces : XqyExpression | None
            Map from namespace prefix to namespace URI, added to the in-scope bindings
            used for the path.
        geohash_precision : int | XqyExpression | None
            Geohash precision configured for the index (1 to 12).
        units : str | XqyExpression | None
            Distance units configured for the index: 'miles', 'km', 'feet' or 'meters'.
        invalid_values : str | XqyExpression | None
            Invalid-values setting of the index: 'reject' or 'ignore'.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:geospatial-region-path-reference``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:geospatial-region-path-reference
        """
        namespaces = namespace_map(namespaces)
        return FunctionCall(
            "cts:geospatial-region-path-reference",
            (path_expression,),
            (options, namespaces, geohash_precision, units, invalid_values),
        )

    @staticmethod
    def geospatial_region_query(
        geospatial_region_reference: XqyExpression | list[XqyExpression] | None,
        operation: str | XqyExpression,
        regions: XqyExpression | list[XqyExpression] | None,
        *,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> GeospatialRegionQuery:
        """Build a composable ``cts:geospatial-region-query`` call.

        Matches documents containing regions that relate to the given regions in the
        requested way.

        Parameters
        ----------
        geospatial_region_reference : XqyExpression | list[XqyExpression] | None
            Region path index references (see ``cts:geospatial-region-path-reference``)
            locating regions in documents.
        operation : str | XqyExpression
            Relationship that indexed regions must have with ``regions``, e.g. contains,
            covered-by, covers, disjoint, intersects, overlaps, within, equals, touches
            or crosses.
        regions : XqyExpression | list[XqyExpression] | None
            Regions on the right-hand side of ``operation``.
        options : StringInput
            Native option strings; none by default. Options by purpose - distance:
            "units=value", "tolerance=distance"; scoring:
            "score-function=function", "slope-factor=number"; term matching: "synonym".
            The native reference describes each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted.

        Returns
        -------
        GeospatialRegionQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:geospatial-region-query
        """
        return GeospatialRegionQuery(
            geospatial_region_reference,
            operation,
            regions,
            options=options,
            weight=weight,
        )

    @staticmethod
    def highlight(
        node: NodeInput,
        query: str | XqyExpression,
        expr: XqyExpression | list[XqyExpression] | None,
    ) -> FunctionCall:
        """Build a composable ``cts:highlight`` call.

        Copies the node, substituting the result of an expression for each text match of
        the query.

        Parameters
        ----------
        node : NodeInput
            Document or element node to process (text nodes are not accepted).
        query : str | XqyExpression
            Query whose text matches are processed; a plain string acts as a word query.
        expr : XqyExpression | list[XqyExpression] | None
            Replacement expression evaluated per match; it can refer to the ``$cts:*``
            match variables (text, node, queries, start, action).

        Returns
        -------
        FunctionCall
            Composable call to ``cts:highlight``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:highlight
        """
        return FunctionCall(
            "cts:highlight",
            (node, query, expr),
        )

    @staticmethod
    def index_order(
        index: XqyExpression,
        *,
        options: StringInput = None,
    ) -> FunctionCall:
        """Build a composable ``cts:index-order`` call.

        Builds an ordering clause that sorts ``cts:search`` results by index.

        Parameters
        ----------
        index : XqyExpression
            A reference to a range index.
        options : StringInput
            Native option strings; none by default. Recognized options: "descending",
            "ascending". The native reference describes each option.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:index-order``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:index-order
        """
        return FunctionCall(
            "cts:index-order",
            (index,),
            (options,),
        )

    @staticmethod
    def iri_reference() -> FunctionCall:
        """Build a composable ``cts:iri-reference`` call.

        References the URI lexicon like ``cts:uri-reference``, but yields the URIs as
        ``sem:iri`` values instead of ``xs:string``; intended as an input to
        ``cts:value-tuples``.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:iri-reference``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:iri-reference
        """
        return FunctionCall(
            "cts:iri-reference",
            (),
        )

    @staticmethod
    def json_property_child_geospatial_query(
        parent_property_name: str
        | list[str]
        | XqyExpression
        | list[XqyExpression]
        | None,
        child_property_names: str
        | list[str]
        | XqyExpression
        | list[XqyExpression]
        | None,
        regions: XqyExpression | list[XqyExpression] | None,
        *,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> JsonPropertyChildGeospatialQuery:
        """Build a composable ``cts:json-property-child-geospatial-query`` call.

        Matches named JSON properties with a child property holding a point that falls
        inside, or equals, any of the given regions.

        Parameters
        ----------
        parent_property_name : StringInput
            Parent property names to match; any one of them is enough.
        child_property_names : StringInput
            Child property names holding a complete latitude/longitude point; any one is
            enough, but only the first match inside each point is used.
        regions : XqyExpression | list[XqyExpression] | None
            Boxes, circles, polygons or points to test against; matching any one region
            is enough.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "coordinate-system=string", "precision=string"; distance units:
            "units=value"; point format: "type=long-lat-point", "type=point"; geometry
            boundaries: "boundaries-included", "boundaries-excluded" and
            "boundaries-<part>-excluded" for latitude, longitude, south, west, north,
            east, circle and endpoints; evaluation: "cached", "uncached"; scoring:
            "score-function=function", "slope-factor=number"; term matching: "synonym".
            The native reference describes each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted.

        Returns
        -------
        JsonPropertyChildGeospatialQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:json-property-child-geospatial-query
        """
        return JsonPropertyChildGeospatialQuery(
            parent_property_name,
            child_property_names,
            regions,
            options=options,
            weight=weight,
        )

    @staticmethod
    def json_property_geospatial_query(
        property_name: StringInput,
        regions: XqyExpression | list[XqyExpression] | None,
        *,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> JsonPropertyGeospatialQuery:
        """Build a composable ``cts:json-property-geospatial-query`` call.

        Matches named JSON properties whose content is a point that falls inside, or
        equals, any of the given regions.

        Parameters
        ----------
        property_name : StringInput
            JSON property names to match; any one of them is enough.
        regions : XqyExpression | list[XqyExpression] | None
            Boxes, circles, polygons or points to test against; matching any one region
            is enough.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "coordinate-system=string", "precision=string"; distance units:
            "units=value"; point format: "type=long-lat-point", "type=point"; geometry
            boundaries: "boundaries-included", "boundaries-excluded" and
            "boundaries-<part>-excluded" for latitude, longitude, south, west, north,
            east, circle and endpoints; evaluation: "cached", "uncached"; scoring:
            "score-function=function", "slope-factor=number"; term matching: "synonym".
            The native reference describes each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted.

        Returns
        -------
        JsonPropertyGeospatialQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:json-property-geospatial-query
        """
        return JsonPropertyGeospatialQuery(
            property_name,
            regions,
            options=options,
            weight=weight,
        )

    @staticmethod
    def json_property_pair_geospatial_query(
        property_name: StringInput,
        latitude_property_names: str
        | list[str]
        | XqyExpression
        | list[XqyExpression]
        | None,
        longitude_property_names: str
        | list[str]
        | XqyExpression
        | list[XqyExpression]
        | None,
        regions: XqyExpression | list[XqyExpression] | None,
        *,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> JsonPropertyPairGeospatialQuery:
        """Build a composable ``cts:json-property-pair-geospatial-query`` call.

        Matches named JSON properties whose latitude and longitude children give a point
        that falls inside, or equals, any of the given regions.

        Parameters
        ----------
        property_name : StringInput
            Parent property names to match; any one of them is enough.
        latitude_property_names : StringInput
            Latitude property names to match; any one is enough, but only the first
            match inside each point is used.
        longitude_property_names : StringInput
            Longitude property names to match; any one is enough, but only the first
            match inside each point is used.
        regions : XqyExpression | list[XqyExpression] | None
            Boxes, circles, polygons or points to test against; matching any one region
            is enough.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "coordinate-system=string", "precision=value"; distance units:
            "units=value"; geometry boundaries: "boundaries-included",
            "boundaries-excluded" and "boundaries-<part>-excluded" for latitude,
            longitude, south, west, north, east, circle and endpoints; evaluation:
            "cached", "uncached"; scoring: "score-function=function",
            "slope-factor=number"; term matching: "synonym". The native reference
            describes each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted.

        Returns
        -------
        JsonPropertyPairGeospatialQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:json-property-pair-geospatial-query
        """
        return JsonPropertyPairGeospatialQuery(
            property_name,
            latitude_property_names,
            longitude_property_names,
            regions,
            options=options,
            weight=weight,
        )

    @staticmethod
    def json_property_range_query(
        property_name: StringInput,
        operator: str | XqyExpression,
        value: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None,
        *,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> JsonPropertyRangeQuery:
        """Build a composable ``cts:json-property-range-query`` call.

        Matches named JSON properties by comparing their range index values with the
        given value(s).

        Parameters
        ----------
        property_name : StringInput
            Property names to match; any one of them is enough.
        operator : str | XqyExpression
            Comparison operator. Accepted operators: "<", "<=", ">", ">=", "=", "!=".
            The native reference defines each comparison.
        value : AtomicInput
            Property values to compare; any one of them is enough. Their type must match
            the range index.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "collation=URI"; evaluation: "cached", "uncached",
            "cached-incremental"; occurrence counts: "min-occurs=number",
            "max-occurs=number"; scoring: "score-function=function",
            "slope-factor=number"; term matching: "synonym". The native reference
            describes each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted.

        Returns
        -------
        JsonPropertyRangeQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:json-property-range-query
        """
        return JsonPropertyRangeQuery(
            property_name,
            operator,
            value,
            options=options,
            weight=weight,
        )

    @staticmethod
    def json_property_reference(
        property: str | XqyExpression,
        *,
        options: StringInput = None,
    ) -> FunctionCall:
        """Build a composable ``cts:json-property-reference`` call.

        References the JSON property value lexicon, e.g. as an input to
        ``cts:value-tuples``.

        Parameters
        ----------
        property : str | XqyExpression
            A property name.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "type=type", "collation=URI", "nullable",
            "coordinate-system=name", "precision=value"; evaluation: "unchecked". The
            native reference describes each option.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:json-property-reference``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:json-property-reference
        """
        return FunctionCall(
            "cts:json-property-reference",
            (property,),
            (options,),
        )

    @staticmethod
    def json_property_scope_query(
        property_name: StringInput,
        query: str | XqyExpression,
    ) -> JsonPropertyScopeQuery:
        """Build a composable ``cts:json-property-scope-query`` call.

        Matches named JSON properties whose content satisfies the given sub-query.

        Parameters
        ----------
        property_name : StringInput
            Property names to match; any one of them is enough.
        query : str | XqyExpression
            Query the property content must satisfy; a plain string acts as a word
            query.

        Returns
        -------
        JsonPropertyScopeQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:json-property-scope-query
        """
        return JsonPropertyScopeQuery(property_name, query)

    @staticmethod
    def json_property_value_query(
        property_name: StringInput,
        value: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None,
        *,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> JsonPropertyValueQuery:
        """Build a composable ``cts:json-property-value-query`` call.

        Matches named JSON properties whose value equals the given value.

        Parameters
        ----------
        property_name : StringInput
            Property names to match; any one of them is enough.
        value : AtomicInput
            Property values to match, any one being enough; strings, numbers and
            booleans match nodes of that type and an empty sequence matches null.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case, diacritic,
            punctuation and whitespace; term matching: "stemmed", "unstemmed",
            "wildcarded", "unwildcarded", "exact", "lang=iso639code", "synonym";
            occurrence counts: "min-occurs=number", "max-occurs=number". The native
            reference describes each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted. Keep it
            between -16 and 64: weights above 64 act as 64, and weights closer to zero
            than 0.0625 do not contribute to the score.

        Returns
        -------
        JsonPropertyValueQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:json-property-value-query
        """
        return JsonPropertyValueQuery(
            property_name,
            value,
            options=options,
            weight=weight,
        )

    @staticmethod
    def json_property_word_match(
        property_names: StringInput,
        pattern: str | XqyExpression | None,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:json-property-word-match`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:json-property-word-match``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:json-property-word-match
        """
        return FunctionCall(
            "cts:json-property-word-match",
            (property_names, pattern),
            (options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def json_property_word_query(
        property_name: StringInput,
        text: StringInput,
        *,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> JsonPropertyWordQuery:
        """Build a composable ``cts:json-property-word-query`` call.

        Matches named JSON properties whose text contains the given phrase.

        Parameters
        ----------
        property_name : StringInput
            JSON property names to match; any one of them is enough.
        text : StringInput
            Words or phrases to match; any one of them is enough.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case, diacritic,
            punctuation and whitespace; term matching: "stemmed", "unstemmed",
            "wildcarded", "unwildcarded", "exact", "lang=iso639code", "synonym",
            "lexicon-expand=value", "lexicon-expansion-limit=number", "limit-check",
            "no-limit-check"; scoring: "distance-weight=number"; occurrence counts:
            "min-occurs=number", "max-occurs=number". The native reference describes
            each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted. Keep it
            between -16 and 64: weights above 64 act as 64, and weights closer to zero
            than 0.0625 do not contribute to the score.

        Returns
        -------
        JsonPropertyWordQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:json-property-word-query
        """
        return JsonPropertyWordQuery(
            property_name,
            text,
            options=options,
            weight=weight,
        )

    @staticmethod
    def json_property_words(
        property_names: StringInput,
        *,
        start: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:json-property-words`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:json-property-words``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:json-property-words
        """
        return FunctionCall(
            "cts:json-property-words",
            (property_names,),
            (start, options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def linear_model(
        values: XqyExpression | list[XqyExpression] | None,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:linear-model`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:linear-model``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:linear-model
        """
        return FunctionCall(
            "cts:linear-model",
            (values,),
            (options, query, forest_ids),
        )

    @staticmethod
    def linestring(vertices: str | XqyExpression) -> FunctionCall:
        """Build a composable ``cts:linestring`` call.

        Returns a geospatial linestring value.

        Parameters
        ----------
        vertices : str | XqyExpression
            Ordered linestring vertices, or a WKT linestring string.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:linestring``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:linestring
        """
        return FunctionCall(
            "cts:linestring",
            (vertices,),
        )

    @staticmethod
    def locks_fragment_query(query: str | XqyExpression) -> LocksFragmentQuery:
        """Build a composable ``cts:locks-fragment-query`` call.

        Matches documents whose locks fragment matches the given query.

        Parameters
        ----------
        query : str | XqyExpression
            A query to be matched against the locks fragment.

        Returns
        -------
        LocksFragmentQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:locks-fragment-query
        """
        return LocksFragmentQuery(query)

    @staticmethod
    def lsqt_query(
        temporal_collection: str | XqyExpression,
        *,
        timestamp: datetime.datetime | XqyExpression | None = None,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> LsqtQuery:
        """Build a composable ``cts:lsqt-query`` call.

        Restricts a bitemporal query to documents at or before the LSQT (or an earlier
        timestamp) so results are stable.

        Parameters
        ----------
        temporal_collection : str | XqyExpression
            The name of the temporal collection.
        timestamp : datetime.datetime | XqyExpression | None
            Upper bound for system start time; defaults to the collection's LSQT and may
            not exceed it.
        options : StringInput
            Native option strings; none by default. Options by purpose - evaluation:
            "cached", "uncached", "cached-incremental"; scoring:
            "score-function=function", "slope-factor=number". The native reference
            describes each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted. Keep it
            between -16 and 64: weights above 64 act as 64, and weights closer to zero
            than 0.0625 do not contribute to the score.

        Returns
        -------
        LsqtQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:lsqt-query
        """
        return LsqtQuery(
            temporal_collection,
            timestamp=timestamp,
            options=options,
            weight=weight,
        )

    @staticmethod
    def match_regions(
        range_indexes: XqyExpression | list[XqyExpression] | None,
        operation: str | XqyExpression,
        regions: XqyExpression | list[XqyExpression] | None,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:match-regions`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:match-regions``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:match-regions
        """
        return FunctionCall(
            "cts:match-regions",
            (range_indexes, operation, regions),
            (options, query, forest_ids),
        )

    @staticmethod
    def max(
        range_index: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:max`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:max``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:max
        """
        return FunctionCall(
            "cts:max",
            (range_index,),
            (options, query, forest_ids),
        )

    @staticmethod
    def median(
        arg: FloatInput,
    ) -> FunctionCall:
        """Build a composable ``cts:median`` call.

        Returns a frequency-weighted median of a sequence.

        Parameters
        ----------
        arg : FloatInput
            Values to evaluate, normally obtained from a lexicon lookup.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:median``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:median
        """
        return FunctionCall(
            "cts:median",
            (arg,),
        )

    @staticmethod
    def min(
        range_index: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:min`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:min``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:min
        """
        return FunctionCall(
            "cts:min",
            (range_index,),
            (options, query, forest_ids),
        )

    @staticmethod
    def near_query(
        queries: StringInput,
        *,
        distance: float | XqyExpression | None = None,
        options: StringInput = None,
        distance_weight: float | XqyExpression | None = None,
    ) -> NearQuery:
        """Build a composable ``cts:near-query`` call.

        Matches when every sub-query matches and the matches lie within the given word
        distance.

        Parameters
        ----------
        queries : StringInput
            A sequence of queries to match.
        distance : float | XqyExpression | None
            Largest word distance allowed between matches; 0 requires overlap, negatives
            count as 0, and the default is 10.
        options : StringInput
            Native option strings; none by default. Recognized options: "ordered",
            "unordered", "minimum-distance". The native reference describes each option.
        distance_weight : float | XqyExpression | None
            How much proximity counts in relevance compared to term matches; 1.0 by
            default; keep it between -16 and 64 (higher values act as 64), and values
            closer to zero than 0.0625 are ignored. Needs the word positions index.

        Returns
        -------
        NearQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:near-query
        """
        return NearQuery(
            queries,
            distance=distance,
            options=options,
            distance_weight=distance_weight,
        )

    @staticmethod
    def not_in_query(
        positive_query: str | XqyExpression,
        negative_query: str | XqyExpression,
    ) -> NotInQuery:
        """Build a composable ``cts:not-in-query`` call.

        Matches the positive query except where its matches overlap matches of the
        negative query.

        Parameters
        ----------
        positive_query : str | XqyExpression
            A positive query, specifying the search results filtered in.
        negative_query : str | XqyExpression
            A negative query, specifying the search results to filter out.

        Returns
        -------
        NotInQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:not-in-query
        """
        return NotInQuery(positive_query, negative_query)

    @staticmethod
    def not_query(query: str | XqyExpression) -> NotQuery:
        """Build a composable ``cts:not-query`` call.

        Matches everything the sub-query does not match.

        Parameters
        ----------
        query : str | XqyExpression
            A negative query, specifying the search results to filter out.

        Returns
        -------
        NotQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:not-query
        """
        return NotQuery(query)

    @staticmethod
    def or_query(
        queries: StringInput,
        *,
        options: StringInput = None,
    ) -> OrQuery:
        """Build a composable ``cts:or-query`` call.

        Matches what any of the sub-queries matches.

        Parameters
        ----------
        queries : StringInput
            A sequence of sub-queries.
        options : StringInput
            Native option strings; none by default. "synonym" scores all sub-query terms
            as one term.

        Returns
        -------
        OrQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:or-query
        """
        return OrQuery(queries, options=options)

    @staticmethod
    def parse(
        query: str | XqyExpression,
        *,
        bindings: NodeInput = None,
    ) -> RuntimeQuery:
        """Build a composable ``cts:parse`` call.

        Parses search text into a query.

        Parameters
        ----------
        query : str | XqyExpression
            Search text in the cts:parse grammar.
        bindings : NodeInput
            Map from tag name (the ``x`` in ``x:y``; an empty key covers untagged words)
            to what the tag means: a lexicon reference (the operator picks a word, value
            or range query on that index), a function building the query from operator,
            values and options, or a field name string.

        Returns
        -------
        RuntimeQuery
            Composable query requiring server evaluation before serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:parse
        """
        return RuntimeQuery(
            FunctionCall("cts:parse", (query,), (bindings,)),
        )

    @staticmethod
    def part_of_speech(token: XqyExpression) -> FunctionCall:
        """Build a composable ``cts:part-of-speech`` call.

        Returns the part of speech for a cts:token, if any.

        Parameters
        ----------
        token : XqyExpression
            A token, as returned from cts:tokenize .

        Returns
        -------
        FunctionCall
            Composable call to ``cts:part-of-speech``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:part-of-speech
        """
        return FunctionCall(
            "cts:part-of-speech",
            (token,),
        )

    @staticmethod
    def path_geospatial_query(
        path_expression: StringInput,
        regions: XqyExpression | list[XqyExpression] | None,
        *,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> PathGeospatialQuery:
        """Build a composable ``cts:path-geospatial-query`` call.

        Matches nodes addressed by a path whose content is a point that falls inside, or
        equals, any of the given regions.

        Parameters
        ----------
        path_expression : StringInput
            Path expressions to match; any one of them is enough.
        regions : XqyExpression | list[XqyExpression] | None
            Boxes, circles, polygons or points to test against; matching any one region
            is enough.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "coordinate-system=string", "precision=value"; distance units:
            "units=value"; point format: "type=long-lat-point", "type=point"; geometry
            boundaries: "boundaries-included", "boundaries-excluded" and
            "boundaries-<part>-excluded" for latitude, longitude, south, west, north,
            east, circle and endpoints; evaluation: "cached", "uncached"; scoring:
            "score-function=function", "slope-factor=number"; term matching: "synonym".
            The native reference describes each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted.

        Returns
        -------
        PathGeospatialQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:path-geospatial-query
        """
        return PathGeospatialQuery(
            path_expression,
            regions,
            options=options,
            weight=weight,
        )

    @staticmethod
    def path_range_query(
        path_expression: StringInput,
        operator: str | XqyExpression,
        value: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None,
        *,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> PathRangeQuery:
        """Build a composable ``cts:path-range-query`` call.

        Matches documents whose path-indexed content compares to the given value(s) with
        the chosen operator.

        Parameters
        ----------
        path_expression : StringInput
            XPath expressions that identify the content to match; any one of them is
            enough.
        operator : str | XqyExpression
            Comparison operator. Accepted operators: "<", "<=", ">", ">=", "=", "!=".
            The native reference defines each comparison.
        value : AtomicInput
            Values compared with the path-addressed content; any one is enough. Their
            type must match the range index.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "collation=URI"; evaluation: "cached", "uncached",
            "cached-incremental"; occurrence counts: "min-occurs=number",
            "max-occurs=number"; scoring: "score-function=function",
            "slope-factor=number"; term matching: "synonym". The native reference
            describes each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted.

        Returns
        -------
        PathRangeQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:path-range-query
        """
        return PathRangeQuery(
            path_expression,
            operator,
            value,
            options=options,
            weight=weight,
        )

    @staticmethod
    def path_reference(
        path_expression: str | XqyExpression,
        *,
        options: StringInput = None,
        namespaces: XqyExpression | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:path-reference`` call.

        References the path value lexicon, e.g. as an input to ``cts:value-tuples``.

        Parameters
        ----------
        path_expression : str | XqyExpression
            A path range index expression.
        options : StringInput
            Native option strings; none by default. Options by purpose - index
            selection: "type=type", "collation=URI", "nullable",
            "coordinate-system=name", "precision=value"; evaluation: "unchecked". The
            native reference describes each option.
        namespaces : XqyExpression | None
            Map from namespace prefix to namespace URI, added to the in-scope bindings
            used for the path.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:path-reference``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:path-reference
        """
        namespaces = namespace_map(namespaces)
        return FunctionCall(
            "cts:path-reference",
            (path_expression,),
            (options, namespaces),
        )

    @staticmethod
    def percent_rank(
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
    ) -> FunctionCall:
        """Build a composable ``cts:percent-rank`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:percent-rank``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:percent-rank
        """
        return FunctionCall(
            "cts:percent-rank",
            (arg, value),
            (options,),
        )

    @staticmethod
    def percentile(
        arg: FloatInput,
        p: FloatInput,
    ) -> FunctionCall:
        """Build a composable ``cts:percentile`` call.

        Computes the value at each requested percentage of the data set.

        Parameters
        ----------
        arg : FloatInput
            Values to evaluate, normally obtained from a lexicon lookup.
        p : FloatInput
            The sequence of percentage(s).

        Returns
        -------
        FunctionCall
            Composable call to ``cts:percentile``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:percentile
        """
        return FunctionCall(
            "cts:percentile",
            (arg, p),
        )

    @staticmethod
    def period(
        start: datetime.datetime | XqyExpression,
        end: datetime.datetime | XqyExpression,
    ) -> Period:
        """Build a composable ``cts:period`` call.

        Builds a period value for period range or comparison queries.

        Parameters
        ----------
        start : datetime.datetime | XqyExpression
            The dateTime value indicating start of the period.
        end : datetime.datetime | XqyExpression
            The dateTime value indicating end of the period.

        Returns
        -------
        Period
            Native period that compiles and serializes locally.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:period
        """
        return Period(start, end)

    @staticmethod
    def period_compare(
        period_1: XqyExpression,
        operator: str | XqyExpression,
        period_2: XqyExpression,
    ) -> FunctionCall:
        """Build a composable ``cts:period-compare`` call.

        Compares two periods using the specified comparison operator.

        Parameters
        ----------
        period_1 : XqyExpression
            The first period to compare.
        operator : str | XqyExpression
            A comparison operator.
        period_2 : XqyExpression
            The second period to compare against the first.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:period-compare``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:period-compare
        """
        return FunctionCall(
            "cts:period-compare",
            (period_1, operator, period_2),
        )

    @staticmethod
    def period_compare_query(
        axis_1: str | XqyExpression,
        operator: str | XqyExpression,
        axis_2: str | XqyExpression,
        *,
        options: StringInput = None,
    ) -> PeriodCompareQuery:
        """Build a composable ``cts:period-compare-query`` call.

        Matches documents whose two period axes relate as requested.

        Parameters
        ----------
        axis_1 : str | XqyExpression
            Name of the first axis to compare.
        operator : str | XqyExpression
            Comparison operator. Accepted operators: "aln_equals", "aln_contains",
            "aln_contained_by", "aln_meets", "aln_met_by", "aln_before", "aln_after",
            "aln_starts", "aln_started_by", "aln_finishes", "aln_finished_by",
            "aln_overlaps", "aln_overlapped_by", "iso_contains", "iso_overlaps",
            "iso_succeeds", "iso_precedes", "iso_imm_succeeds", "iso_imm_precedes". The
            native reference defines each comparison.
        axis_2 : str | XqyExpression
            Name of the second axis to compare.
        options : StringInput
            Native option strings; none by default. Recognized options: "cached",
            "uncached". The native reference describes each option.

        Returns
        -------
        PeriodCompareQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:period-compare-query
        """
        return PeriodCompareQuery(
            axis_1,
            operator,
            axis_2,
            options=options,
        )

    @staticmethod
    def period_range_query(
        axis_name: StringInput,
        operator: str | XqyExpression,
        *,
        period: XqyExpression | list[XqyExpression] | None = None,
        options: StringInput = None,
    ) -> PeriodRangeQuery:
        """Build a composable ``cts:period-range-query`` call.

        Matches documents whose period on the named axis relates to the given period as
        requested.

        Parameters
        ----------
        axis_name : StringInput
            Axis names to match; any one of them is enough.
        operator : str | XqyExpression
            Comparison operator. Accepted operators: "aln_equals", "aln_contains",
            "aln_contained_by", "aln_meets", "aln_met_by", "aln_before", "aln_after",
            "aln_starts", "aln_started_by", "aln_finishes", "aln_finished_by",
            "aln_overlaps", "aln_overlapped_by", "iso_contains", "iso_overlaps",
            "iso_succeeds", "iso_precedes", "iso_imm_succeeds", "iso_imm_precedes". The
            native reference defines each comparison.
        period : XqyExpression | list[XqyExpression] | None
            Periods to compare against; any one is enough.
        options : StringInput
            Native option strings; none by default. Options by purpose - evaluation:
            "cached", "uncached"; occurrence counts: "min-occurs=number",
            "max-occurs=number"; scoring: "score-function=function",
            "slope-factor=number". The native reference describes each option.

        Returns
        -------
        PeriodRangeQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:period-range-query
        """
        return PeriodRangeQuery(
            axis_name,
            operator,
            period=period,
            options=options,
        )

    @staticmethod
    def point(
        latitude_or_wkt: float | str | XqyExpression,
        longitude: float | XqyExpression | None = None,
    ) -> Point:
        """Build a composable ``cts:point`` call.

        Returns a point value.

        Parameters
        ----------
        latitude_or_wkt : float | str | XqyExpression
            Latitude, or a WKT point string.
        longitude : float | XqyExpression | None
            Longitude; omit when ``latitude_or_wkt`` is WKT.

        Returns
        -------
        Point
            Native point that compiles and serializes locally.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:point
        """
        return Point(latitude_or_wkt, longitude)

    @staticmethod
    def polygon(vertices: str | XqyExpression) -> Polygon:
        """Build a composable ``cts:polygon`` call.

        Returns a geospatial polygon value.

        Parameters
        ----------
        vertices : str | XqyExpression
            Ordered polygon vertices (at least three, first equal to last, no edge
            spanning over 180 degrees, not enclosing both poles), or a WKT polygon
            string.

        Returns
        -------
        Polygon
            Native polygon that compiles and serializes locally.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:polygon
        """
        return Polygon(vertices)

    @staticmethod
    def properties_fragment_query(
        query: str | XqyExpression,
    ) -> PropertiesFragmentQuery:
        """Build a composable ``cts:properties-fragment-query`` call.

        Matches documents whose properties fragment matches the given query.

        Parameters
        ----------
        query : str | XqyExpression
            A query to be matched against the properties fragment.

        Returns
        -------
        PropertiesFragmentQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:properties-fragment-query
        """
        return PropertiesFragmentQuery(query)

    @staticmethod
    def quality(*, node: NodeInput = None) -> FunctionCall:
        """Build a composable ``cts:quality`` call.

        Gives the quality of the given node, defaulting to the context node.

        Parameters
        ----------
        node : NodeInput
            Node to evaluate, usually a ``cts:search`` result item.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:quality``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:quality
        """
        return FunctionCall(
            "cts:quality",
            (),
            (node,),
        )

    @staticmethod
    def quality_order(
        *,
        options: StringInput = None,
    ) -> FunctionCall:
        """Build a composable ``cts:quality-order`` call.

        Builds an ordering clause that sorts ``cts:search`` results by quality.

        Parameters
        ----------
        options : StringInput
            Native option strings. Recognized options: "descending", "ascending". The
            native reference describes each option.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:quality-order``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:quality-order
        """
        return FunctionCall(
            "cts:quality-order",
            (),
            (options,),
        )

    @staticmethod
    def query(query: NodeInput) -> RuntimeQuery:
        """Build a composable ``cts:query`` call.

        Creates a query.

        Parameters
        ----------
        query : NodeInput
            A query.

        Returns
        -------
        RuntimeQuery
            Composable query requiring server evaluation before serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:query
        """
        return RuntimeQuery(
            FunctionCall("cts:query", (query,)),
        )

    @staticmethod
    def range_query(
        index: XqyExpression | list[XqyExpression] | None,
        operator: str | XqyExpression,
        value: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None,
        *,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> RangeQuery:
        """Build a composable ``cts:range-query`` call.

        Matches nodes of the referenced range index whose values compare to the given
        value(s).

        Parameters
        ----------
        index : XqyExpression | list[XqyExpression] | None
            Range index references; a match on any one is enough.
        operator : str | XqyExpression
            Comparison operator. Accepted operators: "<", "<=", ">", ">=", "=", "!=".
            The native reference defines each comparison.
        value : AtomicInput
            Values to compare; any one of them is enough.
        options : StringInput
            Native option strings; none by default. Options by purpose - evaluation:
            "cached", "uncached"; occurrence counts: "min-occurs=number",
            "max-occurs=number"; scoring: "score-function=function",
            "slope-factor=number"; term matching: "synonym". The native reference
            describes each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted.

        Returns
        -------
        RangeQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:range-query
        """
        return RangeQuery(
            index,
            operator,
            value,
            options=options,
            weight=weight,
        )

    @staticmethod
    def rank(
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
    ) -> FunctionCall:
        """Build a composable ``cts:rank`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:rank``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:rank
        """
        return FunctionCall(
            "cts:rank",
            (arg, value),
            (options,),
        )

    @staticmethod
    def reference_parse(reference: NodeInput) -> FunctionCall:
        """Build a composable ``cts:reference-parse`` call.

        Builds a lexicon reference from its XML or JSON serialization, e.g. for
        ``cts:value-tuples``.

        Parameters
        ----------
        reference : NodeInput
            A reference to a range index.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:reference-parse``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:reference-parse
        """
        return FunctionCall(
            "cts:reference-parse",
            (reference,),
        )

    @staticmethod
    def register(query: str | XqyExpression) -> FunctionCall:
        """Build a composable ``cts:register`` call.

        Register a query for later use.

        Parameters
        ----------
        query : str | XqyExpression
            A query to register.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:register``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:register
        """
        return FunctionCall(
            "cts:register",
            (query,),
        )

    @staticmethod
    def registered_query(
        ids: int | list[int] | XqyExpression | list[XqyExpression] | None,
        *,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> RegisteredQuery:
        """Build a composable ``cts:registered-query`` call.

        Matches fragments selected by queries registered earlier with ``cts:register``.

        Parameters
        ----------
        ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Some registered query identifiers.
        options : StringInput
            Native option strings; none by default. Recognized options: "filtered",
            "unfiltered". The native reference describes each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted. Keep it
            between -16 and 64: weights above 64 act as 64, and weights closer to zero
            than 0.0625 do not contribute to the score.

        Returns
        -------
        RegisteredQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:registered-query
        """
        return RegisteredQuery(
            ids,
            options=options,
            weight=weight,
        )

    @staticmethod
    def relevance_info(
        *,
        node: NodeInput = None,
        output_kind: str | XqyExpression | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:relevance-info`` call.

        Return the relevance score computation report for a node.

        Parameters
        ----------
        node : NodeInput
            Node to evaluate, usually a ``cts:search`` result item; defaults to the
            context node.
        output_kind : str | XqyExpression | None
            Result shape: "element" (default, XML) or "object" (map).

        Returns
        -------
        FunctionCall
            Composable call to ``cts:relevance-info``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:relevance-info
        """
        return FunctionCall(
            "cts:relevance-info",
            (),
            (node, output_kind),
        )

    @staticmethod
    def remainder(*, node: NodeInput = None) -> FunctionCall:
        """Build a composable ``cts:remainder`` call.

        Estimates how many results remain from the given node (default: context node)
        onward.

        Parameters
        ----------
        node : NodeInput
            Node to evaluate, usually a ``cts:search`` result; for the first result the
            estimate covers the whole search.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:remainder``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:remainder
        """
        return FunctionCall(
            "cts:remainder",
            (),
            (node,),
        )

    @staticmethod
    def reverse_query(
        nodes: NodeInput,
        *,
        weight: float | XqyExpression | None = None,
    ) -> ReverseQuery:
        """Build a composable ``cts:reverse-query`` call.

        Matches stored serialized queries that the given nodes would satisfy.

        Parameters
        ----------
        nodes : NodeInput
            Nodes that the matched stored queries must match.
        weight : float | XqyExpression | None
            Accepted for signature parity; reverse queries never contribute to the
            score.

        Returns
        -------
        ReverseQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:reverse-query
        """
        return ReverseQuery(
            nodes,
            weight=weight,
        )

    @staticmethod
    def score(*, node: NodeInput = None) -> FunctionCall:
        """Build a composable ``cts:score`` call.

        Gives the score of the given node, defaulting to the context node.

        Parameters
        ----------
        node : NodeInput
            Node to evaluate, usually a ``cts:search`` result item.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:score``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:score
        """
        return FunctionCall(
            "cts:score",
            (),
            (node,),
        )

    @staticmethod
    def score_order(
        *,
        options: StringInput = None,
    ) -> FunctionCall:
        """Build a composable ``cts:score-order`` call.

        Builds an ordering clause that sorts ``cts:search`` results by score.

        Parameters
        ----------
        options : StringInput
            Native option strings: "descending" or "ascending" score order.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:score-order``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:score-order
        """
        return FunctionCall(
            "cts:score-order",
            (),
            (options,),
        )

    @staticmethod
    def search(
        expression: str | XqyExpression | None = None,
        query: str | XqyExpression | None = None,
        *,
        options: StringInput = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:search`` call.

        Runs a search and returns matching nodes, by default in relevance order.

        Parameters
        ----------
        expression : str | XqyExpression | None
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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:search``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:search
        """
        return FunctionCall(
            "cts:search",
            (
                DatabaseRoot()
                if expression is None
                else as_searchable_expression(expression),
                query,
            ),
            (options, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def similar_query(
        nodes: NodeInput,
        *,
        weight: float | XqyExpression | None = None,
        options: NodeInput = None,
    ) -> SimilarQuery:
        """Build a composable ``cts:similar-query`` call.

        Returns a query matching nodes similar to the model nodes.

        Parameters
        ----------
        nodes : NodeInput
            Some model nodes.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted. Keep it
            between -16 and 64: weights above 64 act as 64, and weights closer to zero
            than 0.0625 do not contribute to the score.
        options : NodeInput
            Element in the ``cts:distinctive-terms`` namespace choosing which terms
            describe the model nodes (see ``cts:distinctive-terms``). Index settings
            disabled in the database add nothing, since only indexed terms can find
            similar documents.

        Returns
        -------
        SimilarQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:similar-query
        """
        return SimilarQuery(
            nodes,
            weight=weight,
            options=options,
        )

    @staticmethod
    def stddev(
        range_index: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:stddev`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:stddev``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:stddev
        """
        return FunctionCall(
            "cts:stddev",
            (range_index,),
            (options, query, forest_ids),
        )

    @staticmethod
    def stddev_p(
        range_index: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:stddev-p`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:stddev-p``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:stddev-p
        """
        return FunctionCall(
            "cts:stddev-p",
            (range_index,),
            (options, query, forest_ids),
        )

    @staticmethod
    def stem(
        text: str | XqyExpression,
        *,
        language: str | XqyExpression | None = None,
        part_of_speech: str | XqyExpression | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:stem`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:stem``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:stem
        """
        return FunctionCall(
            "cts:stem",
            (text,),
            (language, part_of_speech),
        )

    @staticmethod
    def sum_aggregate(
        range_index: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:sum-aggregate`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:sum-aggregate``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:sum-aggregate
        """
        return FunctionCall(
            "cts:sum-aggregate",
            (range_index,),
            (options, query, forest_ids),
        )

    @staticmethod
    def thresholds(
        computed_labels: XqyExpression | list[XqyExpression] | None,
        known_labels: XqyExpression | list[XqyExpression] | None,
        *,
        recall_weight: float | XqyExpression | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:thresholds`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:thresholds``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:thresholds
        """
        return FunctionCall(
            "cts:thresholds",
            (computed_labels, known_labels),
            (_double(recall_weight),),
        )

    @staticmethod
    def tokenize(
        text: str | XqyExpression,
        *,
        language: str | XqyExpression | None = None,
        field: str | XqyExpression | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:tokenize`` call.

        Tokenizes text into words, punctuation, and spaces.

        Parameters
        ----------
        text : str | XqyExpression
            A word or phrase to tokenize.
        language : str | XqyExpression | None
            Tokenization language; the database default when omitted.
        field : str | XqyExpression | None
            Field whose custom tokenizer overrides apply; default rules otherwise.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:tokenize``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:tokenize
        """
        return FunctionCall(
            "cts:tokenize",
            (text,),
            (language, field),
        )

    @staticmethod
    def train(
        training_nodes: NodeInput,
        labels: AtomicInput,
        *,
        options: NodeInput = None,
    ) -> FunctionCall:
        """Build a composable ``cts:train`` call.

        Trains classifiers from labeled example nodes.

        Parameters
        ----------
        training_nodes : NodeInput
            Example nodes representing class members.
        labels : AtomicInput
            Labels for the training nodes, in the same order.
        options : NodeInput
            Training settings, as a ``cts:train`` namespace element or a map (camelCase
            keys). They cover the classifier form (``weights`` or ``supports``), the
            kernel used to compare documents, per-document term limit, maximum support
            per training node, minimum term weight, solver tolerance, epsilon and
            iteration limit, class thresholds (see ``cts:thresholds``), and whether the
            database index configuration chooses the terms. Indexing options in the
            ``http://marklogic.com/xdmp/database`` namespace select the terms, as for
            ``cts:distinctive-terms``.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:train``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:train
        """
        return FunctionCall(
            "cts:train",
            (training_nodes, labels),
            (options,),
        )

    @staticmethod
    def triple_range_query(
        subject: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None,
        predicate: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None,
        object: str
        | int
        | float
        | bool
        | list[str | int | float | bool]
        | XqyExpression
        | list[XqyExpression]
        | None,
        *,
        operator: StringInput = None,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> TripleRangeQuery:
        """Build a composable ``cts:triple-range-query`` call.

        Matches triples whose index entries compare to the given subject, predicate and
        object values.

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
            One object operator or three subject/predicate/object operators.
            Includes sameTerm; empty sequences use the native default.
            MarkLogic validates these operators when the query is evaluated.
        options : StringInput
            Native option strings; none by default. Options by purpose - evaluation:
            "cached", "uncached"; scoring: "score-function=function",
            "slope-factor=number". The native reference describes each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted.

        Returns
        -------
        TripleRangeQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:triple-range-query
        """
        return TripleRangeQuery(
            subject,
            predicate,
            object,
            operator=operator,
            options=options,
            weight=weight,
        )

    @staticmethod
    def triple_value_statistics(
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
    ) -> FunctionCall:
        """Build a composable ``cts:triple-value-statistics`` call.

        Returns statistics from the triple index for the values given.

        Parameters
        ----------
        values : AtomicInput
            The values to look up.
        forest_ids : int | list[int] | XqyExpression | list[XqyExpression] | None
            Forest IDs that limit where the operation looks; empty or None means every
            forest of the database.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:triple-value-statistics``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:triple-value-statistics
        """
        return FunctionCall(
            "cts:triple-value-statistics",
            (),
            (values, forest_ids),
        )

    @staticmethod
    def triples(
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
    ) -> FunctionCall:
        """Build a composable ``cts:triples`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:triples``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:triples
        """
        return FunctionCall(
            "cts:triples",
            (),
            (subject, predicate, object, operator, options, query, forest_ids),
        )

    @staticmethod
    def true_query() -> TrueQuery:
        """Build a composable ``cts:true-query`` call.

        Returns a query that matches all fragments.

        Returns
        -------
        TrueQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:true-query
        """
        return TrueQuery()

    @staticmethod
    def unordered() -> FunctionCall:
        """Build a composable ``cts:unordered`` call.

        Specifies that results should be unordered, for use with cts:search.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:unordered``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:unordered
        """
        return FunctionCall(
            "cts:unordered",
            (),
        )

    @staticmethod
    def uri_match(
        pattern: str | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:uri-match`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:uri-match``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:uri-match
        """
        return FunctionCall(
            "cts:uri-match",
            (pattern,),
            (options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def uri_reference() -> FunctionCall:
        """Build a composable ``cts:uri-reference`` call.

        References the URI lexicon, whose values are document URIs as ``xs:string``;
        usable wherever a lexicon reference is accepted, e.g. ``cts:values``.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:uri-reference``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:uri-reference
        """
        return FunctionCall(
            "cts:uri-reference",
            (),
        )

    @staticmethod
    def uris(
        *,
        start: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:uris`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:uris``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:uris
        """
        return FunctionCall(
            "cts:uris",
            (),
            (start, options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def valid_document_patch_path(
        string: str | XqyExpression,
        *,
        map: XqyExpression | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:valid-document-patch-path`` call.

        Checks whether a path is usable in a document patch, resolving prefixes
        from the optional namespace map.

        Parameters
        ----------
        string : str | XqyExpression
            The path to be tested as a string.
        map : XqyExpression | None
            Map from namespace prefix to namespace URI, added to the in-scope bindings
            used for the path.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:valid-document-patch-path``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:valid-document-patch-path
        """
        return FunctionCall(
            "cts:valid-document-patch-path",
            (string,),
            (map,),
        )

    @staticmethod
    def valid_extract_path(
        string: str | XqyExpression,
        *,
        map: XqyExpression | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:valid-extract-path`` call.

        Checks whether a path is usable for extracting document data, resolving
        prefixes from the optional namespace map.

        Parameters
        ----------
        string : str | XqyExpression
            The path to be tested as a string.
        map : XqyExpression | None
            Map from namespace prefix to namespace URI, added to the in-scope bindings
            used for the path.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:valid-extract-path``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:valid-extract-path
        """
        return FunctionCall(
            "cts:valid-extract-path",
            (string,),
            (map,),
        )

    @staticmethod
    def valid_index_path(
        string: str | XqyExpression,
        ignorens: bool | XqyExpression,
    ) -> FunctionCall:
        """Build a composable ``cts:valid-index-path`` call.

        Checks whether a path is valid for a path index, resolving prefixes from the
        server environment.

        Parameters
        ----------
        string : str | XqyExpression
            The path to be tested as a string.
        ignorens : bool | XqyExpression
            Ignore namespace prefix binding errors.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:valid-index-path``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:valid-index-path
        """
        return FunctionCall(
            "cts:valid-index-path",
            (string, ignorens),
        )

    @staticmethod
    def valid_optic_path(
        string: str | XqyExpression,
        *,
        map: XqyExpression | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:valid-optic-path`` call.

        Checks whether a path is usable in an Optic expression, resolving prefixes
        from the optional namespace map.

        Parameters
        ----------
        string : str | XqyExpression
            The path to be tested as a string.
        map : XqyExpression | None
            Map from namespace prefix to namespace URI, added to the in-scope bindings
            used for the path.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:valid-optic-path``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:valid-optic-path
        """
        return FunctionCall(
            "cts:valid-optic-path",
            (string,),
            (map,),
        )

    @staticmethod
    def valid_tde_context(
        string: str | XqyExpression,
        *,
        map: XqyExpression | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:valid-tde-context`` call.

        Checks whether a path is usable as a TDE template context, resolving
        prefixes from the optional namespace map.

        Parameters
        ----------
        string : str | XqyExpression
            The path to be tested as a string.
        map : XqyExpression | None
            Map from namespace prefix to namespace URI, added to the in-scope bindings
            used for the path.

        Returns
        -------
        FunctionCall
            Composable call to ``cts:valid-tde-context``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:valid-tde-context
        """
        return FunctionCall(
            "cts:valid-tde-context",
            (string,),
            (map,),
        )

    @staticmethod
    def value_co_occurrences(
        range_index_1: XqyExpression,
        range_index_2: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:value-co-occurrences`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:value-co-occurrences``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:value-co-occurrences
        """
        return FunctionCall(
            "cts:value-co-occurrences",
            (range_index_1, range_index_2),
            (options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def value_match(
        range_indexes: XqyExpression | list[XqyExpression] | None,
        pattern: str | int | float | bool | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:value-match`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:value-match``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:value-match
        """
        return FunctionCall(
            "cts:value-match",
            (range_indexes, pattern),
            (options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def value_ranges(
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
    ) -> FunctionCall:
        """Build a composable ``cts:value-ranges`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:value-ranges``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:value-ranges
        """
        return FunctionCall(
            "cts:value-ranges",
            (range_indexes,),
            (bounds, options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def value_tuples(
        range_indexes: XqyExpression | list[XqyExpression] | None,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:value-tuples`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:value-tuples``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:value-tuples
        """
        return FunctionCall(
            "cts:value-tuples",
            (range_indexes,),
            (options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def values(
        range_indexes: XqyExpression | list[XqyExpression] | None,
        *,
        start: str | int | float | bool | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:values`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:values``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:values
        """
        return FunctionCall(
            "cts:values",
            (range_indexes,),
            (start, options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def variance(
        range_index: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:variance`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:variance``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:variance
        """
        return FunctionCall(
            "cts:variance",
            (range_index,),
            (options, query, forest_ids),
        )

    @staticmethod
    def variance_p(
        range_index: XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:variance-p`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:variance-p``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:variance-p
        """
        return FunctionCall(
            "cts:variance-p",
            (range_index,),
            (options, query, forest_ids),
        )

    @staticmethod
    def walk(
        node: NodeInput,
        query: str | XqyExpression,
        expr: XqyExpression | list[XqyExpression] | None,
    ) -> FunctionCall:
        """Build a composable ``cts:walk`` call.

        Visits each text match of a query in a node and evaluates an expression for it.

        Parameters
        ----------
        node : NodeInput
            Document or element node to process (text nodes are not accepted).
        query : str | XqyExpression
            Query whose text matches are processed; a plain string acts as a word query.
        expr : XqyExpression | list[XqyExpression] | None
            Expression evaluated per text match; it can refer to the ``$cts:*`` match
            variables (text, node, queries, start, action).

        Returns
        -------
        FunctionCall
            Composable call to ``cts:walk``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:walk
        """
        return FunctionCall(
            "cts:walk",
            (node, query, expr),
        )

    @staticmethod
    def word_match(
        pattern: str | XqyExpression,
        *,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:word-match`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:word-match``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:word-match
        """
        return FunctionCall(
            "cts:word-match",
            (pattern,),
            (options, query, _double(quality_weight), forest_ids),
        )

    @staticmethod
    def word_query(
        text: StringInput,
        *,
        options: StringInput = None,
        weight: float | XqyExpression | None = None,
    ) -> WordQuery:
        """Build a composable ``cts:word-query`` call.

        Matches text that contains the given words or phrase.

        Parameters
        ----------
        text : StringInput
            Words or phrases to match; any one of them is enough.
        options : StringInput
            Native option strings; none by default. Options by purpose - matching
            sensitivity: "<kind>-sensitive" or "<kind>-insensitive" for case, diacritic,
            punctuation and whitespace; term matching: "stemmed", "unstemmed",
            "wildcarded", "unwildcarded", "exact", "lang=iso639code", "synonym",
            "lexicon-expand=value", "lexicon-expansion-limit=number", "limit-check",
            "no-limit-check"; scoring: "distance-weight=number"; occurrence counts:
            "min-occurs=number", "max-occurs=number". The native reference describes
            each option.
        weight : float | XqyExpression | None
            Relevance weight of this query; the server uses 1.0 when omitted. Keep it
            between -16 and 64: weights above 64 act as 64, and weights closer to zero
            than 0.0625 do not contribute to the score.

        Returns
        -------
        WordQuery
            Compilable query with independent native JSON and XML serialization.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:word-query
        """
        return WordQuery(text, options=options, weight=weight)

    @staticmethod
    def words(
        *,
        start: str | XqyExpression | None = None,
        options: StringInput = None,
        query: str | XqyExpression | None = None,
        quality_weight: float | XqyExpression | None = None,
        forest_ids: int | list[int] | XqyExpression | list[XqyExpression] | None = None,
    ) -> FunctionCall:
        """Build a composable ``cts:words`` call.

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

        Returns
        -------
        FunctionCall
            Composable call to ``cts:words``.

        Notes
        -----
        Native reference: https://docs.marklogic.com/cts:words
        """
        return FunctionCall(
            "cts:words",
            (),
            (start, options, query, _double(quality_weight), forest_ids),
        )
