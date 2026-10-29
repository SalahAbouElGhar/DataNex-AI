
# core/column_aliases.py
#
# Central source for column aliases by business domain.
# Add or edit aliases here instead of hardcoding them in functions.

COLUMN_ALIASES = {
    "production": {
        "qty": [
            "quantity",
            "production quantity",
            "الكمية",
            "الكميات",
            "كمية",
            "كمية الإنتاج",
            "كمية الانتاج",
        ],
        "factory_id": [
            "factory id",
            "factory number",
            "plant id",
            "رقم المصنع",
            "معرف المصنع",
            "كود المصنع",
        ],
        "prod_date": [
            "production date",
            "manufacturing date",
            "تاريخ الإنتاج",
            "تاريخ الانتاج",
        ],
        "prod_id": [
            "production id",
            "production number",
            "رقم الإنتاج",
            "رقم الانتاج",
        ],
    },

    "sales": {
        "sale_no": [
            "sale number",
            "invoice number",
            "رقم البيع",
            "رقم الفاتورة",
            "رقم العملية",
        ],
        "cust_no": [
            "customer id",
            "customer number",
            "client id",
            "رقم العميل",
            "معرف العميل",
            "كود العميل",
            "رقم الزبون",
        ],
        "cust_name": [
            "customer name",
            "client name",
            "اسم العميل",
            "اسم الزبون",
        ],
        "prod_id": [
            "product id",
            "product number",
            "رقم المنتج",
            "معرف المنتج",
            "كود المنتج",
        ],
        "prod_name": [
            "product name",
            "اسم المنتج",
        ],
        "sales_amount": [
            "sales amount",
            "sales value",
            "revenue",
            "قيمة المبيعات",
            "مبلغ المبيعات",
            "قيمة البيع",
            "إجمالي المبيعات",
        ],
        "sales_amt": [
            "sales amount",
            "sales value",
            "revenue",
            "قيمة المبيعات",
            "مبلغ المبيعات",
            "قيمة البيع",
            "إجمالي المبيعات",
        ],
        "sale_date": [
            "sale date",
            "sales date",
            "تاريخ البيع",
            "تاريخ المبيعات",
        ],
    },
    "hr": {
        "employee_id": [
            "employee id",
            "employee number",
            "staff id",
            "رقم الموظف",
            "معرف الموظف",
            "كود الموظف",
        ],
        "employee_name": [
            "employee name",
            "staff name",
            "اسم الموظف",
            "اسم الموظفة",
            "اسم العامل",
        ],
        "department_id": [
            "department id",
            "department number",
            "dept id",
            "رقم القسم",
            "معرف القسم",
            "كود القسم",
        ],
        "department_name": [
            "department name",
            "section name",
            "اسم القسم",
            "اسم الإدارة",
            "اسم الادارة",
        ],
        "salary": [
            "salary",
            "pay",
            "wage",
            "monthly salary",
            "الراتب",
            "المرتبات",
            "الأجر",
            "الأجور",
            "الراتب الشهري",
        ],
        "hire_date": [
            "hire date",
            "employment start date",
            "تاريخ التعيين",
            "تاريخ التوظيف",
            "تاريخ بدء العمل",
        ],
        "employment_status": [
            "employment status",
            "employee status",
            "حالة الموظف",
            "حالة التوظيف",
        ],
    },

}

# Canonical business measure -> possible database column names.
# Add new column-name variants here, not inside processing functions.

MEASURE_COLUMN_CANDIDATES = {
    "sales": {
        "sales": [
            "sales_amt",
            "sales_amount",
        ],
    },
    "production": {
        "production": [
            "qty",
            "quantity",
            "production_qty",
        ],
    },
    "hr": {
        "salary": [
            "salary",
            "monthly_comp",
            "monthly_salary",
        ],
    },
}


def get_measure_column_candidates(
    domain_name,
    measure_name,
    configured_column=None,
):
    """Return configured and centrally defined column candidates."""

    candidates = []

    if configured_column:
        candidates.append(configured_column)

    domain_candidates = MEASURE_COLUMN_CANDIDATES.get(
        domain_name or "",
        {},
    )

    candidates.extend(
        domain_candidates.get(measure_name, [])
    )

    return list(dict.fromkeys(candidates))

def get_column_aliases(domain_name=None, columns=None):
    """
    Return aliases for the requested business domain.

    If domain_name is supplied, only that domain is used.
    If columns is supplied, return aliases for those columns only.

    The no-domain fallback preserves compatibility with existing
    direct calls while the application is being migrated.
    """

    if domain_name is not None:
        source = COLUMN_ALIASES.get(domain_name, {})
    else:
        # Compatibility fallback for callers that do not pass a domain.
        source = {}

        for domain_aliases in COLUMN_ALIASES.values():
            for column, aliases in domain_aliases.items():
                source.setdefault(column, []).extend(aliases)

    allowed_columns = set(columns) if columns is not None else None

    result = {}

    for column, aliases in source.items():
        if allowed_columns is not None and column not in allowed_columns:
            continue

        result[column] = list(dict.fromkeys(aliases))

    return result
