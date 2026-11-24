# Design

## Context

The action plugin runs on the controller and previously used `self._execute_module("ibm.ibm_zos_core.zos_tso_command" / "zos_operator", ...)`. The branch adds `_execute_remote_cmd()`, which sets `_task.args` to `{_uses_shell: True, _raw_params: <cmd>}` and runs `ansible.legacy.command` through the action loader (the same trick the existing `jcan` call already used), then restores `_task.args`. Status is derived from `jls -j '/*/<name>'` JSON via `_parse_jls_response` from the module.

## Goals / Non-Goals

**Goals:**
- Same decisions (stop, skip, fail) and same user-facing messages as main.
- No `ibm_zos_core` module in the `stop_region` path.

**Non-Goals:**
- Preserving the old `executions[].return` field layout (declared breaking).
- Changing polling interval or timeout semantics.

## Decisions

- **Run commands through the `command` action, not a new module.** It already handles remote execution, `environment`, and results (`rc`, `stdout`, `stderr`, `cmd`). Alternative: a new collection module for jls/opercmd. Rejected: more surface to document, test, and sanity-check for no gain.
- **Poll by job name, then filter by ID** (the branch's `jls '/*/<name>'`). One command form for all states. `JLS_ID_COMMAND` and `execute_jls_cmd(job_id=...)` have no caller (ID-only lookup goes through the module) and are removed.
- **Restore main's "one status entry for the wait" behavior.** Main appended an empty placeholder before the loop and popped it each iteration, so `executions` held one entry for the wait. The branch drops that, so `executions` grows by one entry per 15-second poll; for `timeout: 3600` that is 240 entries. The integration assertion `executions[-1]` still holds either way, but the output size changes.
- **Quote every interpolated value** with `shlex.quote` (or equivalent) before building the shell string for `jls`, `opercmd`, and `jcan`. The command action with `_uses_shell` runs the string in a shell; the branch interpolates `job_name`, `sdtran`, and `job_id` into quotes by hand (`"opercmd -j \"{0}\""`).
- **Console-error detection on `stdout` text.** Kept from the branch. Verify against real `opercmd -j` output (JSON-wrapped) with fixtures.

## Risks / Trade-offs

- [Breaking change to `executions[].return`] → Declare in the proposal, add a breaking-change changelog fragment, update the module `RETURN` docs and integration assertions in this change.
- [Unit test fixtures (`get_operator_shutdown_response`) use plain text for `opercmd` stdout; real `-j` output is JSON] → Replace with captured real output on ZOAU 1.3.x and 1.4.x.
- [`opercmd` defaults to a 1-second wait; `zos_operator`'s default `wait_time_s` was also 1 second, and the collection never overrode it] → Same effective timeout; confirm the shutdown acknowledgement is still captured, or pass `-T` explicitly.
- [Console naming: `opercmd` consoles are `<first 4 of user id><suffix>`, so concurrent `stop_region` tasks for the same user collide] → Document; consider `-c` with a distinct suffix per run.
- [`jls '/*/NAME'` pattern semantics (owner wildcard) differ from `ZOS_CORE_TO_ZOAU_MAPPING.md`'s `'/<owner>/<job>'` examples] → Verify with fixtures; fix the doc or the command.
- [Dropping the "COMBINATION INVALID" TSO branch] → Replaced by the "no listed job matches both" check; covered by a spec scenario.
- [Status codes other than `AC` all mean "not executing"] → Includes `AC` variants such as `ACTIVE` in other ZOAU versions? Check fixtures on 1.3.x and 1.4.x.

## Migration Plan

Ship with a major-version changelog fragment describing the new `executions[].return` shape. Rollback is reverting this change; no persisted state.
