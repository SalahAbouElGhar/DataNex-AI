# compiler/ast_compiler.py
from schema.schema_utils import (
    get_column_owner
    )
from math import isfinite
from core.sql_rules import (
    SUPPORTED_HAVING_AGGREGATION_FUNCTIONS,
    SUPPORTED_COMPARISON_OPERATORS,
    SUPPORTED_LIMIT_STRATEGY_TYPES,
    SUPPORTED_LEGACY_RELATIVE_PERIODS,
    SUPPORTED_CALENDAR_RELATIVE_PERIODS,
    SUPPORTED_RELATIVE_OFFSETS
)

class SQLCompilationError(ValueError):

    def __init__(self, code):
        self.code = code
        super().__init__(code)

#--------------------------------------------------
def compile_select_ast(
    ast,
    schema,
    alias_map
):

    select_parts = []

    for node in ast["select"]:

        if node["type"] == "column":

            owner = get_column_owner(
                node["column"],
                schema
            )

            alias = alias_map.get(owner)

            select_parts.append(
                f"{alias}.{node['column']}"
            )
        elif node["type"] == "aggregation":

            owner = get_column_owner(
                node["column"],
                schema
            )

            alias = alias_map.get(owner)

            select_parts.append(
                f"{node['function']}"
                f"({alias}.{node['column']}) "
                f"AS {node['alias']}"
            )
        elif node["type"] == "count_rows":

            select_parts.append(
                f"COUNT(*) AS {node['alias']}"
            )
        elif node["type"] == "count_distinct":

            owner = get_column_owner(
                node["column"],
                schema
            )

            alias = alias_map.get(owner)

            select_parts.append(
                f"COUNT(DISTINCT "
                f"{alias}.{node['column']}"
                f") AS {node['alias']}"
            )

    select_clause = ",\n  ".join(
        select_parts
    )

    return (
        "SELECT\n  "
        + select_clause
    )
#--------------------------------------------------
def compile_from_ast(
    ast,
    alias_map
):

    base_table = ast["from"]

    base_alias = alias_map[base_table]

    return (
        f"FROM "
        f"{base_table} "
        f"{base_alias}"
    )

# --------------------------------------------------

def compile_where_condition(node, schema, alias_map):

    if not isinstance(node, dict):
        raise SQLCompilationError(
            "SQL_INVALID_LOGICAL_CONDITION"
        )

    if node.get("type") == "logical":

        operator = node.get("operator")

        if operator not in {"AND", "OR"}:
            raise SQLCompilationError(
                "SQL_UNSUPPORTED_LOGICAL_OPERATOR"
            )

        conditions = node.get("conditions")

        if not isinstance(conditions, list) or not conditions:
            raise SQLCompilationError(
                "SQL_EMPTY_LOGICAL_CONDITIONS"
            )

        parts = []

        for condition in conditions:

            part = compile_where_condition(
                condition,
                schema,
                alias_map,
            )

            if part is None:
                raise SQLCompilationError(
                    "SQL_INVALID_LOGICAL_CONDITION"
                )

            parts.append(part)

        return "(" + f" {operator} ".join(parts) + ")"

    if node["type"] == "comparison":
        column = node["column"]
        operator = node["operator"]
        value = node["value"]

        if operator not in SUPPORTED_COMPARISON_OPERATORS:
            raise SQLCompilationError(
                "SQL_UNSUPPORTED_COMPARISON_OPERATOR"
            )

        owner = get_column_owner(column, schema)

        if owner is None:
            raise SQLCompilationError(
                "SQL_UNKNOWN_COLUMN"
            )

        alias = alias_map.get(owner)

        if not alias:
            raise SQLCompilationError(
                "SQL_ALIAS_NOT_FOUND"
            )

        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise SQLCompilationError(
                "SQL_UNSUPPORTED_COMPARISON_VALUE"
            )

        return f"{alias}.{column} {operator} {value}"

    raise SQLCompilationError(
        "SQL_UNSUPPORTED_WHERE_NODE"
    )

