from schema.schema_utils import (
    get_column_owner
    )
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
    if node["type"] == "logical":
        operator = node.get("operator")

        if operator not in {"AND", "OR"}:
            return None

        parts = []

        for condition in node.get("conditions", []):
            part = compile_where_condition(
                condition,
                schema,
                alias_map,
            )

            if part is None:
                return None

            parts.append(part)

        if not parts:
            return None

        return "(" + f" {operator} ".join(parts) + ")"

    if node["type"] == "comparison":
        column = node["column"]
        operator = node["operator"]
        value = node["value"]

        allowed_operators = {
            "=", "!=", "<>", ">", "<", ">=", "<="
        }

        if operator not in allowed_operators:
            return None

        owner = get_column_owner(column, schema)

        if owner is None:
            return None

        alias = alias_map.get(owner)

        if not alias:
            return None

        if not isinstance(value, (int, float)):
            return None

        return f"{alias}.{column} {operator} {value}"

    return None

# -----------------------------------------------------
def compile_where_ast(
    ast,
    schema,
    alias_map
):
    where_parts = []
    for node in ast["where"]:
        if node["type"] in {"comparison", "logical"}:
            condition_sql = compile_where_condition(
                node,
                schema,
                alias_map,
            )

            if condition_sql:
                where_parts.append(condition_sql)


        elif node["type"] == "relative_period":

            column = node["column"]
            period = node["period"]
            offset = node["offset"]
            range_type = node.get("range_type")

            owner = get_column_owner(
                column,
                schema,
            )

            alias = alias_map.get(owner)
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

    if not having_nodes:
        return ""

    parts = []

    for node in having_nodes:

        owner = get_column_owner(
            node["column"],
            schema
        )

        alias = alias_map.get(owner)

        parts.append(
            f"{node['function']}("
            f"{alias}.{node['column']}"
            f") "
            f"{node['operator']} "
            f"{node['value']}"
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

            order_parts.append(
                f"{alias}.{column} {direction}"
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

    if not limit_node:
        return ""

    if limit_node["type"] == "top_n":

        return (
            f"FIRST {limit_node['count']}"
        )

    elif limit_node["type"] == "bottom_n":

        return (
            f"FIRST {limit_node['count']}"
        )

    elif limit_node["type"] == "latest_n":

        return (
            f"FIRST {limit_node['count']}"
        )

    elif limit_node["type"] == "first_n":

        return (
            f"FIRST {limit_node['count']}"
        )

    return ""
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
