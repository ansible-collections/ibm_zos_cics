# Proposal

## Why

`ibm_zos_core`'s `MVSCmd.execute` / `execute_authorized` is how the collection runs MVS programs today. Replacing it with direct calls to the ZOAU `mvscmd` and `mvscmdauth` commands needs a single, well-tested place that turns a program name plus DD definitions into a command, runs it, and cleans up temporary data sets. Today that logic would be duplicated across five utility modules; landing it once, before any caller moves, keeps each later migration small.

## What Changes

- Add a command builder that renders a program and its DD definitions as an `mvscmd` (or, when authorized, `mvscmdauth`) invocation.
- Put inline input (SYSIN, TOOLIN) into temporary MVS sequential data sets, not Unix files, because MVS programs read records from data sets.
- Add a subprocess runner that returns `(rc, stdout, stderr)`, a `MVSCmdResponse` result type, and a cleanup helper that deletes temporary data sets.
- Define the safety and cleanup guarantees the branch does not yet meet (see design.md): no shell interpretation of caller-controlled text, and cleanup on every path.
- No caller is switched in this change.

## Capabilities

### New Capabilities
- `mvs-program-runner`: running an MVS program with ZOAU command-line tools, including inline input, captured output, and temporary data set lifecycle.

### Modified Capabilities
<!-- None -->

## Impact

- Code: new `plugins/module_utils/_mvscmd_builder.py`; additions to `plugins/module_utils/_response.py` (`MVSCmdResponse`, subprocess runner, cleanup).
- Tests: new `tests/unit/module_utils/test_mvscmd_builder.py` and `tests/unit/module_utils/test_response.py`. The branch has none, and existing tests mock the runner itself.
- Security: `.bandit.baseline` currently has no entries for the new subprocess use; the branch yields 5 HIGH (B602) findings across `_mvscmd_builder.py`, `_response.py`, `region_jcl.py`, `stop_region.py`.
- Depends on: `internal-dd-statement-model`. Source on branch: commit `b8a1ee4`.
