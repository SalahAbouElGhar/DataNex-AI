# reasoning\sql_reasoning.py
import re
from core.config import (
    BUSINESS_TERMS,
    AGGREGATION_KEYWORDS,
    MEASURE_KEYWORDS,
    DATE_COLUMN_KEYWORDS,
    LIMIT_PATTERNS,
    DEFAULT_RAW_LIMIT,
    RELATIONSHIP_SUFFIXES,
    RELATIONSHIP_HINTS,
    DISPLAY_KEYWORDS,
    DOMAINS
)
from core.language_rules import (
    CONDITION_WORDS,
    COMPARISON_WORDS,
    LIMIT_WORDS,
)

from schema.schema_utils import (
    get_columns_for_tables,
    is_relationship_column,
    strip_relationship_suffix,
    extract_relationship_columns,

    build_alias_map,
    build_semantic_targets,
    build_display_targets,
    extract_measure_columns,
    extract_date_columns,
    resolve_measure_column,
)

from reasoning.business_reasoning import(build_business_decision)
from context.reasoning_context import (
    prepare_reasoning_context
)
from core.comparison_patterns import COMPARISON_PATTERNS
from pprint import pprint

from core.date_rules import DATE_RULES
from core.column_aliases import get_column_aliases
# ==========================================================
# Debug Flags
# ==========================================================
DEBUG_REASONING_CONTEXT = False

DEBUG_BUSINESS_REASONING = True #False

DEBUG_QUERY_PLANNER = False

DEBUG_AST = False

DEBUG_SQL_COMPILER = False

# ===============================
# TEXT HELPERS
# ===============================
def extract_words(text):

    return re.findall(r"\w+", text.lower())

#---------------------------------------------------

def extract_grouping_terms(prompt):

    match = re.search(
            r"\bby\b(.+)",
            prompt
        )

    if match:
        return match.group(1).strip()

    return  ""

#--------------------------------------------------------

# ===============================
# SCHEMA PARSER
# ===============================
def _split_schema_columns(columns_text: str):

    columns = []
    current = []
    in_quotes = False
    index = 0

    while index < len(columns_text):

        char = columns_text[index]

        if char == '"':

            current.append(char)

            # Handle escaped double quotes inside identifiers.
            if (
                in_quotes
                and index + 1 < len(columns_text)
                and columns_text[index + 1] == '"'
            ):
                current.append('"')
                index += 1

            else:
                in_quotes = not in_quotes

        elif char in {",", "\n", "\r"} and not in_quotes:

            column = "".join(current).strip()

            if column:
                columns.append(column)

            current = []

            # Treat CRLF as one separator.
            if (
                char == "\r"
                and index + 1 < len(columns_text)
                and columns_text[index + 1] == "\n"
            ):
                index += 1

        else:
            current.append(char)

        index += 1

    # Reject unterminated delimited identifiers.
    if in_quotes:
        raise SchemaValidationError(
            "SCHEMA_INVALID_COLUMN_DEFINITION"
        )

    column = "".join(current).strip()

    if column:
        columns.append(column)

    return columns

def parse_multi_table_schema(schema_text: str):

    schema_text = schema_text.strip()

    result = {"tables": {}}

    # SPLIT TABLE BLOCKS

    blocks = re.split(
        r'(?im)^[ \t]*table(?=[ \t]+(?:name[ \t]+)?[A-Za-z_]\w*(?:[ \t]+(?:column[ \t]+names?|columns?)\b)?(?:[ \t]+.*)?$)',
        schema_text,
    )

    for block_index, block in enumerate(blocks):

        block = block.strip()

        # Ignore text before the first table keyword.
        if block_index == 0:
            continue

        # Reject incomplete "table name" definition.
        if block.casefold() == "name":
            raise SchemaValidationError(
                "SCHEMA_INVALID_TABLE_DEFINITION"
            )
        # Reject an empty table definition.
        if not block:
            raise SchemaValidationError(
                "SCHEMA_INVALID_TABLE_DEFINITION"
            )
        # MATCH TABLE STRUCTURE
        # Column section is optional.

        match = re.fullmatch(
            r'(?:name\s+)?(\w+)(?:\s+(?:column\s+names?|columns?)\s*(.*))?',
            block,
            re.DOTALL | re.IGNORECASE
        )

        if not match:
            raise SchemaValidationError(
                "SCHEMA_INVALID_TABLE_DEFINITION"
            )

        table_name = match.group(1).lower()

        # REJECT DUPLICATE TABLE NAMES

        if table_name in result["tables"]:
            raise SchemaValidationError(
                "SCHEMA_DUPLICATE_TABLE"
            )

        columns_text = match.group(2) or ""

        columns = []
        seen_columns = set()

        for col in _split_schema_columns(columns_text):

            col = col.strip()

            if not col:
                continue

            # Preserve case of delimited identifiers.

            if col.startswith('"') and col.endswith('"'):
                column_key = col
            else:
                col = col.lower()
                column_key = col

            # REJECT DUPLICATE COLUMN NAMES

            if column_key in seen_columns:
                raise SchemaValidationError(
                    "SCHEMA_DUPLICATE_COLUMN"
                )

            seen_columns.add(column_key)
            columns.append(col)

        result["tables"][table_name] = columns

    return result                                                                                                                #