# -----------------------------------------------------
def compile_where_ast(
    ast,
    schema,
    alias_map
):
    where_parts = []
    for node in ast["where"]:

        if not isinstance(node, dict):
            raise SQLCompilationError(
                "SQL_UNSUPPORTED_WHERE_NODE"
            )

        node_type = node.get("type")

        if node_type in {"comparison", "logical"}:
            condition_sql = compile_where_condition(
                node,
                schema,
                alias_map,
            )

            if condition_sql:
                where_parts.append(condition_sql)


        elif node_type == "relative_period":

            # Validate required fields before accessing them.

            required_fields = {
                "column",
                "period",
                "offset",
            }

            if not required_fields.issubset(node):
                raise SQLCompilationError(
                    "SQL_INVALID_RELATIVE_PERIOD"
                )

            column = node["column"]
            period = node["period"]
            offset = node["offset"]
            range_type = node.get("range_type")

            # --------------------------------
            # VALIDATE FIELD TYPES AND VALUES
            # --------------------------------

            if not isinstance(column, str) or not column.strip():
                raise SQLCompilationError(
                    "SQL_INVALID_RELATIVE_PERIOD"
                )

            if not isinstance(period, str) or not period.strip():
                raise SQLCompilationError(
                    "SQL_INVALID_RELATIVE_PERIOD"
                )

            if isinstance(offset, bool) or not isinstance(offset, int):
                raise SQLCompilationError(
                    "SQL_INVALID_RELATIVE_PERIOD"
                )

            # --------------------------------
            # VALIDATE SUPPORTED PERIODS
            # --------------------------------

            if range_type is None:

                allowed_periods = SUPPORTED_LEGACY_RELATIVE_PERIODS

            elif (
                isinstance(range_type, str)
                and range_type.strip().lower() == "calendar"
            ):

                allowed_periods = SUPPORTED_CALENDAR_RELATIVE_PERIODS

            else:

                raise SQLCompilationError(
                    "SQL_UNSUPPORTED_RELATIVE_RANGE_TYPE"
                )


            if period not in allowed_periods:

                raise SQLCompilationError(
                    "SQL_UNSUPPORTED_RELATIVE_PERIOD"
                )
            # --------------------------------
            # VALIDATE SUPPORTED OFFSETS
            # --------------------------------
            if offset not in SUPPORTED_RELATIVE_OFFSETS:

                raise SQLCompilationError(
                    "SQL_UNSUPPORTED_RELATIVE_OFFSET"
                )
            owner = get_column_owner(
                column,
                schema,
            )

            if owner is None:
                raise SQLCompilationError(
                    "SQL_UNKNOWN_COLUMN"
                )

            alias = alias_map.get(owner)

            if not alias:
                raise SQLCompilationError(
                    "SQL_ALIAS_NOT_FOUND"
                )

            date_condition = None
            date_column = f"{alias}.{column}"

            # Calendar-based periods.
            if range_type == "calendar":

                if period == "month":

                    current_month_start = (
                        "MDY(MONTH(TODAY), 1, YEAR(TODAY))"
                    )

                    if offset == 0:

                        date_condition = (
                            f"{date_column} >= {current_month_start} "
                            f"AND {date_column} < "
                            f"ADD_MONTHS({current_month_start}, 1)"
                        )

                    elif offset == -1:

                        previous_month_start = (
                            f"ADD_MONTHS({current_month_start}, -1)"
                        )

                        date_condition = (
                            f"{date_column} >= {previous_month_start} "
                            f"AND {date_column} < {current_month_start}"
                        )

                elif period == "year":

                    current_year_start = (
                        "MDY(1, 1, YEAR(TODAY))"
                    )

                    if offset == 0:

                        next_year_start = (
                            "MDY(1, 1, YEAR(TODAY) + 1)"
                        )

                        date_condition = (
                            f"{date_column} >= {current_year_start} "
                            f"AND {date_column} < {next_year_start}"
                        )

                    elif offset == -1:

                        previous_year_start = (
                            "MDY(1, 1, YEAR(TODAY) - 1)"
                        )

                        date_condition = (
                            f"{date_column} >= {previous_year_start} "
                            f"AND {date_column} < {current_year_start}"
                        )

            # Legacy relative periods: keep existing behavior.
            else:

                if period == "day":

                    if offset == 0:

                        date_condition = (
                            f"{date_column} = TODAY"
                        )

                    elif offset == -1:

                        date_condition = (
                            f"{date_column} = TODAY - 1"
                        )

                elif period == "month":

                    if offset == 0:

                        date_condition = (
                            f"{date_column} >= TODAY - 30"
                        )

                    elif offset == -1:

                        date_condition = (
                            f"{date_column} >= TODAY - 60 "
                            f"AND {date_column} < TODAY - 30"
                        )

                elif period == "year":

                    if offset == 0:

                        date_condition = (
                            f"{date_column} >= TODAY - 365"
                        )

                    elif offset == -1:

                        date_condition = (
                            f"{date_column} >= TODAY - 730 "
                            f"AND {date_column} < TODAY - 365"
                        )

            if date_condition:

                where_parts.append(date_condition)
        else:
            raise SQLCompilationError(
                "SQL_UNSUPPORTED_WHERE_NODE"
            )

    if not where_parts:
        return ""

    return "WHERE " + " AND ".join(where_parts)
