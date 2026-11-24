# Tasks

## 1. Utility call sites

- [ ] 1.1 Migrate `_execute_icetool` in `plugins/module_utils/_icetool.py` to builder and runner (`authorized=False`); verify `grep -n "zos_mvs_raw\|ibm_zos_core" plugins/module_utils/_icetool.py` returns nothing
- [ ] 1.2 Restore `TOOLIN` content to `"COUNT FROM(DD1)"` unless z/OS testing shows the newline is required; verify the unit test asserts the chosen value and a code comment states why
- [ ] 1.3 Migrate `_execute_dfhcsdup` in `_csd.py` and swap the DD classes in `plugins/modules/csd.py`; verify `_run_dfhcsdup`'s rc >= 8 rule is untouched in `git diff main`
- [ ] 1.4 Migrate `_execute_dfhccutl` in `_local_catalog.py`; verify the retry loop in `_run_dfhccutl` is untouched
- [ ] 1.5 Migrate `_execute_dfhrmutl` in `_global_catalog.py`: capture SYSPRINT to standard output, drop `OutputDefinition`, the `datasets`/`exceptions` imports and the `ZOAUImportError` shim; verify `grep -n "zoautil_py\|datasets\.\|exceptions\." plugins/module_utils/_global_catalog.py` returns nothing
- [ ] 1.6 Wrap build-run-cleanup in `try/finally` in each of the four call sites (or use one runner helper that does so); verify a unit test per site where the runner raises still deletes the temp items

## 2. Tests

- [ ] 2.1 Switch `StdinDefinition` and `MVSCmdResponse` imports in `tests/unit/module_utils/test_csd.py`, `test_global_catalog.py` and `tests/unit/modules/test_csd.py` to the collection's modules; verify `grep -rn "ibm_zos_core" tests/unit` returns nothing for these files
- [ ] 2.2 Add one unit test per utility asserting the command's program name, `mvscmd` (not `mvscmdauth`), DD names, and STEPLIB; verify `ansible-test units --python 3.12 tests/unit/module_utils`
- [ ] 2.3 Add a DFHRMUTL test feeding captured SYSPRINT text through `_get_catalog_records`; verify the same fixture passes before and after this change
- [ ] 2.4 Revert unrelated import reordering in the touched files (`from __future__` parentheses, isort grouping); verify `git diff main` hunks in these files are limited to the lines this change owns

## 3. z/OS verification

- [ ] 3.1 Run `tests/integration/targets/cics_data_set` (global, local catalogs) and `cics_csd`; verify all pass
- [ ] 3.2 Run DFHRMUTL against a global catalog with long report lines; verify no truncation and the autostart override and nextstart parse correctly
- [ ] 3.3 Run ICETOOL with and without the trailing newline on `TOOLIN`; record the outcome in the PR and keep the variant that works
