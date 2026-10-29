# AST Compiler Test Index

This index documents the AST-to-IBM Informix SQL Golden Test categories and the broader unit, integration, and regression test suites.

> Latest full-suite result reported during this documentation review: **222 passed** with `pytest -q`. Rerun the full suite after code changes to establish the current result.

## AST Compiler Golden Test Categories

| Range | Category |
|--------|----------|
| AST-001 → AST-009 | Raw Queries |
| AST-010 → AST-019 | Aggregation |
| AST-020 → AST-029 | HAVING |
| AST-030 → AST-039 | Ranking |
| AST-040 → AST-049 | Time Intelligence |
| AST-050 → AST-059 | JOIN & Display Columns |
| AST-060 → AST-069 | Multiple JOIN |
| AST-070 → AST-079 | Domain Detection |
| AST-080 → AST-089 | Reserved for Future Tests |

## Selected AST Golden Cases

### Raw Queries

| ID | Description |
|----|-------------|
| AST-001 | Production Today |
| AST-002 | Production Yesterday |
| AST-003 | Numeric Comparison |

### Aggregation

| ID | Description |
|----|-------------|
| AST-010 | Row Count |
| AST-011 | Total Production by Factory |
| AST-012 | Average Production by Factory |
| AST-013 | Maximum Production by Factory |
| AST-014 | Minimum Production by Factory |
| AST-015 | Distinct Product Count by Factory |

### HAVING

| ID | Description |
|----|-------------|
| AST-020 | Factories with Total Production > 1000 |

### Ranking

| ID | Description |
|----|-------------|
| AST-030 | Top 10 Factories by Production |

### Time Intelligence

| ID | Description |
|----|-------------|
| AST-040 | Production Report This Year |
| AST-041 | Monthly Production by Factory and Product |

### JOIN & Display Columns

| ID | Description |
|----|-------------|
| AST-050 | Production Summary by Product Name |
| AST-051 | Total Sales by Customer Name and Product Name |

## Unit, Integration, and Regression Test Suites

These files supplement the AST Golden Test cases. They are not all identified by the `AST-###` ranges above.

| Test file | Coverage |
|---|---|
| `test_api_structured_result.py` | Structured API result and response contracts |
| `test_ast_compiler.py` | Deterministic AST-to-Informix-SQL Golden Tests |
| `test_business_reasoning.py` | Business defaults, explicit ordering, and ranking precedence |
| `test_date_rules.py` | Date-language rules and relative/calendar periods |
| `test_demo_schema_selection.py` | Sales, Production, and HR demo schemas; user-schema priority; demo fallback; schema-aware measure and SQL checks |
| `test_domain_detection.py` | Domain-detection behavior and regression cases |
| `test_limit_rules.py` | English and Arabic Top N, Bottom N, Latest N, and First N patterns |
| `test_measure_columns.py` | Domain-configured measure columns and keyword fallback |
| `test_pipeline_integrity.py` | Cross-stage pipeline contracts |
| `test_prompt_validation.py` | Prompt validation and safety checks |
| `test_query_plan_validation.py` | Query-plan structure and validation |
| `test_regression_ranking_selection.py` | End-to-end ranking, selection, aggregation, and ordering semantics |
| `test_sql_utils.py` | SQL normalization and utility behavior |
| `test_sql_validation.py` | Generated-SQL validation and safety contracts |
| `test_where_ast.py` | WHERE AST construction, comparisons, and column aliases |
| `test_where_integration.py` | WHERE-condition behavior across integrated stages |

## Test Data and Supporting Documentation

| Path | Purpose |
|---|---|
| `tests/data/regression_test_cases.py` | Expected end-to-end ranking and selection contracts |
| `tests/data/test_cases.py` | Shared test cases and expected compiler behavior |
| `tests/data/test_fixtures.py` | Demo-schema and alias-map fixtures for tests |
| `tests/testing_guidelines.md` | Test-writing and regression practices |
| `specification/REGRESSION_TEST_RANKING_SELECTION.md` | Approved ranking/selection behavior specification |

## Running Tests

Run the complete suite:

```bash
pytest -q
```

Run AST compiler Golden Tests:

```bash
pytest tests/test_ast_compiler.py -v -s
```

Run ranking and selection regressions:

```bash
pytest tests/test_regression_ranking_selection.py -v -s
```