#--------------------------------------------------
def compile_group_by_ast(
    ast,
    schema,
    alias_map
):
    group_parts = []

    group_columns = ast["group_by"]

    if not group_columns:
        return ""

    for column in group_columns:

            owner = get_column_owner(
                column,
                schema
            )

            alias = alias_map.get(owner)
            group_parts.append(
                f"{alias}.{column}"
            )

    if not group_parts:
        return ""

    group_parts = ",\n  ".join(
        group_parts
    )

    return (
        "GROUP BY \n  "
        + group_parts
    )
#--------------------------------------------------
def compile_having_ast(
    ast,
    schema,
    alias_map
):

    having_nodes = ast.get(
        "having",
        []
    )

    # Validate HAVING collection structure.

    if not isinstance(having_nodes, list):
        raise SQLCompilationError(
            "SQL_INVALID_HAVING_NODE_LIST"
        )

    # An empty list means no HAVING condition.
    if not having_nodes:
        return ""

    parts = []

    for node in having_nodes:

        # Validate HAVING node structure.

        if not isinstance(node, dict):
            raise SQLCompilationError(
                "SQL_INVALID_HAVING_CONDITION"
            )

        required_fields = {
            "function",
            "column",
            "operator",
            "value",
        }

        if not required_fields.issubset(node):
            raise SQLCompilationError(
                "SQL_INVALID_HAVING_CONDITION"
            )

        # Validate aggregation function.

        function = node["function"]

        if (
            not isinstance(function, str)
            or function.strip().upper()
            not in SUPPORTED_HAVING_AGGREGATION_FUNCTIONS
        ):
            raise SQLCompilationError(
                "SQL_UNSUPPORTED_HAVING_FUNCTION"
            )

        function = function.strip().upper()

        # Validate comparison operator.

        operator = node["operator"]

        if (
            not isinstance(operator, str)
            or operator not in SUPPORTED_COMPARISON_OPERATORS
        ):
            raise SQLCompilationError(
                "SQL_UNSUPPORTED_HAVING_OPERATOR"
            )

        # Validate HAVING comparison value.

        value = node["value"]

        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or (
                isinstance(value, float)
                and not isfinite(value)
            )
        ):
            raise SQLCompilationError(
                "SQL_INVALID_HAVING_VALUE"
            )

        owner = get_column_owner(
            node["column"],
            schema
        )

        if owner is None:
            raise SQLCompilationError(
                "SQL_UNKNOWN_COLUMN"
            )

        alias = alias_map.get(owner)

        if not alias:
            raise SQLCompilationError(
                "SQL_ALIAS_NOT_FOUND"
            )
        parts.append(
            f"{function}("
            f"{alias}.{node['column']}"
            f") "
            f"{operator} "
            f"{value}"
        )

    return (
        "HAVING\n  "
        + " AND\n  ".join(parts)
    )
