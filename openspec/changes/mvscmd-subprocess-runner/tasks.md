# Tasks

## 1. Result type, runner, and cleanup

- [ ] 1.1 Add `MVSCmdResponse`, the subprocess runner, and the cleanup helper to `plugins/module_utils/_response.py` from commit `b8a1ee4`, without the unrelated `from __future__` reformatting; verify `git diff main -- plugins/module_utils/_response.py` shows only these additions
- [ ] 1.2 Run commands as argument lists with `shell=False`; verify `bandit -r plugins/module_utils/_response.py` reports no B602
- [ ] 1.3 Give timeout and cannot-start distinct stderr messages and make the timeout a parameter; verify unit tests assert each message
- [ ] 1.4 Make cleanup tolerate already-deleted items and never raise; verify a unit test where `drm` fails still returns normally

## 2. Command builder

- [ ] 2.1 Add `plugins/module_utils/_mvscmd_builder.py` from commit `b8a1ee4`; verify pylint and pep8 sanity pass
- [ ] 2.2 Return an argument list instead of a joined string; verify unit tests for `mvscmd` vs `mvscmdauth`, existing data set (shared), new data set with attributes, captured output
- [ ] 2.3 Allocate temp input data sets with explicit `-tseq -rfb -l80`, and pass content to `decho` as a literal argument, not through a shell string; verify a unit test with content containing `'`, `"`, `$`, backticks, and newlines reaches `decho` unchanged
- [ ] 2.4 Build and run inside `try/finally` so partially created temp data sets are removed; verify a test where the second inline write fails and the first temp is deleted
- [ ] 2.5 Raise on a data set DD without a name and on unknown DD types instead of rendering `--dd=*`; verify unit tests
- [ ] 2.6 Remove the `random` HLQ fallback in `create_temp_dataset_name` or replace it with a hard failure; verify bandit reports no B311
- [ ] 2.7 Delete the dead `_write_temp_file` references and docstring claims that `-j` is used; verify `grep -n "_write_temp_file\|-j" plugins/module_utils/_mvscmd_builder.py` finds nothing stale

## 3. Tests, baseline, docs

- [ ] 3.1 Add `tests/unit/module_utils/test_mvscmd_builder.py` and `tests/unit/module_utils/test_response.py` covering every spec scenario with `_execute_subprocess`/`subprocess.run` mocked at the boundary (not the runner function itself); verify `ansible-test units --python 3.12 tests/unit/module_utils`
- [ ] 3.2 Update `.bandit.baseline` for any justified remaining B404/B603/B607; verify `./bandit.sh` shows no HIGH findings for these files
- [ ] 3.3 Describe the builder and runner in `Architecture.md` (only the modules added here); verify the file links resolve
- [ ] 3.4 Manual check on z/OS: run IDCAMS and ICETOOL through the builder with inline input; verify rc 0 and no leftover temp data sets under the test HLQ
