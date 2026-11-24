# Tasks

## 1. Implementation

- [ ] 1.1 Port `_zoau_version_checker.py` from commit `b8a1ee4` only (no import reordering); verify `git diff main -- plugins/module_utils/_zoau_version_checker.py` touches nothing else
- [ ] 1.2 Pad parsed versions to four components before comparison; verify a unit test for `"1.3"` passes and `"1.2.9.9"` fails
- [ ] 1.3 Narrow the broad `except Exception`; verify `bandit -r plugins/module_utils/_zoau_version_checker.py` reports no B110
- [ ] 1.4 Confirm the failure message reaches `fail_json` (callers read `ImportError.msg`) from `DataSet.__init__` and `stop_region`; verify with a unit test that patches `_get_zoau_version` to `None`

## 2. Tests and baseline

- [ ] 2.1 Port the three updated tests in `tests/unit/module_utils/test_zoau_version_checker.py` and add cases for missing command, no version in output, and decorated output; verify `ansible-test units --python 3.12 tests/unit/module_utils/test_zoau_version_checker.py`
- [ ] 2.2 Add `.bandit.baseline` entries (or justified `# nosec`) for the new subprocess use; verify `./bandit.sh` passes for this file
- [ ] 2.3 Run `ansible-test sanity --python 3.12 --test pylint --test pep8 plugins/module_utils/_zoau_version_checker.py`; verify no findings
