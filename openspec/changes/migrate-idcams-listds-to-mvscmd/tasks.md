# Tasks

## 1. IDCAMS and LISTDS

- [ ] 1.1 Replace `_execute_idcams` and `_execute_listds` with builder-and-runner calls (`authorized=True`) and swap `DDStatement`, `StdinDefinition`, `StdoutDefinition` to the internal classes in `plugins/module_utils/_data_set_utils.py`; verify `grep -n "zos_mvs_raw\|MVSCmd\b" plugins/module_utils/_data_set_utils.py` returns nothing
- [ ] 1.2 Restore `" LISTDS '{0}'"` exactly as on main; verify `git diff main -- plugins/module_utils/_data_set_utils.py` does not touch `_run_listds`'s command text
- [ ] 1.3 Leave `_run_idcams`, `_run_listds`, and `_get_data_set_type` bodies untouched; verify `git diff main` shows no change inside them
- [ ] 1.4 Use the same `try/finally` cleanup pattern as the runner so temp data sets are removed when the run raises; verify with a unit test where the runner raises

## 2. Tests

- [ ] 2.1 Add unit tests asserting the command built for IDCAMS and LISTDS (program, `mvscmdauth`, DD names `sysin`/`sysprint` and `systsin`/`systsprt`); verify `ansible-test units --python 3.12 tests/unit/module_utils/test_dataset_utils.py`
- [ ] 2.2 Port `MVSCmdResponse` import changes in `tests/unit/module_utils/test_dataset_utils.py` and the module tests that mock these functions; verify the full unit suite passes
- [ ] 2.3 Integration on z/OS: run `tests/integration/targets/cics_data_set`; verify create, delete, and idempotent re-run results match main
- [ ] 2.4 Compare captured IDCAMS and LISTDS stdout on z/OS between main and this change for one existing and one missing data set; verify the parsers return identical results
