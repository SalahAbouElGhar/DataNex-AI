# DataNex AI Roadmap

## Purpose

This roadmap records the recommended sequence for evolving DataNex AI from its current Beta foundation toward reliable use with customer-owned IBM Informix schemas. It separates implemented capabilities from work that still requires design, implementation, and validation.

## Current Baseline

- Natural-language request processing through business reasoning, query planning, AST construction, validation, and deterministic IBM Informix SQL compilation.
- Support for multi-table schema parsing, relationship discovery, JOIN planning, aggregation, filtering, ranking, and Informix `FIRST N` syntax.
- Built-in demo schemas for Sales, Production, and HR, plus session-level user-provided schema input.
- Central rule files for language, date, comparison, and column aliases.
- Regression and unit-test coverage. The latest full run reported by the project author during this review was **222 passed** (`pytest -q`).
- Local Git checkpoint reported by the project author: `a854eb9` (`Centralize domain aliases and add HR demo schema`).

> This baseline describes tested application behavior, not a claim that DataNex AI is already connected to a live customer database or can discover every arbitrary schema automatically.

## Recommended Priority Order

### P0 — Complete schema-aware business measure resolution

**Status: Next implementation priority; partially implemented**

The business concept and the physical database column must remain separate. A domain may define a measure such as `sales`, while the active schema may contain `sales_amount`, `sales_amt`, or another customer-specific name.

Tasks:

- Keep business measure names and synonyms in central domain configuration.
- Resolve each configured measure against columns that actually exist in the active schema.
- Support explicit central mappings/aliases without hardcoding special cases in reasoning functions.
- Ensure the selected physical column is the one carried into `query_plan`, AST, and SQL.
- If a required measure cannot be resolved, return a clear unresolved/unsupported result rather than silently generating SQL with a non-existent column.
- Preserve the existing general `MEASURE_KEYWORDS` fallback only as a compatibility heuristic, not as the authoritative mapping for customer schemas.

Acceptance criteria:

- Sales demo SQL uses `sales_amount` when that is the column in the active demo schema even if domain configuration contains a legacy name such as `sales_amt`.
- Production uses the actual configured/schema column (currently `qty`).
- HR uses the actual configured/schema column (currently `salary`), and supports a test-only alternative such as `monthly_comp` through configuration rather than a code change.
- Tests cover query plan, AST, and final SQL for all three domains.
- Existing regression tests remain passing.

### P1 — Finish domain-aware alias resolution across the pipeline

**Status: Partially implemented**

Central files such as `core/column_aliases.py`, `core/language_rules.py`, `core/date_rules.py`, and `core/comparison_patterns.py` exist. Column aliases are already used for numeric WHERE-condition extraction. The next step is to verify consistent use across measures, dimensions, dates, and display entities.

Tasks:

- Confirm every alias lookup is scoped to the selected domain/schema where appropriate.
- Avoid duplicate vocabulary lists inside functions.
- Define behavior for ambiguous aliases that map to multiple columns.
- Keep user-provided schema columns authoritative: never return or compile a column absent from the active schema.
- Add regression tests proving that changing a central alias does not require editing the consuming function.

Acceptance criteria:

- Sales, Production, and HR alias tests pass through `query_plan`, AST, and final SQL where relevant.
- Unknown or ambiguous fields result in a clear diagnostic or a safe unresolved plan.

### P1 — Make demo-schema selection and fallback behavior explicit

**Status: Implemented and covered by focused tests**

Tasks:

- Preserve the priority of a user-provided schema over demo schemas.
- Use the domain's demo schema when the domain is recognized.
- Use `DEFAULT_DEMO_SCHEMA` only when `ENABLE_DEMO_SCHEMA_FALLBACK` is enabled and no explicit user schema exists.
- Keep demo fallback separate from future live-connection failure handling; never silently substitute a demo schema for a failed customer database connection.

Acceptance criteria:

- Tests cover Sales, Production, HR, generic prompts, fallback enabled/disabled, and user-schema priority.

### P2 — Strengthen schema contracts and diagnostics

**Status: Planned**

Tasks:

- Validate domain-configured semantic columns and measure columns against the active schema.
- Detect missing tables/columns before SQL compilation.
- Improve messages for missing, ambiguous, unsupported, or mismatched schema fields.
- Keep schema validation separate from business reasoning and SQL compiler logic.

Acceptance criteria:

- Invalid mappings are detected before SQL is returned.
- Error responses explain which mapping or field could not be resolved without exposing secrets.

### P2 — Design read-only Informix schema discovery

**Status: Future; do not start until P0/P1 stabilize**

Tasks:

- Define a dedicated connection configuration and secret-handling path.
- Use a least-privilege, read-only database account.
- Read table, column, type, and relationship metadata from Informix catalogs.
- Normalize discovered metadata into the same schema structure already consumed by query planning.
- Add connection failure, timeout, permission, schema-cache, and tenant-isolation handling.
- Keep metadata discovery separate from query execution and from demo-schema fallback.

Acceptance criteria:

- A real connection supplies a schema object to the existing planning pipeline.
- Discovery performs metadata reads only and does not execute user-generated SQL.
- Failure to connect never causes the system to silently use a demo schema for a customer request.

### P3 — Production readiness and deployment

**Status: Later**

Tasks:

- Review authentication and authorization, per-user sessions, rate limits, logging, and error handling.
- Verify read-only SQL policy and limits on returned rows.
- Add integration tests that can run against a controlled Informix environment when available.
- Document deployment configuration, monitoring, and recovery.
- Consider SaaS multi-tenancy only after per-customer schema isolation and authorization are designed.

## Explicitly Out of Scope for the Immediate Next Step

- Direct live customer database connectivity.
- Automatic catalog discovery.
- SaaS tenancy and user authentication implementation.
- Broad rewrites of the compiler while existing compiler and regression contracts remain stable.

These should follow schema-aware measure resolution and domain-alias validation, so later connectivity work can reuse a stable query-planning contract.

## Working Rule

Prefer central configuration and generic functions over domain-specific hardcoded branches. Every meaningful behavior change should include focused tests and a full regression run. Update `README.md`, `CHANGELOG.md`, and this roadmap when a milestone changes the documented capabilities or priorities.
