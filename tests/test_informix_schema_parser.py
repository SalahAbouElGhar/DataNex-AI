import pytest
from reasoning.sql_reasoning import parse_multi_table_schema


def test_parse_informix_real_schema():

    raw_schema = """
    TABLE product_tbl
    (
        stkcod DECIMAL(2, 0),
        strndat DATE,
        strnno INTEGER,
        trn_type CHAR(2),
        prdno CHAR(33),
        factno CHAR(2),
        fin_year CHAR(4),
        lot_year CHAR(4),
        lotno CHAR(7),
        lot_ext CHAR(1),
        custtype DECIMAL(2, 0),
        custno INTEGER,
        qty DECIMAL(11, 3),
        no_box SMALLINT,
        empty_weight DECIMAL(7, 3),
    )
    UNIQUE INDEX strn_stk_idx
    ON product_tbl(stkcod,strndat,strnno,trn_type);

    TABLE prdtab
    (
        prdno CHAR(33) No,
        prdname CHAR(130) yes,
        eprdname CHAR(130) yes
    )
    UNIQUE INDEX prd_idx ON prdtab(prdno);
    """

    schema = parse_multi_table_schema(raw_schema)

    # Tables and columns
    assert "product_tbl" in schema["tables"]
    assert "prdtab" in schema["tables"]

    assert len(schema["tables"]["product_tbl"]) == 15
    assert schema["tables"]["prdtab"] == [
        "prdno",
        "prdname",
        "eprdname",
    ]

    # Data types
    qty = schema["column_metadata"]["product_tbl"]["qty"]

    assert qty["data_type"] == "DECIMAL"
    assert qty["precision"] == 11
    assert qty["scale"] == 3

    # Indexes
    indexes = schema["indexes"]["product_tbl"]

    assert indexes == [
        {
            "name": "strn_stk_idx",
            "unique": True,
            "columns": [
                "stkcod",
                "strndat",
                "strnno",
                "trn_type",
            ],
        }
    ]

    assert schema["indexes"]["prdtab"][0] == {
        "name": "prd_idx",
        "unique": True,
        "columns": ["prdno"],
    }

    # Preserve unknown source attributes.
    prdno = schema["column_metadata"]["prdtab"]["prdno"]

    assert prdno["data_type"] == "CHAR"
    assert prdno["length"] == 33
    assert prdno["nullable"] is False
    assert "source_attributes" not in prdno

    prdname = schema["column_metadata"]["prdtab"]["prdname"]

    assert prdname["data_type"] == "CHAR"
    assert prdname["length"] == 130
    assert prdname["nullable"] is True
    assert "source_attributes" not in prdname

@pytest.mark.parametrize(
    ("column_definition", "expected_nullable"),
    [
        ("qty DECIMAL(11, 3) NULL", True),
        ("qty DECIMAL(11, 3) NOT NULL", False),
        ("qty DECIMAL(11, 3)", None),
    ],
)
def test_parse_informix_nullable_constraints(
    column_definition,
    expected_nullable,
):

    raw_schema = f"""
    TABLE test_tbl
    (
        {column_definition}
    )
    """

    schema = parse_multi_table_schema(raw_schema)

    metadata = schema["column_metadata"]["test_tbl"]["qty"]

    assert metadata["nullable"] is expected_nullable
    