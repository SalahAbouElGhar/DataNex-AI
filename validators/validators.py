# validators/validators.py
import re
from core.messages import get_message
from core.sql_rules import (
    SUPPORTED_HAVING_AGGREGATION_FUNCTIONS,
    SUPPORTED_COMPARISON_OPERATORS,
    SUPPORTED_LIMIT_STRATEGY_TYPES,
    SUPPORTED_LEGACY_RELATIVE_PERIODS,
    SUPPORTED_CALENDAR_RELATIVE_PERIODS,
    SUPPORTED_RELATIVE_OFFSETS,
)

# -----------------------------------------------
def validate_prompt(prompt, language="ar"):
    if not isinstance(prompt, str):
        return get_message("PROMPT_INVALID", language)

    if not prompt.strip():
        return get_message("PROMPT_INVALID", language)

    return None
# -----------------------------------------------
def validate_query_plan(query_plan):

    errors = []
    warnings = []

    # --------------------------------------------
    # Validate the query plan itself
    # --------------------------------------------
    if not isinstance(query_plan, dict):
        return {
            "valid": False,
            "errors": ["Query plan must be a dictionary"],
            "warnings": warnings,
        }

    # --------------------------------------------
    # Validate collection fields
    # --------------------------------------------
    dimensions = query_plan.get("dimensions", [])
    measures = query_plan.get("measures", [])
    required_tables = query_plan.get("required_tables", [])

    if not isinstance(dimensions, list):
        errors.append("'dimensions' must be a list")
        dimensions = []

    if not isinstance(measures, list):
        errors.append("'measures' must be a list")
        measures = []

    if not isinstance(required_tables, list):
        errors.append("'required_tables' must be a list")
        required_tables = []

    has_aggregation = query_plan.get("has_aggregation")

    # --------------------------------------------
    # Validate required measure mapping
    # --------------------------------------------
    requires_measure = query_plan.get(
        "requires_measure",
        False,
    )

    requested_measure_column = query_plan.get(
        "requested_measure_column"
    )

    if requires_measure:
        if not requested_measure_column:
            errors.append(
                "Required measure is not mapped to a schema column"
            )

        elif requested_measure_column not in measures:
            errors.append(
                "Resolved measure column must be present in 'measures'"
            )

        # --------------------------------------------
    # Validate measure aggregation compatibility
    # --------------------------------------------

    if "measure_validation" in query_plan:

        measure_validation = query_plan.get(
            "measure_validation"
        )

        if not isinstance(measure_validation, dict):

            errors.append("MEASURE_VALIDATION_INVALID")

        else:

            status = measure_validation.get("status")
            is_valid = measure_validation.get("is_valid")

            if isinstance(status, str):
                status = status.strip().upper()

            accepted_statuses = {
                "VALID",
                "UNKNOWN_METADATA",
                "NOT_APPLICABLE",
            }

            rejected_statuses = {
                "INCOMPATIBLE_TYPE":
                    "MEASURE_AGGREGATION_INCOMPATIBLE",

                "AMBIGUOUS_COLUMN":
                    "MEASURE_COLUMN_AMBIGUOUS",

                "COLUMN_NOT_FOUND":
                    "MEASURE_COLUMN_NOT_FOUND",

                "UNSUPPORTED_AGGREGATION":
                    "MEASURE_AGGREGATION_UNSUPPORTED",
            }

            if status in accepted_statuses:

                if is_valid is not True:
                    errors.append(
                        "MEASURE_VALIDATION_INVALID"
                    )

            elif status in rejected_statuses:

                if is_valid is not False:
                    errors.append(
                        "MEASURE_VALIDATION_INVALID"
                    )
                else:
                    errors.append(
                        rejected_statuses[status]
                    )

            else:

                errors.append(
                    "MEASURE_VALIDATION_INVALID"
                )
    aggregation_function = query_plan.get("aggregation_function")
    count_target = query_plan.get("count_target")

    if aggregation_function == "COUNT":

        if count_target is None:
            errors.append("COUNT_TARGET_REQUIRED")

        elif not isinstance(count_target, dict):
            errors.append("COUNT_TARGET_INVALID")

        elif count_target.get("type") == "rows":
            pass

        elif count_target.get("type") == "distinct":

            target_column = count_target.get("column")

            schema = query_plan.get("schema", {})
            tables = schema.get("tables", {}) if isinstance(schema, dict) else {}

            available_columns = []

            if isinstance(tables, dict):
                for table_name in required_tables:
                    table_columns = tables.get(table_name, [])
                    if isinstance(table_columns, list):
                        available_columns.extend(table_columns)

            if not target_column:
                errors.append("COUNT_TARGET_INVALID")

            elif target_column not in available_columns:
                errors.append("COUNT_TARGET_COLUMN_NOT_FOUND")

        else:
            errors.append("COUNT_TARGET_INVALID")
    # --------------------------------------------
    # A measure cannot also be a dimension
    # --------------------------------------------
    for measure in measures:
        if measure in dimensions:
            errors.append(
                f"Column '{measure}' cannot be both measure and dimension"
            )

    # --------------------------------------------
    # Validate join plan
    # --------------------------------------------
    join_plan = query_plan.get("join_plan", {})

    if join_plan is None:
        join_plan = {}

    elif not isinstance(join_plan, dict):
        errors.append("'join_plan' must be a dictionary")
        join_plan = {}

    # An omitted joins field means there are no joins.
    if "joins" not in join_plan:
        joins = []

    else:
        joins = join_plan["joins"]

        if not isinstance(joins, list):
            errors.append("Join plan 'joins' must be a list")
            joins = []

    # --------------------------------------------
    # Validate each join safely
    # --------------------------------------------
    for index, join in enumerate(joins, start=1):

        if not isinstance(join, dict):
            errors.append(
                f"Join #{index} must be a dictionary"
            )
            continue

        left_table = join.get("left_table")
        right_table = join.get("right_table")

        if not left_table:
            errors.append(
                f"Join #{index} is missing left_table"
            )

        elif left_table not in required_tables:
            errors.append(
                f"Join references left_table '{left_table}' "
                "not present in required_tables"
            )

        if not right_table:
            errors.append(
                f"Join #{index} is missing right_table"
            )

        elif right_table not in required_tables:
            errors.append(
                f"Join references right_table '{right_table}' "
                "not present in required_tables"
            )

    # --------------------------------------------
    # Aggregation requires at least one measure
    # --------------------------------------------
    if has_aggregation and not measures:
        if aggregation_function != "COUNT":
            errors.append("Aggregation requires measure")
    # --------------------------------------------
    # At least one required table must exist
    # --------------------------------------------
    if not required_tables:
        errors.append("No required tables found")

    # --------------------------------------------
    # Validate limit strategy
    # --------------------------------------------

    limit_strategy = query_plan.get("limit_strategy")

    # None means no LIMIT was requested.
    if limit_strategy is not None:

        if not isinstance(limit_strategy, dict):

            errors.append(
                "'limit_strategy' must be a dictionary or None"
            )

        else:

            limit_type = limit_strategy.get("type")

            if (
                not isinstance(limit_type, str)
                or not limit_type.strip()
            ):
                errors.append(
                    "'limit_strategy.type' must be a non-empty string"
                )

            elif limit_type not in SUPPORTED_LIMIT_STRATEGY_TYPES:

                errors.append(
                    "'limit_strategy.type' is not supported"
                )

            count = limit_strategy.get("limit")

            if (
                isinstance(count, bool)
                or not isinstance(count, int)
                or count <= 0
            ):
                errors.append(
                    "'limit_strategy.limit' must be a positive integer"
                )
    # --------------------------------------------
    # Validate HAVING condition
    # --------------------------------------------

    having_condition = query_plan.get("having_condition")

    # None means no HAVING condition was requested.
    if having_condition is not None:

        if not isinstance(having_condition, dict):

            errors.append(
                "'having_condition' must be a dictionary or None"
            )

        else:

            required_having_fields = {
                "function",
                "column",
                "operator",
                "value",
            }

            missing_fields = (
                required_having_fields
                - having_condition.keys()
            )

            if missing_fields:

                errors.append(
                    "HAVING condition is missing required fields: "
                    + ", ".join(sorted(missing_fields))
                )

            else:

                # Validate required text fields.

                for field in (
                    "function",
                    "column",
                    "operator",
                ):
                    # Validate supported HAVING aggregation function.

                    function = having_condition["function"]

                    if (
                        isinstance(function, str)
                        and function.strip()
                    ):

                        if function.strip().upper() not in SUPPORTED_HAVING_AGGREGATION_FUNCTIONS:
                            errors.append(
                                "HAVING function is not supported"
                            )

                    # Validate supported HAVING comparison operator.

                    operator = having_condition["operator"]

                    if (
                        isinstance(operator, str)
                        and operator.strip()
                        and operator not in SUPPORTED_COMPARISON_OPERATORS
                    ):
                        errors.append(
                            "HAVING comparison operator is not supported"
                        )

                    field_value = having_condition[field]

                    if (
                        not isinstance(field_value, str)
                        or not field_value.strip()
                    ):

                        errors.append(
                            f"HAVING condition '{field}' "
                            "must be a non-empty string"
                        )

    # --------------------------------------------
    # Validate time_filter
    # --------------------------------------------

    time_filter = query_plan.get("time_filter")

    # None means no time constraint was requested.
    if time_filter is not None:

        if not isinstance(time_filter, dict):

            errors.append(
                "'time_filter' must be a dictionary or None"
            )

        else:

            required_time_fields = {
                "type",
                "period",
                "offset",
            }

            missing_fields = (
                required_time_fields
                - time_filter.keys()
            )

            if missing_fields:

                errors.append(
                    "Time filter is missing required fields: "
                    + ", ".join(sorted(missing_fields))
                )

            else:

                # --------------------------------
                # VALIDATE TYPE
                # --------------------------------

                filter_type = time_filter["type"]

                if (
                    not isinstance(filter_type, str)
                    or filter_type != "relative_period"
                ):
                    errors.append(
                        "Time filter type is not supported"
                    )

                # --------------------------------
                # VALIDATE RANGE TYPE
                # --------------------------------

                range_type = time_filter.get("range_type")

                if range_type is None:

                    allowed_periods = (
                        SUPPORTED_LEGACY_RELATIVE_PERIODS
                    )

                elif (
                    isinstance(range_type, str)
                    and range_type.strip().lower() == "calendar"
                ):

                    allowed_periods = (
                        SUPPORTED_CALENDAR_RELATIVE_PERIODS
                    )

                else:

                    allowed_periods = None

                    errors.append(
                        "Time filter range_type is not supported"
                    )

                # --------------------------------
                # VALIDATE PERIOD
                # --------------------------------

                period = time_filter["period"]

                if (
                    not isinstance(period, str)
                    or not period.strip()
                ):

                    errors.append(
                        "Time filter period must be a non-empty string"
                    )

                elif (
                    allowed_periods is not None
                    and period not in allowed_periods
                ):

                    errors.append(
                        "Time filter period is not supported"
                    )

                # --------------------------------
                # VALIDATE OFFSET
                # --------------------------------

                offset = time_filter["offset"]

                if (
                    isinstance(offset, bool)
                    or not isinstance(offset, int)
                ):

                    errors.append(
                        "Time filter offset must be an integer"
                    )

                elif offset not in SUPPORTED_RELATIVE_OFFSETS:

                    errors.append(
                        "Time filter offset is not supported"
                    )

                # --------------------------------
                # VALIDATE DATE COLUMNS
                # --------------------------------

                date_columns = query_plan.get(
                    "date_columns"
                )

                if (
                    not isinstance(date_columns, list)
                    or not date_columns
                ):

                    errors.append(
                        "Time filter requires at least one date column"
                    )

                elif (
                    not isinstance(date_columns[0], str)
                    or not date_columns[0].strip()
                ):

                    errors.append(
                        "Time filter date column must be a non-empty string"
                    )
    # --------------------------------------------
    # Validation result
    # --------------------------------------------
    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
    }

