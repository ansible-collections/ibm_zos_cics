# Proposal

## Why

The `stop_region` action plugin runs on the controller and calls two `ibm_zos_core` modules on the managed node: `zos_tso_command` (TSO `STATUS` to find and watch the CICS job) and `zos_operator` (the `MODIFY ...,CEMT PERFORM SHUTDOWN` operator command). This is the one place where the collection depends on `ibm_zos_core` modules at the playbook level, so users must install that collection for `stop_region` to work. Replacing them with ZOAU `jls` and `opercmd` run through Ansible's own command action removes that dependency.

## What Changes

- Find and poll the CICS job with `jls -j` instead of TSO `STATUS`.
- Issue the shutdown with `opercmd -j` instead of `zos_operator`.
- Keep cancel as `jcan C <name> <id>`; run it through the same command helper.
- Parse job status from `jls` JSON (`AC` means executing) and console errors (`DFHAC2015`, `DFHAC2032`) from `opercmd` output, with the same failure messages as before.
- **BREAKING**: the `return` value inside each `executions` entry is now the raw `command` result (`rc`, `stdout`, `stderr`, `cmd`) and no longer the `zos_tso_command` / `zos_operator` result shape (`output[].content`, `max_rc`, `content`, `jobs`). The module `RETURN` documentation and the integration-test assertions change with it.
- Keep `executions` from growing with every poll (see design.md).

## Capabilities

### New Capabilities
- `stop-region-job-control`: how `stop_region` finds, shuts down, cancels, and waits for a CICS region's job.

### Modified Capabilities
<!-- None -->

## Impact

- Code: `plugins/action/stop_region.py`, `plugins/modules/stop_region.py` (`RETURN` documentation only).
- Tests: `tests/unit/action/test_stop_region.py`, `tests/unit/helpers/stop_action_helper.py`; integration `tests/integration/targets/cics_start_stop/playbooks/stop_args.yml` and `repeatable_tasks/stop_region.yml`.
- Users: playbooks that read `executions[*].return.output`, `.content`, or `.max_rc`. Needs a breaking-change changelog fragment.
- Environment: `jls`, `opercmd`, `jcan` must be on the managed node's `PATH` for the command action, as the README already requires for ZOAU.
- Depends on: `job-status-query-via-jls` (shared job-list parser), `zoau-cli-version-check`. Source on branch: commit `b8a1ee4`.
