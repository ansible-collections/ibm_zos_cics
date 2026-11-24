# Design

## Context

On main `_run_iefbr14` builds a `DDStatement` with a zos_core `DatasetDefinition` (disposition NEW, `CATALOG`/`DELETE` normal/conditional disposition) and runs IEFBR14 via `MVSCmd.execute`, retrying up to 10 times while stdout and stderr are both empty. `_read_data_set_content` calls `dcat` through `AnsibleModuleHelper.run_command`. The branch replaces both with `dtouch` and the shared runner.

## Goals / Non-Goals

**Goals:**
- Same data sets, same attributes, same executions shape.

**Non-Goals:**
- Changing IDCAMS-based VSAM creation (separate change).
- Using `dtouch` JSON output (`-j` is 1.3.1.0+ only; the minimum supported version is 1.3.0.0).

## Decisions

- **`dtouch` instead of IEFBR14.** One command, no DD, no temp data sets, catalogs on create. Alternative: keep IEFBR14 via `mvscmd` with an internal DD. Rejected: more moving parts for the same result.
- **Drop the retry loop for allocation.** It compensated for empty `MVSCmd` responses; `dtouch` returns a reliable exit code. Alternative: keep the loop. Rejected: it would retry a successful no-output `dtouch` ten times.
- **Keep the execution name `IEFBR14 - <dd> - Run 1`.** Users and integration tests may match on it. Renaming is a separate, deliberate break.
- **Pass all volumes** (`dtouch -V` takes a comma-separated list per `ZOAU_VERSION_COMPATIBILITY_REFERENCE.md`).
- **Conditional disposition `DELETE` has no `dtouch` equivalent.** `dtouch` allocates and catalogs in one step, so an abend cannot leave a half-created entry the way a JCL step could. Documented, not emulated.

## Risks / Trade-offs

- [Branch builds `dtouch` as a shell string with names in single quotes] → Use an argument list (see `mvscmd-subprocess-runner`).
- [Branch uses only `volumes[0]`] → Use all volumes (spec scenario "Two volumes").
- [`ZOS_CORE_TO_ZOAU_MAPPING.md` says dtouch is a "feature addition in ZOAU 1.4.0.0" while the minimum is 1.3.0.0] → Confirm `dtouch -tseq -r -l -B -s -e -V` all exist on 1.3.0.0 on a real system before merging.
- [Existing unit tests patch `_execute_subprocess`, which is also what `dcat` and every `mvscmd` call use, so they cannot tell which command ran] → Assert on the command passed to the mock in the new tests.
- [Block size and record length defaults (`4096`) differ in effect from IEFBR14's DCB defaults] → Confirm with a `LISTDS` after creation in the z/OS integration run.

## Open Questions

- Should `dtouch`'s own error text be surfaced in the `msg`, not only in `executions`?