#-----------------------------------------------
def _mask_sql_literals_and_comments(sql: str) -> str:
    """
    Mask quoted strings, quoted identifiers, and SQL comments
    while preserving positions and newline characters.
    """
    result = list(sql)
    state = "normal"
    i = 0

    while i < len(sql):
        char = sql[i]

        if state == "normal":
            if char == "'":
                result[i] = " "
                state = "single_quote"

            elif char == '"':
                result[i] = " "
                state = "double_quote"

            elif sql.startswith("--", i):
                result[i] = result[i + 1] = " "
                state = "line_comment"
                i += 2
                continue

            elif sql.startswith("/*", i):
                result[i] = result[i + 1] = " "
                state = "block_comment"
                i += 2
                continue

        elif state in ("single_quote", "double_quote"):
            delimiter = "'" if state == "single_quote" else '"'

            if char != "\n":
                result[i] = " "

            if char == delimiter:
                # SQL escapes a quote by doubling it.
                if i + 1 < len(sql) and sql[i + 1] == delimiter:
                    result[i + 1] = " "
                    i += 2
                    continue

                state = "normal"

        elif state == "line_comment":
            if char == "\n":
                state = "normal"
            else:
                result[i] = " "

        elif state == "block_comment":
            if char != "\n":
                result[i] = " "

            if sql.startswith("*/", i):
                result[i] = result[i + 1] = " "
                state = "normal"
                i += 2
                continue

        i += 1

    if state in ("single_quote", "double_quote", "block_comment"):
        raise ValueError("Unterminated SQL literal or comment")

    return "".join(result)
