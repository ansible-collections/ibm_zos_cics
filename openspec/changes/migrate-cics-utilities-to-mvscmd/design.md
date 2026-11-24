# Design

## Context

All four utilities use the same pattern on main: build a list of `DDStatement`s, call `MVSCmd.execute`, wrap `rc/stdout/stderr` in an `_execution`. DFHRMUTL differs: SYSPRINT is an `OutputDefinition(record_length=133)` data set read back with ZOAU's Python `datasets.read` and deleted with `datasets.delete`, and the response's `stdout` is replaced by that text. On the branch each `_execute_*` function builds a command, runs it, and cleans up. Parsing code (`_get_catalog_records`, `_get_reason_code`, ICETOOL counting) is untouched.

## Goals / Non-Goals

**Goals:**
- Same parsed results on the same z/OS output.

**Non-Goals:**
- Reworking DFHRMUTL's "non-zero rc but completed" workaround.
- Collapsing the four call sites into a shared helper; they differ enough in retry and result rules that a helper would blur the spec.

## Decisions

- **DFHRMUTL SYSPRINT as `--sysprint=*`.** Removes the last use of the ZOAU Python API and a temp data set. Alternative: keep a record-length-133 temp data set and `dcat` it. Rejected unless the width scenario fails on z/OS; it is the one item verified on a real system before merging.
- **ICETOOL `TOOLIN`: keep `"COUNT FROM(DD1)"` without a trailing newline unless needed.** The branch changed it to `"COUNT FROM(DD1)\n"` as part of the Unix-file-versus-data-set investigation (ICE604A). Now that input is always a data set record, the newline may be unnecessary; the change must say which it is and why, with the z/OS result that shows it.
- **Unauthorized `mvscmd` for all four,** as on main.

## Risks / Trade-offs

- [DFHRMUTL SYSPRINT lines wider than the default width wrap or truncate when written to stdout] → The "Output wider than 80 columns" scenario is a manual verification task; fall back to a 133-column temp data set if it fails.
- [`DatasetDefinition(sdfhload)` with a positional name and no disposition renders as shared; the builder's fallback for a nameless definition used to produce `--dd=*`] → Spec requires an error for nameless DDs; STEPLIB always has a name.
- [`SUBPROCESS_EXIT_MESSAGE` and `DFHRMUTL_PROGRAM_HEADER` checks depend on ZOAU wording that differs by version] → Re-run against ZOAU 1.3.x and 1.4.x.
- [Unit tests that import `StdinDefinition`/`MVSCmdResponse` from `ibm_zos_core` pass only because mocks ignore class identity] → Switch to the internal classes in this change so the tests exercise the real types.
- [`stdout` previously contained only SYSPRINT; now it also carries mvscmd verbose lines] → Compare parser input on z/OS; adjust only if a parser trips.