# ===============================
# DOMAIN
# ===============================

def detect_domain_from_keywords(prompt):

    prompt = prompt.lower()

    for domain_name, domain_config in DOMAINS.items():

        if any(
            keyword in prompt
            for keyword in domain_config["keywords"]
        ):
            return domain_name

    return None
#---------------------------------------------------------
def detect_domain_from_entities(prompt):

    words = extract_words(prompt)

    best_domain = None
    best_score = 0

    for domain_name, domain_config in DOMAINS.items():

        score = 0

        entities = domain_config.get("entities", {})

        for entity in entities:

            aliases = BUSINESS_TERMS.get(entity, [])

            if any(alias in words for alias in aliases):

                score += 1

        if score > best_score:

            best_score = score
            best_domain = domain_name

    if best_score == 0:
        return None

    return best_domain

#---------------------------------------------------------
def detect_domain(prompt):

    for detector in (

        detect_domain_from_keywords,

        detect_domain_from_entities,

    ):

        domain = detector(prompt)

        if domain:
            return domain

    return "generic"


# ===============================
# TABLE DETECTION
# ===============================

def detect_tables_from_columns(prompt,schema):

    prompt_lower = prompt.lower()

    tables = schema["tables"]

    required_tables = set()

    for table_name, columns in tables.items():

        for column in columns:

            if column.lower() in prompt_lower:

                required_tables.add(table_name)

    return required_tables
#---------------------------------------------------
def resolve_tables_from_entities(
    prompt,
    schema
):

    words = extract_words(prompt)

    tables = schema["tables"]

    domain = detect_domain(prompt)

    domain_entities = (
        DOMAINS
        .get(domain, {})
        .get("entities", {})
    )

    required_tables = set()

    for entity, candidate_tables in domain_entities.items():

        aliases = BUSINESS_TERMS.get(entity, [])

        for alias in aliases:

            if alias in words:

                for table_name in candidate_tables:

                    if table_name in tables:

                        required_tables.add(table_name)

                break

    return required_tables
#--------------------------------------------------
def resolve_required_tables(prompt,schema):

    for detector in (
        detect_tables_from_columns,
        resolve_tables_from_entities,
        ):

            result = detector(prompt, schema)

            if result:
                return sorted(result)
# 3. Fallback

    return get_default_table(schema)
#-----------------------------------------------

def get_default_table(schema):

    tables = schema.get("tables") if isinstance(schema, dict) else None

    if not isinstance(tables, dict) or not tables:
        return []

    return [next(iter(tables))]

# ===============================
# COLUMN ANALYSIS
# ===============================

def extract_candidate_dimensions(
    columns: list,
    measures: list,
    date_columns: list
):

    exclude = set(
        measures + date_columns
    )

    dimensions = [

        col for col in columns

        if col not in exclude

    ]


    # REMOVE DUPLICATES

    dimensions = list(dict.fromkeys(dimensions))

    return dimensions
#-------------------------------------------------------
# ===============================
# RELATIONSHIP DETECTION
# ===============================

def is_relationship_candidate(col):

    col = col.lower()

    return (
        col == "id"
        or
        is_relationship_column(col)
    )

#--------------------------------------------------
def calculate_relationship_score(
    left_column,
    right_column
):

    score = 0

    l = left_column.lower().strip()
    r = right_column.lower().strip()

    # RULE 1
    if l == r:
        score += 50

    left_is_rel = is_relationship_column(l)
    right_is_rel = is_relationship_column(r)

    # RULE 2
    if left_is_rel and right_is_rel:

        score += 30

    # RULE 3
    if (left_is_rel and right_is_rel
        and strip_relationship_suffix(l) == strip_relationship_suffix(r)):

        score += 40

    return score
#--------------------------------------------------
def detect_relationships(schema):

    tables = schema["tables"]

    relationships = []

    table_names = list(tables.keys())

    # -------------------------
    # NORMALIZE HELPERS
    # -------------------------

    def normalize(col):
        return col.lower().strip()

    # -------------------------
    # COMPARE TABLES
    # -------------------------

    for i in range(len(table_names)):
        for j in range(i + 1, len(table_names)):

            left_table = table_names[i]
            right_table = table_names[j]

            left_columns = tables[left_table]
            right_columns = tables[right_table]

            # -------------------------
            # COLUMN MATCHING
            # -------------------------

            for lcol in left_columns:

                if not is_relationship_candidate(lcol):
                    continue

                for rcol in right_columns:

                    if not is_relationship_candidate(rcol):
                        continue

                    score = calculate_relationship_score( lcol, rcol)

                    # -------------------------
                    # ACCEPT RELATIONSHIP
                    # -------------------------

                    if score >= 50:

                        already_exists = any(

                            (
                                r["left_table"] == right_table
                                and
                                r["right_table"] == left_table
                                and
                                r["left_column"] == rcol
                                and
                                r["right_column"] == lcol
                            )

                            for r in relationships
                        )

                        if already_exists:
                            continue

                        relationships.append({
                            "left_table": left_table,
                            "right_table": right_table,
                            "left_column": lcol,
                            "right_column": rcol,
                            "score": score
                        })

    return relationships
