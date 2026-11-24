# Design

## Context

On main, `MVSCmd.execute*` (zos_core) allocates DDs through the ZOAU Python API. On the branch, `build_mvscmd_command()` returns a single command string plus a list of temporary items, `_execute_subprocess()` runs it with `shell=True`, and `_cleanup_temp_items()` runs `drm -f`. Inline input became a temporary data set (`mvstmp` name, `dtouch`, `decho`) after the earlier Unix-file approach was found to break ICETOOL with ICE604A (see `ZOS_CORE_INPUTDEFINITION_ANALYSIS.md` and `MIGRATION_PROGRESS.md` on the branch).

## Goals / Non-Goals

**Goals:**
- One builder and one runner used by every MVS utility call.
- Guarantees in the spec: no shell interpretation of caller text, cleanup on every path, loud failure on unsupported DDs.

**Non-Goals:**
- JSON output (`-j`). The branch deliberately omits it because of a ZOAU JSON-parsing memory bug with some programs (DFHCSDUP); text output is parsed as before.
- Retry of empty responses (stays in the callers, see migration changes).

## Decisions

- **Argument vector instead of a shell string.** Build `["mvscmdauth", "--pgm=IDCAMS", "--sysin=TEMP.DSN", ...]` and call `subprocess.run(args, shell=False)`. This removes the B602 findings and the quoting bugs without changing what ZOAU sees. Alternative: keep `shell=True` and `shlex.quote` every value. Rejected: easy to miss one value, and bandit still flags it.
- **Write inline content with `decho` as one literal argument-vector element** (`["decho", content, dsn]`), never interpolated into a shell string. Alternative: quote the content into a command string (branch approach, `replace("'", "'\\''")`). Rejected: content comes from users (CSD scripts, JCL) and escaping is easy to get wrong. Verify on z/OS that `decho` preserves content with embedded newlines and long lines (> 80 columns) as expected.
- **Explicit `dtouch` attributes (`-tseq -rfb -l80`)** rather than relying on defaults, so the temporary data set shape is part of the code, not an assumption about `dtouch` defaults.
- **Cleanup in `try/finally`** around the whole build-run sequence, with the temp list built incrementally so a mid-build failure still cleans up what exists.
- **Return `MVSCmdResponse(rc, stdout, stderr)`** so callers and their existing unit tests keep the same attribute names.

## Risks / Trade-offs

- [60 s hard timeout may be too short for large IDCAMS REPRO, ICETOOL on big VSAM, or DFHCSDUP runs] → Make the timeout a parameter with a documented default; confirm values on a real system.
- [`_execute_subprocess` converts every exception to rc 1] → Keep, but give distinct stderr text for timeout vs. cannot-start, and cover with tests.
- [`mvstmp` missing falls back to a `random` HLQ name (bandit B311, collision risk, may not match the user's HLQ)] → Fail with a clear error instead of inventing a name, or use `secrets`; decide in review.
- [`DatasetDefinition` with no name silently renders `--dd=*`] → Raise instead (spec: "Unsupported DD definitions are rejected").
- [New `subprocess` usage not in `.bandit.baseline`] → Resolve by using argument vectors; baseline the remaining B404/B603/B607 with justification in this change.
- [Authorized vs. unauthorized choice is per call site] → Documented in each migration change; a wrong choice only shows on z/OS.

## Open Questions

- Does any caller depend on mvscmd verbose (`-v`) output format? (The branch always passes `verbose=True`.)
- Should temp data set names use the user's HLQ from `mvstmp` or a collection-specific qualifier for easier orphan cleanup?
