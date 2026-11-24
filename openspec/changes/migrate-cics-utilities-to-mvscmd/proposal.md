# Proposal

## Why

The four CICS-specific utilities the collection runs, ICETOOL (record count), DFHCSDUP (CSD updates), DFHCCUTL (local catalog initialization), and DFHRMUTL (global catalog read and autostart override), go through `ibm_zos_core`'s `MVSCmd.execute` and, for DFHRMUTL, a ZOAU Python `datasets.read`/`datasets.delete` of a temporary SYSPRINT data set. They are unauthorized programs that need STEPLIB, so they share a single migration pattern separate from IDCAMS/LISTDS.

## What Changes

- Run ICETOOL, DFHCSDUP, DFHCCUTL, and DFHRMUTL through `mvscmd` via the shared runner.
- DFHRMUTL's SYSPRINT is captured directly to standard output, replacing the temporary SYSPRINT data set read with `datasets.read` and removed with `datasets.delete`.
- Switch the DD classes in these modules, and in `modules/csd.py`, to the collection's own.
- Keep each utility's result handling unchanged (retries, return-code thresholds, DFHRMUTL's "ran but exited non-zero" detection, ICETOOL record counting).
- Do not add the trailing newline to ICETOOL's `TOOLIN` unless it is shown to be required (see design.md).

## Capabilities

### New Capabilities
- `cics-utility-execution`: running ICETOOL, DFHCSDUP, DFHCCUTL, and DFHRMUTL and returning their output to the callers that parse it.

### Modified Capabilities
<!-- None -->

## Impact

- Code: `plugins/module_utils/_icetool.py`, `_csd.py`, `_local_catalog.py`, `_global_catalog.py`, `plugins/modules/csd.py` (import line).
- Tests: `tests/unit/module_utils/test_icetool.py`, `test_csd.py`, `test_local_catalog.py`, `test_global_catalog.py`, `tests/unit/modules/test_csd.py`, `test_global_catalog.py`, `test_local_catalog.py`. Three of these still import `StdinDefinition` / `MVSCmdResponse` from `ibm_zos_core`, which only works while that collection is installed and would hide an `isinstance` mismatch with the internal classes.
- Depends on: `mvscmd-subprocess-runner`, `internal-dd-statement-model`. Independent of `migrate-idcams-listds-to-mvscmd`. Source on branch: commit `b8a1ee4`.
