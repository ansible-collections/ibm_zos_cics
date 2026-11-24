# Tasks

## 1. Sequential data set creation

- [ ] 1.1 Replace `_run_iefbr14` with a `dtouch`-based implementation and add `_build_dtouch_command` from commit `b8a1ee4`; delete `_execute_iefbr14` and `_get_iefbr14_dds`; verify `grep -rn "iefbr14_dds\|_execute_iefbr14" plugins tests` returns nothing
- [ ] 1.2 Build the command as an argument list, passing all volumes; verify a unit test with two volumes asserts `-V VOL001,VOL002`
- [ ] 1.3 Keep the `IEFBR14 - <dd> - Run 1` execution name and the `RC <n> when creating sequential data set` message; verify unit tests assert both
- [ ] 1.4 Swap the `DatasetDefinition` import to `_dd_statement` in `_data_set.py`, `_aux_trace.py`, `_transaction_dump.py`, and `modules/region_jcl.py` only; verify `git diff main` for those files shows only that import line (no isort-style reformatting)

## 2. Data set read

- [ ] 2.1 Switch `_read_data_set_content` to the shared runner and remove `_execute_command` and the `AnsibleModuleHelper` import; verify `grep -n AnsibleModuleHelper plugins` returns nothing

## 3. Tests

- [ ] 3.1 Update `tests/unit/module_utils/test_dataset_utils.py`: replace the "no response retries 10 times" test with "rc 0 and empty output succeeds", and assert the exact `dtouch` command for each attribute combination and unit; verify `ansible-test units --python 3.12 tests/unit/module_utils/test_dataset_utils.py`
- [ ] 3.2 Update `tests/unit/modules/test_aux_trace.py`, `test_region_jcl.py`, `test_transaction_dump.py`, `tests/unit/module_utils/test_aux_trace.py`, `test_transaction_dump.py` to import `DatasetDefinition` and `MVSCmdResponse` from the collection; verify the full unit suite passes
- [ ] 3.3 Integration on z/OS: run `tests/integration/targets/cics_data_set` (aux trace, transaction dump) and `cics_region_jcl`; verify created data sets match requested attributes via `LISTDS`
- [ ] 3.4 Run `ansible-test sanity --python 3.12 --test pylint --test pep8` on the touched files; verify clean