#--------------------------------------------------
def compile_order_by_ast(
    ast,
    schema,
    alias_map
):

    order_parts = []

    order_nodes = ast["order_by"]

    if not order_nodes:
        return ""

    for node in order_nodes:

        column = node["column"]

        direction = node["direction"]

        owner = get_column_owner(
            column,
            schema
        )

        # column حقيقي موجود فى schema

        if owner:

            alias = alias_map.get(owner)

            if alias:
                order_parts.append(
                    f"{alias}.{column} {direction}"
                )

            else:
                order_parts.append(
                    f"{column} {direction}"
                )
        # alias ناتج من aggregation
        else:

            order_parts.append(
                f"{column} {direction}"
            )

    return (
        "ORDER BY\n  "
        + ",\n  ".join(order_parts)
    )
#--------------------------------------------------

def compile_limit_ast(ast):

    limit_node = ast.get("limit")

    # No LIMIT is a valid state.
    if limit_node is None:
        return ""


    # Validate LIMIT node structure.
    if (
        not isinstance(limit_node, dict)
        or not {"type", "count"}.issubset(limit_node)
    ):
        raise SQLCompilationError(
            "SQL_INVALID_LIMIT_NODE"
        )

    # Validate supported LIMIT type.

    limit_type = limit_node["type"]

    if limit_type not in SUPPORTED_LIMIT_STRATEGY_TYPES:
        raise SQLCompilationError(
            "SQL_UNSUPPORTED_LIMIT_TYPE"
        )

    # Validate LIMIT count.

    count = limit_node["count"]

    if (
        isinstance(count, bool)
        or not isinstance(count, int)
        or count <= 0
    ):
        raise SQLCompilationError(
            "SQL_INVALID_LIMIT_COUNT"
        )


    if limit_node["type"] == "top_n":

        return (
            f"FIRST {count}"
        )

    elif limit_node["type"] == "bottom_n":

        return (
            f"FIRST {count}"
        )

    elif limit_node["type"] == "latest_n":

        return (
            f"FIRST {count}"
        )

    elif limit_node["type"] == "first_n":

        return (
            f"FIRST {count}"
        )

    raise SQLCompilationError(
        "SQL_UNSUPPORTED_LIMIT_TYPE"
    )
#--------------------------------------------------
def compile_join_ast(
    joins,
    schema,
    alias_map
):

    if not joins:
        return ""

    sql_parts = []

    for join in joins:

        left_table = join["left_table"]
        right_table = join["right_table"]

        left_column = join["left_column"]
        right_column = join["right_column"]

        left_alias = alias_map[left_table]
        right_alias = alias_map[right_table]

        join_sql = (
            f"INNER JOIN {right_table} {right_alias}\n"
            f"    ON {left_alias}.{left_column} = "
            f"{right_alias}.{right_column}"
        )

        sql_parts.append(
            join_sql
        )

    return "\n".join(sql_parts)
#--------------------------------------------------
def compile_sql_ast(ast,schema,alias_map):

    select_sql = compile_select_ast(
        ast,
        schema,
        alias_map
    )

    from_sql = compile_from_ast(
        ast,
        alias_map
    )

    join_clause = compile_join_ast(
        ast["joins"],
        schema,
        alias_map
    )

    where_sql = compile_where_ast(
        ast,
        schema,
        alias_map
    )

    group_sql = compile_group_by_ast(
        ast,
        schema,
        alias_map
    )

    having_sql = compile_having_ast(
        ast,
        schema,
        alias_map
    )

    order_sql = compile_order_by_ast(
        ast,
        schema,
        alias_map
    )

    limit_sql = compile_limit_ast(
        ast
    )

    if limit_sql:

        select_sql = select_sql.replace(
            "SELECT",
            f"SELECT {limit_sql}",
            1
        )

    sql_parts = [
        select_sql,
        from_sql
    ]

    if join_clause:
        sql_parts.append(
            join_clause
        )

    if where_sql:

        sql_parts.append(
            where_sql
        )

    if group_sql:

        sql_parts.append(
            group_sql
        )

    if having_sql:
        sql_parts.append(
            having_sql
        )

    if order_sql:

        sql_parts.append(
            order_sql
        )

    sql = "\n\n".join(
            sql_parts
        )
    return sql
