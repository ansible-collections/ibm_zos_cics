# Design

## Context

`_check_zoau_version()` is called from the `DataSet` constructor and from the `stop_region` module. On main it reads the module-level `ZOAU_API_VERSION` imported from `zoautil_py`, wrapped in `ibm_zos_core`'s `ZOAUImportError` so sanity and unit tests pass without ZOAU. See proposal.md for motivation.

## Goals / Non-Goals

**Goals:**
- Same minimum version and same call sites, with no Python-API dependency.

**Non-Goals:**
- Raising the minimum version.
- Feature-gating individual ZOAU commands by version (see `ZOAU_VERSION_COMPATIBILITY_REFERENCE.md` on the branch).

## Decisions

- **Shell out to `zoaversion` with an argument list (no shell).** Safe, no quoting concerns, 10 s timeout. Alternative considered: `zoautil_py` import. Rejected because it is the dependency being removed.
- **Keep the failure type as `ImportError`.** Callers already catch it and call `fail_json(e.msg)`.
- **Component-wise integer list comparison.** Matches the branch implementation.

## Risks / Trade-offs

- [Branch compares unequal-length lists, so `1.3` sorts below `1.3.0.0` and is wrongly rejected] → Pad both lists to four components before comparing (spec scenario "Fewer than four components").
- [Branch's test asserts `str(err.value)` while callers read `e.msg`; both work only because `ImportError(msg)` populates `.msg`] → Keep raising `ImportError` with a single message argument.
- [`except Exception: pass` hides why `zoaversion` failed and trips bandit B110] → Narrow to `(OSError, subprocess.SubprocessError)`.
- [bandit B404/B603/B607 on the new `subprocess` use are not in `.bandit.baseline`] → Update the baseline or add a justified `# nosec` in the same change.