#--------------------------------------------------
# ===============================
# SEMANTIC HELPERS
# ===============================

def normalize_column_name(column):

    column = column.lower()

    column = column.replace("_", "")

    return column
#----------------------------------------------------------
def semantic_match(term_aliases, column):

    column = normalize_column_name(column)

    for alias in term_aliases:

        alias = normalize_column_name(alias)

        if alias in column:

            return True

    return False

# ===============================
# QUERY CONTEXT
# ===============================
# Legacy implementation still in active use.
class SchemaValidationError(ValueError):

    def __init__(self, code):
        self.code = code
        super().__init__(code)

def prepare_query_context(prompt, schema, domain_config):

    tables = schema.get("tables") if isinstance(schema, dict) else None

    if not isinstance(tables, dict) or not tables:
        raise SchemaValidationError("SCHEMA_NO_VALID_TABLES")

    # Validate table columns

    tables_without_columns = [
        table_name
        for table_name, columns in tables.items()
        if not isinstance(columns, list)
        or not any(
            isinstance(column, str) and column.strip()
            for column in columns
        )
    ]

    if tables_without_columns:
        raise SchemaValidationError(
            "SCHEMA_TABLE_WITHOUT_COLUMNS"
        )

    # -------------------------
    # DATABASE PREPARATION
    # -------------------------

    required_tables = resolve_required_tables(prompt, schema)

    relationships = detect_relationships(schema)

    join_plan = None

    if len(required_tables) > 1:
        join_plan = build_join_plan(
            required_tables,
            relationships
        )

    columns = get_columns_for_tables(
        schema,
        required_tables
    )

    alias_map = build_alias_map(
        required_tables
    )

    # -------------------------
    # KNOWLEDGE PREPARATION
    # -------------------------

    semantic_targets = build_semantic_targets(
        domain_config
    )

    display_targets = build_display_targets(
        domain_config
    )

    return {

        # Database

        "required_tables": required_tables,
        "relationships": relationships,
        "join_plan": join_plan,
        "columns": columns,
        "alias_map": alias_map,

        # Knowledge

        "semantic_targets": semantic_targets,
        "display_targets": display_targets
    }

#---------------------------------------------------------------------------
# ===============================
# REASONING
# ===============================
def _find_aggregation_functions(prompt):

    prompt = prompt.lower()

    matched_functions = []

    for function, keywords in AGGREGATION_KEYWORDS.items():

        matches = []

        for keyword in keywords:
            if keyword == "كم":
                if re.search(r"(?<!\w)كم(?!\w)", prompt):
                    matches.append(keyword)

            elif keyword in prompt:
                matches.append(keyword)

        if matches:
            matched_functions.append(function)

    return matched_functions


def resolve_aggregation_function(prompt):

    matched_functions = _find_aggregation_functions(prompt)

    if len(matched_functions) == 1:
        return matched_functions[0]

    return None
# -------------------------------------------------------------

def resolve_grouping_dimensions(
        prompt,
        semantic_targets,
        display_targets,
        BUSINESS_TERMS
):

    prompt = prompt.lower()

    words = prompt.split()

    use_display = any(
        word in words
        for word in DISPLAY_KEYWORDS
    )

    dimensions = []

    for business_term, aliases in BUSINESS_TERMS.items():

        for alias in aliases:

            if alias in words:

                if use_display:

                    if business_term in display_targets:

                        dimensions.append(
                            display_targets[ business_term  ]
                        )
                    elif business_term in semantic_targets:

                        dimensions.append(
                            semantic_targets[business_term]
                        )

                else:

                    if business_term in semantic_targets:

                        dimensions.append(
                            semantic_targets[business_term]
                        )




                break

    return dimensions

#--------------------------------------------------------------
def resolve_ranking_strategy(prompt):

    prompt = prompt.casefold()

    # HIGHEST retains its existing single-result behavior.
    if re.search(r"(?<!\w)highest(?!\w)", prompt):
        return {
            "type": "top_n",
            "limit": 1,
        }

    # Match ranking terms with an explicit count.
    for ranking_type, aliases in LIMIT_WORDS.items():

        sorted_aliases = sorted(
            aliases,
            key=len,
            reverse=True,
        )

        for alias in sorted_aliases:

            pattern = (
                rf"(?<!\w){re.escape(alias.casefold())}"
                rf"(?!\w)\s+(\d+)(?!\d)"
            )

            match = re.search(pattern, prompt)

            if match:
                return {
                    "type": ranking_type,
                    "limit": int(match.group(1)),
                }

    # Preserve the existing English defaults when no count is given.
    for ranking_type in (
        "top_n",
        "bottom_n",
        "latest_n",
        "first_n",
    ):

        for alias in LIMIT_WORDS[ranking_type]:

            if not alias.isascii():
                continue

            pattern = (
                rf"(?<!\w){re.escape(alias.casefold())}(?!\w)"
            )

            if re.search(pattern, prompt):
                return {
                    "type": ranking_type,
                    "limit": 10,
                }

    return None

