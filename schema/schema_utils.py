# schema/schema_utils.py
import re
from copy import deepcopy
from core.config import (
    MEASURE_KEYWORDS,
    DATE_COLUMN_KEYWORDS,
    LIMIT_PATTERNS,
    RELATIONSHIP_SUFFIXES,
    RELATIONSHIP_HINTS,
    DISPLAY_SUFFIXES
)
from core.column_aliases import get_measure_column_candidates
#-------------------------------------------------------
def build_database_schema_registry(schema):

    tables = schema.get("tables", {})
    column_metadata = schema.get("column_metadata", {})
    indexes = schema.get("indexes", {})

    registry = {
        "tables": {}
    }

    for table_name, columns in tables.items():

        table_columns = {}
        table_metadata = column_metadata.get(
            table_name,
            {}
        )

        for column_name in columns:

            metadata = table_metadata.get(
                column_name,
                {}
            )

            table_columns[column_name] = {
                "column_name": column_name,
                "table_name": table_name,
                "metadata": deepcopy(metadata)
            }

        registry["tables"][table_name] = {
            "columns": table_columns,
            "indexes": deepcopy(
                indexes.get(table_name, [])
            )
        }

    return registry

def extract_all_columns(schema):

    all_columns = []

    for table, cols in schema["tables"].items():
        all_columns.extend(cols)

    return list(set(all_columns))
#-------------------------------------------------------
def get_column_owner(column,schema):

    for table, cols in schema["tables"].items():
        if column in cols:
            return table

    return None
#------------------------------------------------
def get_columns_for_tables(
    schema,
    required_tables
):

    columns = []

    for table in required_tables:

        if table in schema["tables"]:

            columns.extend(
                schema["tables"][table]
            )

    return list(
        dict.fromkeys(columns)
    )
#-----------------------------------------------------------
def build_aggregation_alias(
    function_name,
    measure,
    query_plan=None
):
    count_target = None

    if not function_name:
        return measure

    if (
        function_name.upper() == "COUNT"
        and query_plan is not None
    ):
        count_target = query_plan.get("count_target")

    if count_target:

        if count_target["type"] == "rows":

            return "row_count"

        if count_target["type"] == "distinct":

            root = (
                count_target["column"]
                .replace("_id", "")
            )

            return f"{root}_count"

    if not function_name:
        return measure

    match function_name.upper():

        case "SUM":
            prefix = "total"

        case "AVG":
            prefix = "average"

        case "MAX":
            prefix = "maximum"

        case "MIN":
            prefix = "minimum"

        case "COUNT":
            prefix = "count"

        case _:
            prefix = function_name.lower()

    return f"{prefix}_{measure}"
#-----------------------------------------------------------
# Relationship Intelligence Helpers
#-----------------------------------------------------------
def is_relationship_column(column):

    column = column.lower()

    return any(
        column.endswith(suffix)
        for suffix in RELATIONSHIP_SUFFIXES
    )
#-----------------------------------------------------------
def strip_relationship_suffix(
    column
):

    column = column.lower()

    for suffix in RELATIONSHIP_SUFFIXES:

        if column.endswith(suffix):

            return column[:-len(suffix)]

    return column
#-----------------------------------------------------------
def extract_relationship_columns(
    all_columns
):

    relationship_columns = []

    for col in all_columns:

        if is_relationship_column(col):
            relationship_columns.append(col)

    return relationship_columns
#--------------------------------------------------
def extract_id_columns(
    all_columns
):

    return extract_relationship_columns(
        all_columns
    )
#--------------------------------------------------
def is_display_column(column):

    column = column.lower()

    return any(
        column.endswith(suffix)
        for suffix in DISPLAY_SUFFIXES
    )
#--------------------------------------------------
def strip_display_suffix(column):

    column = column.lower()

    for suffix in DISPLAY_SUFFIXES:

        if column.endswith(suffix):

            return column[:-len(suffix)]

    return column
#--------------------------------------------------

def extract_display_columns(
    all_columns
):

    return [
        col
        for col in all_columns
        if is_display_column(col)
    ]

#--------------------------------------------------
def build_semantic_targets(domain_config):

    if not domain_config:
        return {}

    targets = domain_config.get(
        "semantic_entities"
    )

    if not isinstance(targets, dict):
        return {}

    return targets.copy()
#--------------------------------------------------
def build_display_targets(domain_config):

    if not domain_config:
        return {}

    targets = domain_config.get(
        "display_entities"
    )

    if not isinstance(targets, dict):
        return {}

    return targets.copy()
#--------------------------------------------------
def build_alias_map(required_tables):

    alias_map = {}

    used_aliases = set()

    for table in required_tables:

        # -------------------------
        # DEFAULT ALIAS
        # -------------------------

        parts = table.split("_")

        alias = "".join(
            part[0]
            for part in parts
        ).lower()

        # -------------------------
        # HANDLE DUPLICATES
        # -------------------------

        counter = 1

        original = alias

        while alias in used_aliases:

            alias = f"{original}{counter}"

            counter += 1

        alias_map[table] = alias

        used_aliases.add(alias)

    return alias_map
