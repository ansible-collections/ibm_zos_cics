# Proposal

## Why

IDCAMS (define, delete, and manage VSAM data sets) and LISTDS via IKJEFT01 (data set existence and organization) are the calls every provisioning module makes first, through `ibm_zos_core`'s `MVSCmd.execute_authorized`. They are the most widely used MVS calls in the collection and the only ones that need authorization, so they get their own change on top of the shared runner.

## What Changes

- Run IDCAMS and IKJEFT01 (LISTDS) through `mvscmdauth` via the shared runner, with the command text as inline input and the program output captured to standard output.
- Switch the DD classes used for these calls to the collection's own.
- Leave result interpretation (retries on unrecognized output, delete-not-found tolerance, duplicate-define tolerance, LISTDS not-in-catalog and member-not-found handling) exactly as on main.
- Do not change the LISTDS command text (the branch removes a leading space from `" LISTDS '<name>'"` with no stated reason; see design.md).

## Capabilities

### New Capabilities
- `idcams-listds-execution`: running IDCAMS and LISTDS on the managed node and interpreting their results.

### Modified Capabilities
<!-- None -->

## Impact

- Code: `plugins/module_utils/_data_set_utils.py` (`_get_idcams_dds`, `_execute_idcams`, `_get_listds_dds`, `_execute_listds`, import block).
- Tests: existing tests mock `_execute_idcams` / `_execute_listds` and are unaffected apart from the `MVSCmdResponse` import; add tests for the command each builds.
- Depends on: `mvscmd-subprocess-runner`, `dataset-allocation-and-read-via-zoau-cli` (same file, different functions). Source on branch: commit `b8a1ee4`.