def detect_intent(
    prompt,
    aggregation_function,
    group_dimensions,
    ranking_strategy
):

    prompt_lower = prompt.lower()

    # -------------------
    # REPORT
    # -------------------

    if (
        group_dimensions
        or "report" in prompt_lower
        or "by" in prompt_lower
    ):
        intent = "report"

    # -------------------
    # KPI
    # -------------------

    elif aggregation_function:
        intent = "kpi"

    # -------------------
    # RAW
    # -------------------

    else:
        intent = "raw"

    # -------------------
    # RANKING / SELECTION
    # -------------------

    if ranking_strategy and intent == "raw":

        ranking_type = ranking_strategy.get(
            "type"
        )

        if ranking_type in (
            "top_n",
            "bottom_n"
        ):
            intent = "report"

    return intent

# ----- Dimensions -----

def resolve_requested_dimensions(prompt: str,columns: list,date_columns):

    required_dimensions = []

    # -------------------------
    # BUSINESS TERMS
    # -------------------------

    group_part = (
        extract_grouping_terms(prompt.lower())
        or ""
    )

    if not group_part:
        return []


    for keyword, aliases in BUSINESS_TERMS.items():

        if keyword in group_part:


            for col in columns:

                if col in date_columns:
                    continue
                if semantic_match(
                    aliases,
                    col
                ):

                    if col not in required_dimensions:
                        required_dimensions.append(col)

    return required_dimensions

#-----------------------------------------------------------------


# ----- Count -----

def resolve_count_target(prompt, semantic_targets):

    prompt = prompt.lower()


    # count rows
    if "rows" in prompt:
        return {
            "type": "rows"
        }

    for business_term, aliases in BUSINESS_TERMS.items():
        for alias in aliases:
            pattern = rf"(?<!\w){re.escape(alias.casefold())}(?!\w)"

            if re.search(pattern, prompt):
                target_column = semantic_targets.get(business_term)

                if not target_column:
                    return None

                return {
                    "type": "distinct",
                    "column": target_column
                }

    return None

# ----- Time -----


def resolve_time_filter(prompt: str):
    prompt = prompt.casefold()

    # Match longer phrases before shorter ones.
    rules = sorted(
        DATE_RULES,
        key=lambda rule: max(
            len(phrase) for phrase in rule["phrases"]
        ),
        reverse=True,
    )

    for rule in rules:
        for phrase in rule["phrases"]:
            pattern = (
                rf"(?<!\w){re.escape(phrase.casefold())}(?!\w)"
            )

            if re.search(pattern, prompt):
                result = {
                    "type": "relative_period",
                    "period": rule["period"],
                    "offset": rule["offset"],
                }

                if "range_type" in rule:
                    result["range_type"] = rule["range_type"]

                return result

    return None

# ----- Limit -----

def resolve_limit_strategy(prompt: str):

    prompt_lower = prompt.lower()

    for limit_type, pattern in LIMIT_PATTERNS.items():

        match = re.search(
            pattern,
            prompt_lower
        )

        if match:

            return {
                "type": limit_type,
                "limit": int(match.group(1))
            }

    return None


#-------------------------------------------------------------------

def resolve_ranking_dimensions(
    prompt,
    columns,
    date_columns
):

    ranking_dimensions = []

    prompt = prompt.lower()

    words = prompt.split()

    for keyword, aliases in BUSINESS_TERMS.items():

        matched = any(
            alias in words
            for alias in aliases
        )

        if not matched:
            continue

        for col in columns:

            if col in date_columns:
                continue

            if semantic_match(
                aliases,
                col
            ):

                if col not in ranking_dimensions:

                    ranking_dimensions.append(col)

    return ranking_dimensions
#----------------------------------------------------------------------