#-------------------------------------------

def extract_measure_columns(
    columns,
    domain_config=None,
    domain_name=None,
):
    """
    Extract measures from the active schema using domain
    configuration, centralized column candidates, and the
    existing generic keyword fallback.
    """

    schema_columns = {
        column.casefold(): column
        for column in columns
    }

    configured_measure_columns = set()

    if domain_config:
        configured_measures = domain_config.get(
            "measures",
            {},
        )

        for measure_name, configured_column in (
            configured_measures.items()
        ):
            candidates = get_measure_column_candidates(
                domain_name=domain_name,
                measure_name=measure_name,
                configured_column=configured_column,
            )

            for candidate in candidates:
                actual_column = schema_columns.get(
                    candidate.casefold()
                )

                if actual_column is not None:
                    configured_measure_columns.add(
                        actual_column.casefold()
                    )
                    break

    return [
        column
        for column in columns
        if (
            column.casefold() in configured_measure_columns
            or any(
                keyword.casefold() in column.casefold()
                for keyword in MEASURE_KEYWORDS
            )
        )
    ]


def resolve_measure_column(
    measure_name,
    columns,
    domain_config=None,
    domain_name=None,
):
    """
    Resolve a business measure to an actual column
    present in the active schema.
    """

    if not measure_name:
        return None

    configured_measures = (
        domain_config.get("measures", {})
        if domain_config
        else {}
    )

    configured_column = configured_measures.get(
        measure_name
    )

    candidates = get_measure_column_candidates(
        domain_name=domain_name,
        measure_name=measure_name,
        configured_column=configured_column,
    )

    # Preserve the actual column spelling from the schema.
    schema_columns = {
        column.casefold(): column
        for column in columns
    }

    for candidate in candidates:
        actual_column = schema_columns.get(
            candidate.casefold()
        )

        if actual_column is not None:
            return actual_column

    return None

#------------------------------------------------
def extract_date_columns(columns):

    return [
        col
        for col in columns
        if any(
            keyword in col.lower()
            for keyword in DATE_COLUMN_KEYWORDS
        )
    ]

def extract_date_columns_from_registry(
    database_schema_registry,
    required_tables
):

    date_columns = []

    if not isinstance(database_schema_registry, dict):
        return date_columns

    tables = database_schema_registry.get("tables", {})

    if not isinstance(tables, dict):
        return date_columns

    temporal_types = {
        "DATE",
        "DATETIME",
        "TIMESTAMP",
    }

    for table_name in required_tables:

        table_info = tables.get(table_name, {})

        if not isinstance(table_info, dict):
            continue

        columns = table_info.get("columns", {})

        if not isinstance(columns, dict):
            continue

        for column_name, column_info in columns.items():

            metadata = (
                column_info.get("metadata", {})
                if isinstance(column_info, dict)
                else {}
            )

            data_type = metadata.get("data_type")

            # Prefer actual database metadata.
            if isinstance(data_type, str) and data_type.strip():

                normalized_type = (
                    data_type.strip().upper().split()[0]
                )

                if normalized_type in temporal_types:
                    date_columns.append(column_name)

                continue

            # Legacy fallback when data type is unknown.
            if extract_date_columns([column_name]):
                date_columns.append(column_name)

    return list(dict.fromkeys(date_columns))

def build_column_registry(
    schema,
    required_tables,
    alias_map
):

    column_registry = {}

    tables = schema.get("tables", {})

    for table in required_tables:

        table_columns = tables.get(table, [])

        table_alias = alias_map.get(table)

        column_registry[table] = {}

        for column in table_columns:

            column_registry[table][column] = {

                "column_name": column,

                "table_name": table,

                "table_alias": table_alias,

                "metadata": {}
            }

    return column_registry
# ======================================================
# MEASURE AGGREGATION TYPE VALIDATION
# ======================================================

NUMERIC_DATA_TYPES = {
    "SMALLINT",
    "INTEGER",
    "INT",
    "INT8",
    "BIGINT",
    "SERIAL",
    "SERIAL8",
    "BIGSERIAL",
    "DEC",
    "DECIMAL",
    "NUMERIC",
    "MONEY",
    "SMALLFLOAT",
    "FLOAT",
    "REAL",
    "DOUBLE PRECISION",
}

UNSUPPORTED_AGGREGATE_DATA_TYPES = {
    "TEXT",
    "BYTE",
    "BLOB",
    "CLOB",
    "LIST",
    "MULTISET",
    "SET",
    "ROW",
    "COLLECTION",
    "OPAQUE",
}

SUPPORTED_AGGREGATIONS = {
    "SUM",
    "AVG",
    "COUNT",
    "MIN",
    "MAX",
}


