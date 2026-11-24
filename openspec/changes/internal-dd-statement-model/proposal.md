# Proposal

## Why

Every MVS program the collection runs (IDCAMS, IKJEFT01, ICETOOL, DFHCSDUP, DFHCCUTL, DFHRMUTL) is described to `ibm_zos_core` with its DD statement classes, which also leak into module code and unit tests. To remove the `ibm_zos_core` dependency, the collection needs its own equivalent vocabulary for "which data sets and inline content does this program get". Landing it on its own, with no callers yet, gives reviewers a pure, self-contained addition.

## What Changes

- Add an internal DD model: dataset allocation, inline input, captured output, output with attributes, a generic data definition, and a named DD container.
- Keep the constructor shapes callers already use (`DatasetDefinition("HLQ.NAME")`, `DDStatement("sysin", StdinDefinition(...))`, and so on) so later migrations are import swaps.
- No caller is switched in this change.

## Capabilities

### New Capabilities
- `dd-statement-model`: the collection's own description of DD statements for MVS program execution.

### Modified Capabilities
<!-- None -->

## Impact

- Code: new `plugins/module_utils/_dd_statement.py` (about 280 lines).
- Tests: new `tests/unit/module_utils/test_dd_statement.py`. The branch ships none.
- No behavior change at runtime until `migrate-idcams-listds-to-mvscmd` and `migrate-cics-utilities-to-mvscmd` switch callers.
- Depends on: nothing. Source on branch: commit `b8a1ee4`.
