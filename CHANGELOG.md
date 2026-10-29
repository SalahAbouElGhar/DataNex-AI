# Changelog

Notable project changes are recorded here. Entries under `Unreleased` describe work present in the current development baseline and are not a new version release.

## Unreleased

### Added
- Central rule modules for column aliases, comparison patterns, date rules, and language/limit rules.
- HR domain configuration and a built-in `hr_demo` schema alongside Sales and Production demo schemas.
- Focused tests for business defaults, date rules, domain detection, demo-schema selection and fallback, English/Arabic limit expressions, measure-column selection, WHERE AST construction, and WHERE integration.
- A configurable default row limit for raw requests without an explicit limit, while avoiding an unrequested default `TODAY` filter.

### Changed
- WHERE comparison extraction reads column aliases from the central, domain-aware alias configuration.
- Measure-column extraction can include configured measure columns when those columns are present in the active schema, while retaining the shared keyword heuristic for compatibility.
- Ranking/selection matching supports configured English and Arabic forms of Top N, Bottom N, Latest N, and First N.

### Fixed
- Bottom-N reports use ascending ordering on the selected measure and default to total-measure ranking, while explicit minimum-measure requests can preserve `MIN` semantics.
- Demo-schema selection prioritizes a session-provided schema, selects the matching domain demo when recognized, and uses the configured default demo only when fallback is enabled.

> Generic mapping from business measures to arbitrary physical column names in customer schemas is still in progress. Live Informix connectivity and automatic catalog discovery remain future work.

## Version 0.9.0 (Beta)

### Added
- SQL AST Compiler
- `HAVING` support
- `JOIN` support
- Compiler Test Framework

### Changed
- Migrated from `compile_sql()` to `compile_sql_ast()`

### Fixed
- Relative period compilation