def resolve_where_conditions(prompt, columns, domain_name=None):
    """
    Extract simple numeric comparison conditions for WHERE.
    Supports symbolic, English, and Arabic comparisons.
    """

    conditions = []

    alias_domain = (
        None
        if domain_name in (None, "generic")
        else domain_name
    )

    column_aliases = get_column_aliases(
        domain_name=alias_domain,
        columns=columns,
    )

    # Symbolic comparisons: qty > 1000
    symbol_pattern = re.compile(
        r"\b([a-zA-Z_]\w*)\s*"
        r"(>=|<=|<>|!=|=|>|<)\s*"
        r"(-?\d+(?:\.\d+)?)"
    )

    prompt_lower = prompt.lower()

    # Extract symbolic comparisons.
    for match in symbol_pattern.finditer(prompt_lower):
        column, operator, value = match.groups()

        # Ignore comparisons that belong to aggregate expressions.
        prefix = prompt_lower[:match.start()]
        if re.search(r"\b(?:sum|avg|count|min|max)\s*\([^)]*$", prefix):
            continue

        if column not in columns:
            continue

        parsed_value = float(value) if "." in value else int(value)

        conditions.append({
            "type": "comparison",
            "column": column,
            "operator": operator,
            "value": parsed_value,
        })

    # Extract phrase-based comparisons when the column name is present.
    for column in columns:
        escaped_column = re.escape(column)

        #for phrase, operator in phrase_patterns:
        for phrase, operator in COMPARISON_PATTERNS:
            pattern = re.compile(
                rf"{escaped_column}\s+{phrase}\s*(-?\d+(?:\.\d+)?)",
                re.IGNORECASE,
            )

            for match in pattern.finditer(prompt):
                value = match.group(1)
                parsed_value = float(value) if "." in value else int(value)

                conditions.append({
                    "type": "comparison",
                    "column": column,
                    "operator": operator,
                    "value": parsed_value,
                })

    # Extract Arabic comparisons using column aliases.
    for column, aliases in column_aliases.items():
        if column not in columns:
            continue

        for alias in aliases:
            escaped_alias = re.escape(alias)

            #for phrase, operator in phrase_patterns:
            for phrase, operator in COMPARISON_PATTERNS:
                pattern = re.compile(
                    rf"{escaped_alias}\s*{phrase}\s*"
                    rf"(-?\d+(?:\.\d+)?)"
                )

                for match in pattern.finditer(prompt):
                    value = match.group(1)
                    parsed_value = (
                        float(value) if "." in value else int(value)
                    )

                    conditions.append({
                        "type": "comparison",
                        "column": column,
                        "operator": operator,
                        "value": parsed_value,
                    })
    # Remove duplicate conditions while preserving order.
    unique_conditions = []
    seen = set()

    for condition in conditions:
        key = (
            condition["column"],
            condition["operator"],
            condition["value"],
        )

        if key not in seen:
            seen.add(key)
            unique_conditions.append(condition)


    # Build logical conditions from extracted comparisons.
    if len(unique_conditions) <= 1:
        return unique_conditions

    # Locate each comparison in the prompt.

    # Build logical conditions from extracted comparisons.
    if len(unique_conditions) <= 1:
        return unique_conditions

    # Locate each comparison in the prompt.
    comparison_matches = []
    search_from = 0

    greater_than_pattern = "|".join(
        re.escape(word)
        for word in COMPARISON_WORDS["GREATER_THAN"]
    )

    less_than_pattern = "|".join(
        re.escape(word)
        for word in COMPARISON_WORDS["LESS_THAN"]
    )

    at_least_pattern = "|".join(
        re.escape(word)
        for word in COMPARISON_WORDS["AT_LEAST"]
    )

    at_most_pattern = "|".join(
        re.escape(word)
        for word in COMPARISON_WORDS["AT_MOST"]
    )
    equals_pattern = "|".join(
        re.escape(word)
        for word in COMPARISON_WORDS["EQUALS"]
    )

    not_equals_pattern = "|".join(
        re.escape(word)
        for word in COMPARISON_WORDS["NOT_EQUALS"]
    )
    operator_phrases = {
        ">": rf"(?:>|{greater_than_pattern})",
        "<": rf"(?:<|{less_than_pattern})",
        ">=": rf"(?:>=|{at_least_pattern})",
        "<=": rf"(?:<=|{at_most_pattern})",
        "=": rf"(?:{equals_pattern})",
        "!=": rf"(?:{not_equals_pattern})",
        "<>": rf"(?:{not_equals_pattern})",
    }

    for condition in unique_conditions:
        column = condition["column"]
        operator = condition["operator"]
        value = re.escape(str(condition["value"]))

        column_names = [
            re.escape(column),
            *[
                re.escape(alias)
                for alias in column_aliases.get(column, [])
            ],
        ]

        operator_pattern = operator_phrases.get(
            operator,
            re.escape(operator),
        )

        matches = []

        for column_name in column_names:
            pattern = re.compile(
                rf"{column_name}\s*(?:{operator_pattern})\s*{value}",
                re.IGNORECASE,
            )

            match = pattern.search(prompt_lower, search_from)

            if match:
                matches.append(match)

        if not matches:
            return unique_conditions

        match = min(matches, key=lambda item: item.start())

        comparison_matches.append(
            (match.start(), match.end(), condition)
        )

        search_from = match.end()

    comparison_matches.sort(key=lambda item: item[0])

    # Detect logical connectors between comparisons.
    logical_operators = []

    for index in range(len(comparison_matches) - 1):
        current_end = comparison_matches[index][1]
        next_start = comparison_matches[index + 1][0]

        between = prompt_lower[current_end:next_start]

        and_pattern = "|".join(
            re.escape(word)
            for word in CONDITION_WORDS["AND"]
        )

        or_pattern = "|".join(
            re.escape(word)
            for word in CONDITION_WORDS["OR"]
        )

        if re.search(
            rf"\b(?:{or_pattern})\b",
            between,
            re.IGNORECASE,
        ):
            logical_operators.append("OR")

        elif re.search(
            rf"\b(?:{and_pattern})\b",
            between,
            re.IGNORECASE,
        ):
            logical_operators.append("AND")

        elif re.search(r"(?<!\S)و(?=\s)", between):
            logical_operators.append("AND")

        else:
            return unique_conditions

    if not logical_operators:
        return unique_conditions

    # AND has higher precedence than OR.
    and_groups = []
    current_group = [comparison_matches[0][2]]

    for index, logical_operator in enumerate(logical_operators):
        next_condition = comparison_matches[index + 1][2]

        if logical_operator == "AND":
            current_group.append(next_condition)
        else:
            and_groups.append(current_group)
            current_group = [next_condition]

    and_groups.append(current_group)

    grouped_conditions = []

    for group in and_groups:
        if len(group) == 1:
            grouped_conditions.append(group[0])
        else:
            grouped_conditions.append({
                "type": "logical",
                "operator": "AND",
                "conditions": group,
            })

    if len(grouped_conditions) > 1:
        return [{
            "type": "logical",
            "operator": "OR",
            "conditions": grouped_conditions,
        }]

    return [{
        "type": "logical",
        "operator": "AND",
        "conditions": grouped_conditions[0]["conditions"],
    }]