def validate_measure_aggregation(
    measure_column,
    aggregation_function,
    database_schema_registry,
    required_tables,
):
    """
    Validate a measure column against an Informix
    aggregation function using database metadata.

    UNKNOWN_METADATA is allowed for backward compatibility.
    Known incompatible data types are rejected.
    """

    aggregation = (
        aggregation_function.strip().upper()
        if isinstance(aggregation_function, str)
        else None
    )

    def result(
        status,
        is_valid,
        table_name=None,
        column_name=None,
        data_type=None,
        reason=None,
        metadata_available=False,
    ):
        return {
            "status": status,
            "is_valid": is_valid,
            "column_name": column_name,
            "table_name": table_name,
            "data_type": data_type,
            "aggregation_function": aggregation,
            "metadata_available": metadata_available,
            "reason": reason,
        }

    # No aggregation means no type validation is required.

    if not aggregation:
        return result(
            "NOT_APPLICABLE",
            True,
            column_name=measure_column,
            reason="NO_AGGREGATION_REQUESTED",
        )

    if aggregation not in SUPPORTED_AGGREGATIONS:
        return result(
            "UNSUPPORTED_AGGREGATION",
            False,
            column_name=measure_column,
            reason="AGGREGATION_NOT_SUPPORTED",
        )

    if not measure_column:
        return result(
            "COLUMN_NOT_FOUND",
            False,
            reason="EMPTY_MEASURE_COLUMN",
        )

    registry_tables = (
        database_schema_registry.get("tables", {})
        if isinstance(database_schema_registry, dict)
        else {}
    )

    if not isinstance(registry_tables, dict):
        registry_tables = {}

    # --------------------------------------------------
    # RESOLVE COLUMN OWNER
    # --------------------------------------------------

    matches = []

    requested_column = str(measure_column).casefold()

    for table_name in required_tables or []:

        table_info = registry_tables.get(table_name, {})

        if not isinstance(table_info, dict):
            continue

        table_columns = table_info.get("columns", {})

        if not isinstance(table_columns, dict):
            continue

        for registry_column_name, column_info in table_columns.items():

            if not isinstance(column_info, dict):
                continue

            actual_column_name = column_info.get(
                "column_name",
                registry_column_name,
            )

            if (
                isinstance(actual_column_name, str)
                and actual_column_name.casefold() == requested_column
            ):
                matches.append({
                    "table_name": table_name,
                    "column_name": actual_column_name,
                    "metadata": column_info.get("metadata", {}),
                })

    if not matches:
        return result(
            "COLUMN_NOT_FOUND",
            False,
            column_name=measure_column,
            reason="MEASURE_COLUMN_NOT_FOUND",
        )

    # Never silently select the first owner.

    if len(matches) > 1:
        return result(
            "AMBIGUOUS_COLUMN",
            False,
            column_name=measure_column,
            reason="MEASURE_COLUMN_HAS_MULTIPLE_OWNERS",
        )

    match = matches[0]

    table_name = match["table_name"]
    column_name = match["column_name"]
    metadata = match["metadata"]

    if not isinstance(metadata, dict):
        metadata = {}

    data_type = metadata.get("data_type")

    # --------------------------------------------------
    # UNKNOWN METADATA
    # --------------------------------------------------

    if not isinstance(data_type, str) or not data_type.strip():

        return result(
            "UNKNOWN_METADATA",
            True,
            table_name=table_name,
            column_name=column_name,
            reason="DATA_TYPE_NOT_AVAILABLE",
        )

    normalized_type = data_type.strip().upper()

    # Remove optional type parameters.
    base_type = re.sub(
        r"\s*\(.*$",
        "",
        normalized_type,
    ).strip()

    first_type_token = base_type.split()[0]

    # INTERVAL may include qualifiers such as
    # DAY TO SECOND or YEAR TO MONTH.

    is_interval = first_type_token == "INTERVAL"

    # --------------------------------------------------
    # UNSUPPORTED AGGREGATE TYPES
    # --------------------------------------------------

    if first_type_token in UNSUPPORTED_AGGREGATE_DATA_TYPES:

        return result(
            "INCOMPATIBLE_TYPE",
            False,
            table_name=table_name,
            column_name=column_name,
            data_type=data_type,
            reason="DATA_TYPE_NOT_SUPPORTED_BY_BUILTIN_AGGREGATES",
            metadata_available=True,
        )

    # --------------------------------------------------
    # SUM / AVG
    # --------------------------------------------------

    if aggregation in {"SUM", "AVG"}:

        if (
            normalized_type not in NUMERIC_DATA_TYPES
            and base_type not in NUMERIC_DATA_TYPES
            and not is_interval
        ):
            return result(
                "INCOMPATIBLE_TYPE",
                False,
                table_name=table_name,
                column_name=column_name,
                data_type=data_type,
                reason="AGGREGATION_REQUIRES_NUMERIC_OR_INTERVAL",
                metadata_available=True,
            )

    # COUNT, MIN and MAX do not require numeric types.
    # Non-numeric scalar columns are therefore permitted.

    return result(
        "VALID",
        True,
        table_name=table_name,
        column_name=column_name,
        data_type=data_type,
        metadata_available=True,
    )