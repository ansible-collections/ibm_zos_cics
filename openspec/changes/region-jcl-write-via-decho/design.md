# Design

## Context

On main `_write_jcl_to_data_set` calls `datasets.write(name, jcl)` and maps `DatasetWriteException` to `MVSExecutionException`. On the branch it runs `decho` through `subprocess.run(shell=True)` after replacing `'` with `'\''` in the content, and a helper `is_member` (`"(" in name`) is defined between import statements in the module.

## Goals / Non-Goals

**Goals:**
- Same data set contents and same execution record, without `zoautil_py`.

**Non-Goals:**
- Changing how JCL is generated or compared (`warm` state comparison uses `dcat`, covered elsewhere).

## Decisions

- **Reuse the shared runner for the call** so timeouts and "cannot start" become an execution entry and a clean failure. Alternative: keep a local `subprocess.run`. Rejected: duplicates the runner and leaves `TimeoutExpired` unhandled.
- **Pass JCL as one argument-vector element to `decho`.** See `mvscmd-subprocess-runner` for why not a shell string.
- **Member check by name pattern, kept next to the other name helpers** (not in the module's import block). `location` is already validated as a data set (with optional member) by argument validation, so a parenthesis check is sufficient; a stricter regex would duplicate that validation.

## Risks / Trade-offs

- [`decho` and `datasets.write` may differ for long lines, trailing newlines, or lines over the data set's record length] → Verify on z/OS with the sample region JCL, including a PDS member and a sequential data set, and compare byte-for-byte with `dcat` output.
- [`decho` on a PDS member that does not yet exist] → Confirm it creates the member; the spec scenario "Member target" covers this.
- [Unit tests mock `_write_jcl_to_data_set`, so none exercise the write] → Add tests that patch the runner.
- [Changing `is_member` semantics from zos_core's stricter regex to `"(" in name`] → Acceptable only because validation runs earlier; add a test that an invalid name fails validation before reaching the write.