#-----------------------------------------------
def validate_sql(sql: str, query_plan: dict):

    if not isinstance(sql, str) or not sql.strip():
        raise ValueError("SQL must be a non-empty string")

    if not isinstance(query_plan, dict):
        raise ValueError("Query plan must be a dictionary")

    # Ignore literals and comments when examining SQL structure.
    sql_code = _mask_sql_literals_and_comments(sql)
    sql_upper = sql_code.upper()

    # RULE: Reject SELECT INTO table/file clauses
    into_pattern = (
        r"\bINTO\s+(?:TEMP|SCRATCH|STANDARD|RAW|EXTERNAL)\b"
    )

    if re.search(into_pattern, sql_upper):
        raise ValueError(
            "SELECT INTO table clauses are not allowed"
        )

    # RULE 1: Aggregation check
    dimensions = query_plan.get("dimensions") or []

    if query_plan.get("has_aggregation") and dimensions:
        if not re.search(r"\bGROUP\s+BY\b", sql_upper):
            raise ValueError("Invalid SQL: missing GROUP BY")

    # RULE 2: SELECT only
    if not sql_upper.lstrip().startswith("SELECT"):
        raise ValueError("Only SELECT queries allowed")

    # RULE 3: No forbidden SQL keywords
    forbidden = ["DELETE", "UPDATE", "INSERT", "DROP"]

    for word in forbidden:
        pattern = rf"\b{re.escape(word)}\b"

        if re.search(pattern, sql_upper):
            raise ValueError(f"Forbidden keyword: {word}")

    # RULE 0: Allow at most one SQL statement.
    # A single trailing semicolon is allowed.
    sql_statement = sql_code.strip()

    semicolon_positions = [
        match.start()
        for match in re.finditer(";", sql_statement)
    ]

    if semicolon_positions and semicolon_positions != [
        len(sql_statement) - 1
    ]:
        raise ValueError("Only one SQL statement is allowed")

    return True