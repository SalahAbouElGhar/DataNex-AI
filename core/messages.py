# core/messages.py

# Centralized user-facing messages.
# Keep message codes stable across languages.

MESSAGES_BY_LANGUAGE = {
    "ar": {
        "PROMPT_INVALID": (
            "يرجى مراجعة الطلب وإعادة صياغته بصورة أوضح."
        ),
        "SCHEMA_REQUIRED": (
            "يرجى تزويدنا باسم الجدول وأسماء الأعمدة المطلوبة."
        ),
        "SCHEMA_RECEIVED": (
            "تم استلام معلومات الجداول بنجاح."
        ),
        "QUERY_PLAN_BUILD_FAILED": (
            "تعذّر إكمال طلبك حاليًا. "
            "يرجى المحاولة مرة أخرى بعد قليل. "
            "إذا تكررت المشكلة، يرجى التواصل مع مسؤول النظام."
        ),
        "QUERY_PLAN_INVALID": (
            "تعذّر تجهيز الاستعلام المطلوب. "
            "يرجى المحاولة مرة أخرى لاحقًا."
        ),
        "MEASURE_NOT_MAPPED": (
            "لم يتمكن النظام من ربط المقياس المطلوب بعمود موجود "
            "في المخطط الحالي. يرجى التحقق من تعريف المقياس "
            "أو تزويد النظام باسم العمود الصحيح."
        ),
        "QUERY_PLAN_VALIDATION_FAILED": (
            "تعذّر التحقق من الاستعلام المطلوب. "
            "يرجى المحاولة مرة أخرى لاحقًا."
        ),
        "AST_BUILD_FAILED": (
            "تعذّر تجهيز بنية الاستعلام المطلوبة. "
            "إذا تكررت المشكلة، يرجى التواصل مع مسؤول النظام."
        ),
        "SQL_COMPILATION_FAILED": (
            "تعذّر إكمال تجهيز الاستعلام. "
            "إذا تكررت المشكلة، يرجى التواصل مع مسؤول النظام."
        ),
        "REQUEST_AMBIGUOUS": (
            "لم أتمكن من تحديد المقصود بدقة. يرجى توضيح طلبك."
        ),
        "NO_RESULT": (
            "لم أتمكن من العثور على نتيجة مناسبة لطلبك. "
            "يرجى توضيح الطلب أو التحقق من المخطط."
        ),
        "INTERNAL_ERROR": (
            "حدث خطأ غير متوقع. يرجى المحاولة مرة أخرى، "
            "أو التواصل مع مسؤول النظام إذا تكررت المشكلة."
        ),
        "SQL_VALIDATION_FAILED": (
            "تعذّر التأكد من سلامة الاستعلام. "
            "يرجى المحاولة مرة أخرى. "
            "إذا تكررت المشكلة، يرجى التواصل مع مسؤول النظام."
        ),
        "SQL_NORMALIZATION_FAILED": (
            "تعذّر تجهيز الاستعلام بصيغته النهائية. "
            "يرجى المحاولة مرة أخرى، وإذا تكررت المشكلة "
            "يرجى التواصل مع مسؤول النظام."
        ),
        "PROMPT_INJECTION_BLOCKED": (
            "تم رفض الطلب لأنه قد يحتوي على تعليمات غير آمنة."
        ),
        "SCHEMA_NO_VALID_TABLES": (
            "لم يتم العثور على جداول صالحة في تعريف قاعدة البيانات. يرجى مراجعة معلومات الـSchema."
        ),
        "SCHEMA_TABLE_WITHOUT_COLUMNS":(
            "يوجد جدول واحد أو أكثر دون أعمدة محددة. يرجى تقديم أسماء الأعمدة لكل جدول."
        ),
        "COUNT_TARGET_REQUIRED": (
            "يرجى تحديد ما تريد عَدَّه: عدد الصفوف، أم عدد المنتجات، "
            "أم عدد المصانع، أم عنصر آخر."
        ),
        "QUERY_REQUIRED_TABLE_WITHOUT_COLUMNS": (
            "أحد الجداول المطلوبة للاستعلام لا يحتوي على أعمدة محددة. "
            "يرجى تقديم أسماء الأعمدة لهذا الجدول."
        ),
        "MEASURE_AGGREGATION_INCOMPATIBLE": (
            "نوع بيانات العمود المرتبط بالمقياس المطلوب "
            "لا يتوافق مع عملية التجميع المطلوبة. "
            "يرجى مراجعة تعريف العمود أو إعداد المقياس التجاري."
        ),
        
        "MEASURE_COLUMN_AMBIGUOUS": (
            "يوجد العمود المرتبط بالمقياس في أكثر من جدول، "
            "ولم يتمكن النظام من تحديد الجدول المقصود بصورة موثوقة. "
            "يرجى مراجعة تعريف المقياس والعلاقات بين الجداول."
        ),
    },

    "en": {
        "PROMPT_INVALID": (
            "Please review your request and rephrase it more clearly."
        ),
        "SCHEMA_REQUIRED": (
            "Please provide the table name and the required column names."
        ),
        "SCHEMA_RECEIVED": (
            "The schema information has been received successfully."
        ),
        "QUERY_PLAN_BUILD_FAILED": (
            "Your request could not be completed at this time. "
            "Please try again shortly. If the problem persists, "
            "contact the system administrator."
        ),
        "QUERY_PLAN_INVALID": (
            "The requested query could not be prepared. "
            "Please try again later."
        ),
        "MEASURE_NOT_MAPPED": (
            "The requested business measure could not be mapped "
            "to a column in the current schema. Please check the "
            "measure configuration or provide the correct column name."
        ),
        "QUERY_PLAN_VALIDATION_FAILED": (
            "The requested query could not be validated. "
            "Please try again later."
        ),
        "AST_BUILD_FAILED": (
            "The requested query structure could not be prepared. "
            "If the problem persists, contact the system administrator."
        ),
        "SQL_COMPILATION_FAILED": (
            "The query could not be compiled. "
            "If the problem persists, contact the system administrator."
        ),
        "REQUEST_AMBIGUOUS": (
            "I could not determine your intended request precisely. "
            "Please clarify what you need."
        ),
        "NO_RESULT": (
            "No suitable result could be found for your request. "
            "Please clarify the request or check the schema."
        ),
        "INTERNAL_ERROR": (
            "An unexpected error occurred. Please try again, "
            "or contact the system administrator if the problem persists."
        ),
        "SQL_VALIDATION_FAILED": (
            "The generated query could not be verified as safe. "
            "Please try again. If the problem persists, "
            "contact the system administrator."
        ),
        "SQL_NORMALIZATION_FAILED": (
            "The query could not be prepared in its final form. "
            "Please try again. If the problem persists, "
            "contact the system administrator."
        ),
        "PROMPT_INJECTION_BLOCKED": (
            "The request was rejected because it may contain unsafe instructions."
        ),
        "SCHEMA_NO_VALID_TABLES": (
            "No valid tables were found in the supplied schema. Please check the schema information."
        ),
        "SCHEMA_TABLE_WITHOUT_COLUMNS":(
            "One or more tables have no defined columns. Please provide the column names for each table."
        ),
        "COUNT_TARGET_REQUIRED": (
            "Please specify what you want to count: rows, products, "
            "factories, or another entity."
        ),
        "QUERY_REQUIRED_TABLE_WITHOUT_COLUMNS": (
            "A table required by the query has no defined columns. "
            "Please provide the column names for this table."
        ),
        "MEASURE_AGGREGATION_INCOMPATIBLE": (
            "The data type of the column mapped to the requested "
            "measure is incompatible with the selected aggregation "
            "function. Please review the column definition or "
            "the business measure configuration."
        ),
        
        "MEASURE_COLUMN_AMBIGUOUS": (
            "The column mapped to the requested measure exists "
            "in multiple tables, and the system could not reliably "
            "determine its owner. Please review the measure mapping "
            "and table relationships."
        ),
    },
}



def get_message(
    code,
    language="ar",
    fallback_code="INTERNAL_ERROR",
):
    """
    Return a centralized message in the requested language.
    Unknown languages fall back to Arabic.
    Unknown message codes use the configured fallback.
    """

    normalized_language = (
        language.lower().strip()
        if isinstance(language, str)
        else "ar"
    )

    if normalized_language not in MESSAGES_BY_LANGUAGE:
        normalized_language = "ar"

    messages = MESSAGES_BY_LANGUAGE[normalized_language]

    if code in messages:
        return messages[code]

    return messages.get(
        fallback_code,
        messages["INTERNAL_ERROR"],
    )



# Backward compatibility for existing callers.
# Existing code using MESSAGES["MESSAGE_CODE"] continues to work.
MESSAGES = MESSAGES_BY_LANGUAGE["ar"]