#----------------------------------------------------------------------
def resolve_having_condition(
    prompt,
    measures,
    aggregation_function
):
    prompt = prompt.lower()

    # Explicit WHERE conditions should not become HAVING.
    if re.search(r"\bwhere\b", prompt):
        return None


    # Symbolic comparison operators.
    comparison_patterns = [
        (r"(>=)\s*(\d+)", ">="),
        (r"(<=)\s*(\d+)", "<="),
        (r"(>)\s*(\d+)", ">"),
        (r"(<)\s*(\d+)", "<"),
        (r"(=)\s*(\d+)", "="),
    ]

    # Text comparison patterns come from the central library.
    comparison_patterns.extend(
        (
            rf"{phrase}\s*(\d+)\b",
            mapped_operator,
        )
        for phrase, mapped_operator in COMPARISON_PATTERNS
    )

    operator = None
    value = None

    for pattern, mapped_operator in comparison_patterns:
        match = re.search(pattern, prompt)

        if match:
            operator = mapped_operator

            # Symbol patterns contain the operator in group 1
            # and the numeric value in group 2.
            if len(match.groups()) == 2:
                value = int(match.group(2))
            else:
                value = int(match.group(1))

            break

    if operator is None:
        return None

    function = aggregation_function

    # Implicit aggregation
    if not function and measures:
        function = "SUM"

    if not function or not measures:
        return None

    return {
        "function": function,
        "column": measures[0],
        "operator": operator,
        "value": value,
    }
# --------------------------------

def resolve_final_dimensions(
    prompt,
    columns,
    measures,
    date_columns,
    ranking_strategy,
    has_aggregation,
    group_dimensions,
    intent
):


    if ranking_strategy:

        ranking_type = ranking_strategy.get(
            "type"
        )

        if ranking_type in (
            "top_n",
            "bottom_n"
        ):

            ranking_dimensions = resolve_ranking_dimensions(
                prompt,
                columns,
                date_columns
            )

            if ranking_dimensions:
                return ranking_dimensions

            return []

    if has_aggregation:

        if group_dimensions:
            return group_dimensions

        requested_dimensions = resolve_requested_dimensions(
            prompt,
            columns,
            date_columns
        )

        if requested_dimensions:
            return requested_dimensions

        if intent == "report":

            return extract_candidate_dimensions(
                columns,
                measures,
                date_columns
            )

        return []

    return extract_candidate_dimensions(
        columns,
        measures,
        date_columns
    )

# ===============================
# QUERY PLANNING
# ===============================
def build_join_plan(
    required_tables,
    relationships
):

    # -------------------------
    # SINGLE TABLE
    # -------------------------

    if len(required_tables) <= 1:

        return {
            "base_table": required_tables[0],
            "joins": []
        }

    # -------------------------
    # BASE TABLE
    # -------------------------

    base_table = None

    for relationship in relationships:

        if relationship["left_table"] in required_tables:

            base_table = relationship["left_table"]
            break

    joins = []

    for relationship in relationships:

        left_table = relationship["left_table"]
        right_table = relationship["right_table"]

        if (
            left_table not in required_tables
            or
            right_table not in required_tables
        ):
            continue

        joins.append({

            "join_type": "INNER",

            "left_table": left_table,
            "right_table": right_table,

            "left_column":
                relationship["left_column"],

            "right_column":
                relationship["right_column"]

        })

    # -------------------------
    # FINAL PLAN
    # -------------------------

    return {

        "base_table": base_table,

        "joins": joins

    }

