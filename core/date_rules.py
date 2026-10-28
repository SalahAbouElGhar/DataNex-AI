
# core/date_rules.py

DATE_RULES = [
    {
        "name": "TODAY",
        "phrases": [
            "today",
            "اليوم",
            "النهارده",
            "النهاردة",
        ],
        "period": "day",
        "offset": 0,
    },
    {
        "name": "YESTERDAY",
        "phrases": [
            "yesterday",
            "أمس",
            "امس",
            "البارحة",
            "امبارح",
            "مبارح",
        ],
        "period": "day",
        "offset": -1,
    },
    {
        "name": "THIS_MONTH",
        "phrases": [
            "this month",
            "الشهر الحالي",
            "هذا الشهر",
            "الشهر ده",
        ],
        "period": "month",
        "offset": 0,
        "range_type": "calendar",
    },
    {
        "name": "LAST_MONTH",
        "phrases": [
            "last month",
            "الشهر الماضي",
            "الشهر السابق",
            "الشهر اللي فات",
        ],
        "period": "month",
        "offset": -1,
        "range_type": "calendar",
    },
    {
        "name": "THIS_YEAR",
        "phrases": [
            "this year",
            "this fiscal year",
            "السنة الحالية",
            "هذا العام",
            "العام الحالي",
            "السنة دي",
        ],
        "period": "year",
        "offset": 0,
        "range_type": "calendar",
    },
    {
        "name": "LAST_YEAR",
        "phrases": [
            "last year",
            "السنة الماضية",
            "العام الماضي",
            "العام السابق",
            "السنة اللي فاتت",
        ],
        "period": "year",
        "offset": -1,
        "range_type": "calendar",
    },
]
