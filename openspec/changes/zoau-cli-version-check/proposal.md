# Proposal

## Why

The ZOAU minimum-version check imports `zoautil_py` (and `ibm_zos_core`'s `ZOAUImportError`) just to read `ZOAU_API_VERSION`. The collection is moving to ZOAU command-line tools only, so the check must work without the ZOAU Python API or `ibm_zos_core`. It is also the smallest, most isolated step of the migration, so it goes first.

## What Changes

- Determine the installed ZOAU version by running `zoaversion` instead of importing `zoautil_py.ZOAU_API_VERSION`.
- Keep the minimum supported ZOAU level at 1.3.0.0.
- Tolerate decorated version output (for example `v1.3.0.1 ...`).
- Report a missing `zoaversion` command or an unparseable version as "incompatible ZOAU version".
- Drop the `ibm_zos_core` `ZOAUImportError` import from the version checker.

## Capabilities

### New Capabilities
- `zoau-version-check`: how the collection decides the managed node's ZOAU is new enough to run provisioning modules.

### Modified Capabilities
<!-- None. No spec exists yet; main's behavior is superseded, not amended. -->

## Impact

- Code: `plugins/module_utils/_zoau_version_checker.py`.
- Tests: `tests/unit/module_utils/test_zoau_version_checker.py`.
- Callers (`DataSet.__init__`, `stop_region` module) are unchanged.
- Runtime: managed node needs the `zoaversion` binary on `PATH` (already true wherever ZOAU is installed with `ZOAU_HOME/bin` on `PATH`, as the README requires).
- Depends on: nothing. Source on branch: commit `b8a1ee4`.