#---------------------------------------------------------
# =====================================================
# MAIN QUERY PLANNER
# =====================================================
def build_query_plan(prompt: str, schema: dict):

    """
    Build the complete query plan.

    Steps:
    - Detect required tables
    - Discover relationships
    - Resolve semantics
    - Detect intent
    - Build final query plan

    Returns:
        dict: Query plan
    """
    # PIPELINE:
    # tables
    # joins
    # semantics
    # intent
    # filters
    # dimensions
    # ordering
    # return plan

    prompt_lower = prompt.lower()

    # -------------------------
    # DOMAIN
    # -------------------------

    domain_name = detect_domain(prompt)

    domain_config = DOMAINS[domain_name]

    # -------------------------
    # CONTEXT
    # -------------------------

    context = prepare_query_context(prompt,schema,domain_config)

    required_tables = context["required_tables"]

    relationships = context["relationships"]

    join_plan = context["join_plan"]

    columns = context["columns"]

    alias_map = context["alias_map"]

    semantic_targets = context["semantic_targets"]

    display_targets = (context["display_targets"])

    # -------------------------
    # PROMPT PREPARATION
    # -------------------------

    clean_prompt = prompt.lower()

    clean_prompt = clean_prompt.split("\n")[0]

    if ":" in clean_prompt:
        clean_prompt = clean_prompt.split(":")[-1].strip()


    # -------------------------
    # AGGREGATION
    # -------------------------

    matched_aggregation_functions = _find_aggregation_functions(prompt)

    aggregation_is_ambiguous = len(matched_aggregation_functions) > 1

    aggregation_function = (
        matched_aggregation_functions[0]
        if len(matched_aggregation_functions) == 1
        else None
    )

    # -------------------------
    # PROMPT GROUPING
    # -------------------------

    count_part = clean_prompt
    group_part = ""

    grouping_separators = (
        " بواسطة ",
        " لكل ",
        " by ",
    )

    for separator in grouping_separators:
        if separator in clean_prompt:
            count_part, group_part = clean_prompt.split(
                separator, 1
            )
            break

    # -------------------------
    # COUNT TARGET
    # -------------------------

    count_target = None

    if aggregation_function and aggregation_function.lower() == "count":
        count_target = resolve_count_target(
            count_part,
            semantic_targets
        )

    # -------------------------
    # GROUP DIMENSIONS
    # -------------------------

    group_source = group_part if group_part else clean_prompt


    group_dimensions = resolve_grouping_dimensions(
        group_source,
        semantic_targets,
        display_targets,
        BUSINESS_TERMS
    )

    # -------------------------
    # RANKING
    # -------------------------

    ranking_strategy = resolve_ranking_strategy(prompt)

    # A bottom-N ranking normally uses total measure values.
    # Preserve MIN when the user explicitly requests a minimum measure.
    explicit_minimum_measure = bool(
        re.search(
            r"\b(?:minimum|min|lowest)\b",
            prompt.casefold(),
        )
        or re.search(
            r"(?:أصغر|الأصغر|أدنى|الأدنى|أقل\s+(?:كمية|قيمة|مقدار))",
            prompt,
        )
    )

    if (
        ranking_strategy
        and ranking_strategy.get("type") == "bottom_n"
        and aggregation_function == "MIN"
        and not explicit_minimum_measure
    ):
        aggregation_function = "SUM"

    # -------------------
    # INTENT
    # -------------------

    intent = detect_intent(
            prompt,
            aggregation_function,
            group_dimensions,
            ranking_strategy
        )

    # -------------------------
    # DEFAULT AGGREGATION
    # -------------------------

    if (
        intent == "report"
        and not aggregation_function
        and not aggregation_is_ambiguous
    ):
        aggregation_function = "SUM"
    # -------------------
    # TIME FILTER
    # -------------------

    time_filter = resolve_time_filter(prompt)


    # -------------------------
    # DATE COLUMNS
    # -------------------------

    date_columns = extract_date_columns(columns)

    # -------------------
    # MEASURES
    # -------------------

    measures = extract_measure_columns(
        columns,
        domain_config,
        domain_name=domain_name,
    )
    # -------------------------
    # AGGREGATION CONTEXT
    # -------------------------

    has_aggregation = (
        intent in ["report", "kpi"]
        and len(measures) > 0
    )

    # -------------------
    # DIMENSIONS
    # -------------------

