# Design

## Context

Both calls pass `StdinDefinition(cmd)` for input and `StdoutDefinition()` for output, authorized. Result handling in `_run_idcams` and `_run_listds` is unchanged by the branch except for LISTDS's command text. See `mvscmd-subprocess-runner` for how DDs become a command.

## Goals / Non-Goals

**Goals:**
- Identical observable results to main for IDCAMS and LISTDS on a given ZOAU level.

**Non-Goals:**
- Replacing IDCAMS with `dtouch`/`drm` equivalents (VSAM needs IDCAMS).
- Changing retry counts or result parsing.

## Decisions

- **Keep the retry loop.** It still protects against empty or truncated output and is unrelated to which API runs the program.
- **Keep the command text byte-for-byte.** The branch changes `" LISTDS '{0}'"` to `"LISTDS '{0}'"`. On main the leading space may be there on purpose (TSO SYSTSIN conventions, or an artifact of how zos_core wrote the record). Absent evidence, this change reverts it; if testing on z/OS shows the unspaced command is needed, the spec's "SYSTSIN input" requirement still holds and the reason goes in a code comment.

## Risks / Trade-offs

- [LISTDS leading space removed on the branch without explanation] → Keep main's text unless a z/OS run proves otherwise; the unit test asserts the exact text.
- [`mvscmd -v` verbose output may add lines to stdout and could alter name matching or LISTDS parsing] → Compare captured stdout between zos_core and the new path on a real system; adjust parsers only if they differ.
- [IDCAMS stdout now arrives via `--sysprint=*`, so output ordering with the program's own messages may differ] → Same comparison as above.
- [Empty SYSIN/SYSTSIN data sets are created for each call and deleted afterwards] → Covered by runner cleanup tests; verify no orphan temp data sets after a failing IDCAMS run.

## Open Questions

- Is `mvscmdauth` available to the Ansible user on all supported managed nodes, or does it require extra profile access that `ibm_zos_core`'s Python API did not?
