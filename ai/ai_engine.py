# ai/ai_engine.py

import logging
from core.logger import logger
from reasoning.sql_reasoning import (
    build_query_plan ,
    parse_multi_table_schema,
    detect_domain,
    SchemaValidationError,
    )
from ai.prompts import system_prompt

from validators.validators import (
    validate_prompt,
    validate_query_plan,
    validate_sql,
)
from compiler.query_ast import (
    build_ast
    )
from compiler.ast_compiler import (
    compile_sql_ast
    )
import traceback
from core.config import (
    DEMO_SCHEMAS,
    DEFAULT_DEMO_SCHEMA,
    ENABLE_DEMO_SCHEMA_FALLBACK,
    DOMAINS
)
from core.result import ResultStatus, StructuredResult
from utils.sql_utils import clean_sql, fix_informix_sql
from core.language_rules import detect_prompt_language
from core.messages import get_message

# -------------------------------------------------------
STAGE_FAILURES = {
    "query_planning": "QUERY_PLAN_BUILD_FAILED",
    "query_plan_validation": "QUERY_PLAN_VALIDATION_FAILED",
    "ast_construction": "AST_BUILD_FAILED",
    "sql_compilation": "SQL_COMPILATION_FAILED",
    "sql_validation": "SQL_VALIDATION_FAILED",
    "sql_normalization": "SQL_NORMALIZATION_FAILED",
}
# -------------------------------------------------------
sessions = {}
#-------------------------------------------------------
def get_session(session_id):

    if session_id not in sessions:
        sessions[session_id] = {
            "history": [],
            "user_schema": None
        }

    return sessions[session_id]
#-------------------------------------------------------

def select_demo_schema(prompt):

    domain = detect_domain(prompt)

    # Use the matching demo schema for recognized domains.
    if domain != "generic":
        domain_config = DOMAINS.get(domain, {})
        demo_name = domain_config.get("demo_schema")

        if demo_name in DEMO_SCHEMAS:
            return demo_name

        return None

    # Generic fallback is optional.
    if ENABLE_DEMO_SCHEMA_FALLBACK:
        if DEFAULT_DEMO_SCHEMA in DEMO_SCHEMAS:
            return DEFAULT_DEMO_SCHEMA

    return None


#-------------------------------------------------------
def get_active_schema(session,prompt):

    if session.get("user_schema"):
        return session["user_schema"]

    demo_name = select_demo_schema(prompt)

    if demo_name:
        return DEMO_SCHEMAS[demo_name]["schema"]

    return None
#-----------------------------------------------------------
def add_user_message(session, prompt):

    session["history"].append({
        "role": "user",
        "content": prompt
    })

#----------------------------------------------------------------
def extract_schema_from_prompt(prompt: str):

    prompt_lower = prompt.lower()

    schema_keywords = [
        "table",
        "table name",
        "columns",
        "column",
        "fields"
    ]

    if any(word in prompt_lower for word in schema_keywords):
        return prompt

    return None
#------------------------------------------------------------
def save_user_schema(session, prompt):

    detected_schema = extract_schema_from_prompt(prompt)

    if detected_schema:
        session["user_schema"] = detected_schema
        session["history"] = []
        return True

    return False
#---------------------------------------------------------
def create_query_plan(session, prompt):

    raw_schema = get_active_schema(session,prompt)

    schema = parse_multi_table_schema(raw_schema)

    query_plan = build_query_plan(
                    prompt,
                    schema
                )

    return schema, query_plan