#    try:

    dimensions = resolve_final_dimensions(
                prompt,
                columns,
                measures,
                date_columns,
                ranking_strategy,
                has_aggregation,
                group_dimensions,
                intent
            )

    # -------------------------
    # BUSINESS REASONING
    # -------------------------

    reasoning_context = prepare_reasoning_context(
        prompt,
        schema,
        domain_config,
        required_tables,
        relationships,
        aggregation_function,
        group_dimensions,
        time_filter,
        ranking_strategy,
        intent
    )

    decision = build_business_decision(
        reasoning_context
    )


    # -------------------------
    # RESOLVE ACTUAL MEASURE COLUMN
    # -------------------------

    reasoning_facts = reasoning_context.get(
        "reasoning_facts",
        {},
    )

    requested_measure = (
        reasoning_facts.get("requested_measure")
        or decision.get("measure")
    )

    requires_measure = bool(
        decision.get("requires_measure", False)
    )

    requested_measure_column = None

    if requested_measure:
        requested_measure_column = resolve_measure_column(
            measure_name=requested_measure,
            columns=columns,
            domain_config=domain_config,
            domain_name=domain_name,
        )

    # Use the requested measure first when it is a valid
    # measure column in the active schema.
    if (
        requested_measure_column
        and requested_measure_column in measures
    ):
        measures = [
            requested_measure_column,
            *[
                column
                for column in measures
                if column != requested_measure_column
            ],
        ]


    business_ordering = decision.get("ordering")
    business_ranking = decision.get("ranking")

    order_strategy = None

    # -------------------------
    # BUSINESS ORDERING
    # -------------------------
    # Entity Ordering:
    # Resolve business entities through semantic_targets.
    # Validate the resolved column against the active schema.
    # Default direction is ASC unless explicitly specified.

    if business_ordering:

        if business_ordering.get("type") == "measure_desc":

            if measures:
                order_strategy = {
                    "type": "measure_desc",
                    "measure": measures[0]
                }

        elif business_ordering.get("type") == "latest":

            if date_columns:
                order_strategy = {
                    "type": "latest_date",
                    "column": date_columns[0]
                }

        elif business_ordering.get("type") == "entity":

            requested_entity = business_ordering.get("entity")

            semantic_column = semantic_targets.get(
                requested_entity
            )

            if semantic_column and semantic_column in columns:

                order_strategy = {
                    "type": "column",
                    "column": semantic_column,
                    "direction": business_ordering.get(
                        "direction", "ASC"
                    )
                }

        elif business_ordering.get("type") == "column":

            requested_column = business_ordering.get("column")

            if requested_column:
                normalized_column = requested_column.strip().lower()

                for entity, display_column in display_targets.items():

                    entity_name = entity.replace("_", " ").lower()
                    display_name = display_column.replace("_", " ").lower()

                    if normalized_column in (
                        display_name,
                        entity_name + " name"
                    ):
                        if display_column in columns:
                            order_strategy = {
                                "type": "column",
                                "column": display_column,
                                "direction": business_ordering.get(
                                    "direction", "ASC"
                                )
                            }
                        break

                else:
                    if normalized_column in columns:
                        order_strategy = {
                            "type": "column",
                            "column": normalized_column,
                            "direction": business_ordering.get(
                                "direction", "ASC"
                            )
                        }

    # -------------------------
    # RANKING ORDER
    # -------------------------

    if business_ranking and measures:

        ranking_type = business_ranking.get("type")

        if ranking_type == "top_n":

            order_strategy = {
                "type": "measure_desc",
                "measure": measures[0]
            }

        elif ranking_type == "bottom_n":

            order_strategy = {
                "type": "measure_asc",
                "measure": measures[0]
            }

        elif ranking_type == "latest_n":

            if date_columns:

                order_strategy = {
                    "type": "latest_date",
                    "column": date_columns[0]
                }

        elif ranking_type == "first_n":

            if date_columns:

                order_strategy = {
                    "type": "earliest_date",
                    "column": date_columns[0]
                }


    # -------------------------
    # LIMIT
    # -------------------------

    if business_ranking:
        limit_strategy = business_ranking
    else:
        limit_strategy = resolve_limit_strategy(prompt)

    # Apply a safe default limit to raw requests only.
    if intent == "raw" and not limit_strategy:
        limit_strategy = {
            "type": "first_n",
            "limit": DEFAULT_RAW_LIMIT,
        }
    # -------------------------
    # RAW OUTPUT POLICY
    # -------------------------
    if intent == "raw":

        for date_col in date_columns:

            if date_col not in dimensions:
                dimensions.append(date_col)
    # -------------------
    # HAVING
    # -------------------

    having_condition = resolve_having_condition(
            prompt,
            measures,
            aggregation_function
        )

    # -------------------
    # WHERE
    # -------------------

    conditions = resolve_where_conditions(
        prompt,
        columns,
        domain_name=domain_name,
    )
    # --------------------------------------------------
    # Temporary Business Reasoning Test
    # --------------------------------------------------
#    print("COLUMNS:", columns)
#    print("DISPLAY TARGETS:", display_targets)

    if DEBUG_BUSINESS_REASONING:

        print("Reasoning facts")
        print("=" * 60)

        pprint(
            reasoning_context["reasoning_facts"]
        )

        print("\n" + "=" * 60)
        print("Business Decision")
        print("=" * 60)

        pprint(
            decision
        )
    # --------------------------------------------------
    # End Temporary Business Reasoning Test
    # --------------------------------------------------

    # -------------------
    # RETURN PLAN
    # -------------------

    return {

    # Intent

    "intent": intent,

    # Query Structure

    "aggregation_function": aggregation_function,

    "count_target": count_target,

    "group_dimensions": group_dimensions,

    "measures": measures,

    "requested_measure": requested_measure,

    "requested_measure_column": requested_measure_column,

    "requires_measure": requires_measure,

    "dimensions": dimensions,

    # Time

    "date_columns": date_columns,

    "time_filter": time_filter,

    # Execution

    "order_strategy": order_strategy,

    "limit_strategy": limit_strategy,

    "having_condition": having_condition,

    "conditions": conditions,

    # Database

    "required_tables": required_tables,

    "relationships": relationships,

    "join_plan": join_plan,

    "alias_map": alias_map,

    "schema": schema,

    # Flags

    "has_aggregation": has_aggregation
}