# ---------------------------------------------------------
def ask_ai(prompt, session_id, language=None):

    logger.info("User Prompt: %s", prompt)

    stage = "session_setup"

    if language is None:
        language = detect_prompt_language(prompt)

    try:
        # -------------------
        # SESSION
        # -------------------
        session = get_session(session_id)

        add_user_message(session, prompt)

        # -------------------
        # PROMPT VALIDATION
        # -------------------
        stage = "prompt_validation"

        validation_error = validate_prompt(
            prompt,
            language=language,
        )

        if validation_error:
            return StructuredResult(
                status=ResultStatus.NEEDS_INPUT,
                stage=stage,
                code="PROMPT_INVALID",
                message=get_message("PROMPT_INVALID", language),
            )

        # -------------------
        # SAVE SCHEMA
        # -------------------
        stage = "schema_processing"

        if save_user_schema(session, prompt):
            return StructuredResult(
                status=ResultStatus.SUCCESS,
                stage=stage,
                code="SCHEMA_RECEIVED",
                message=get_message("SCHEMA_RECEIVED", language),
                data={"schema_saved": True},
            )

        # -------------------
        # MUST HAVE SCHEMA
        # -------------------
        stage = "schema_check"

        raw_schema = get_active_schema(session, prompt)

        if not raw_schema:
            return StructuredResult(
                status=ResultStatus.NEEDS_INPUT,
                stage=stage,
                code="SCHEMA_REQUIRED",
                message=get_message("SCHEMA_REQUIRED", language),
            )

        # -------------------------
        # QUERY PLAN
        # -------------------------
        stage = "query_planning"

        schema, query_plan = create_query_plan(
            session,
            prompt,
        )

        # -------------------------
        # QUERY PLAN VALIDATION
        # -------------------------
        stage = "query_plan_validation"

        validation_result = validate_query_plan(query_plan)


        if not validation_result.get("valid", False):
            errors = validation_result.get("errors", [])

            logger.warning(
                "Query plan validation failed. Errors: %s",
                errors,
            )

            if "COUNT_TARGET_REQUIRED" in errors:
                return StructuredResult(
                    status=ResultStatus.NEEDS_INPUT,
                    stage=stage,
                    code="COUNT_TARGET_REQUIRED",
                    message=get_message("COUNT_TARGET_REQUIRED", language),
                )
            # --------------------------------------------
            # MEASURE VALIDATION ERRORS
            # --------------------------------------------
            
            measure_error_mapping = {
                "MEASURE_AGGREGATION_INCOMPATIBLE": (
                    "MEASURE_AGGREGATION_INCOMPATIBLE",
                    "MEASURE_AGGREGATION_INCOMPATIBLE",
                ),
                "MEASURE_COLUMN_AMBIGUOUS": (
                    "MEASURE_COLUMN_AMBIGUOUS",
                    "MEASURE_COLUMN_AMBIGUOUS",
                ),
                "MEASURE_COLUMN_NOT_FOUND": (
                    "MEASURE_NOT_MAPPED",
                    "MEASURE_NOT_MAPPED",
                ),
            }
            
            matched_measure_error = next(
                (
                    error
                    for error in measure_error_mapping
                    if error in errors
                ),
                None,
            )
            
            if matched_measure_error:
            
                error_code, message_key = measure_error_mapping[
                    matched_measure_error
                ]
            
                return StructuredResult(
                    status=ResultStatus.FAILURE,
                    stage=stage,
                    code=error_code,
                    message=get_message(message_key, language),
                )
            # Give a specific response when a required business
            # measure cannot be mapped to an actual schema column.
            unmapped_measure = (
                query_plan.get("requires_measure", False)
                and query_plan.get("requested_measure")
                and not query_plan.get("requested_measure_column")
            )

            if unmapped_measure:
                error_code = "MEASURE_NOT_MAPPED"
                message_key = "MEASURE_NOT_MAPPED"
            else:
                error_code = "QUERY_PLAN_INVALID"
                message_key = "QUERY_PLAN_INVALID"

            return StructuredResult(
                status=ResultStatus.FAILURE,
                stage=stage,
                code=error_code,
                message=get_message(message_key, language),
            )


        # -------------------------
        # AST CONSTRUCTION
        # -------------------------
        stage = "ast_construction"

        ast = build_ast(query_plan)
        alias_map = query_plan["alias_map"]

        # -------------------------
        # SQL COMPILATION
        # -------------------------
        stage = "sql_compilation"

        sql = compile_sql_ast(
            ast,
            schema,
            alias_map,
        )
        # -------------------------
        # SQL NORMALIZATION
        # -------------------------
        stage = "sql_normalization"

        sql = fix_informix_sql(sql)
        sql = clean_sql(sql)

        # -------------------------
        # SQL VALIDATION
        # -------------------------
        stage = "sql_validation"

        validate_sql(sql, query_plan)

        # -------------------------
        # SUCCESS
        # -------------------------
        return StructuredResult(
            status=ResultStatus.SUCCESS,
            stage=stage,
            code="SQL_COMPILED",
            data={"sql": sql},
        )

    except SchemaValidationError as exc:

        logger.exception(
            "DataNex schema validation failed at stage=%s code=%s",
            stage,
            exc.code,
        )

        return StructuredResult(
            status=ResultStatus.FAILURE,
            stage=stage,
            code=exc.code,
            message=get_message(exc.code, language),
        )

    except Exception:

        logger.exception(
            "DataNex processing failed at stage=%s",
            stage,
        )

        code = STAGE_FAILURES.get(
            stage,
            "INTERNAL_ERROR",
        )

        return StructuredResult(
            status=ResultStatus.FAILURE,
            stage=stage,
            code=code,
            message=get_message(
                code,
                language),
            )