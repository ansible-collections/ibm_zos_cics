# Tasks

## 1. Action plugin

- [ ] 1.1 Port `_execute_remote_cmd`, `execute_jls_cmd`, the `opercmd` call, and the parsing helpers from commit `b8a1ee4` into `plugins/action/stop_region.py`; verify `grep -n "zos_tso_command\|zos_operator\|ibm_zos_core" plugins/action/stop_region.py` returns nothing
- [ ] 1.2 Quote `job_name`, `job_id`, `sdtran`, and the operator command before building any remote shell string; verify unit tests where each contains `;`, `$(...)`, backticks, and quotes
- [ ] 1.3 Restore the single-status-entry behavior during the wait loop; verify a unit test with 40 polls leaves one wait entry in `executions`
- [ ] 1.4 Remove the unused `JLS_ID_COMMAND` and the `job_id` branch of `execute_jls_cmd`; verify `grep -rn JLS_ID_COMMAND plugins tests` returns nothing
- [ ] 1.5 Confirm unchanged messages for multiple running jobs, job not found, console errors, cancel failure, and timeout; verify unit tests assert the exact text

## 2. Module documentation and changelog

- [ ] 2.1 Update the `executions[].return` documentation in `plugins/modules/stop_region.py` (`rc`, `stdout`, `stderr`, `cmd`) and the `cancel` mode description (`jcan`); verify `ansible-test sanity --python 3.12 --test validate-modules plugins/modules/stop_region.py` is clean
- [ ] 2.2 Add a breaking-change fragment under `changelogs/fragments/` describing the new `executions[].return` shape and the removal of the `ibm_zos_core` requirement for `stop_region`; verify `antsibull-changelog lint` passes

## 3. Tests

- [ ] 3.1 Replace `get_tso_status_response` and `get_operator_shutdown_response` in `tests/unit/helpers/stop_action_helper.py` with fixtures captured from real `jls -j` and `opercmd -j` runs on ZOAU 1.3.x and 1.4.x; verify `ansible-test units --python 3.12 tests/unit/action tests/unit/modules/test_stop_region.py`
- [ ] 3.2 Add tests for each spec scenario not already covered (name only with none executing, name and ID no match, cancel via `jcan`, SDTRAN options, timeout); verify coverage by listing scenario names in the test docstrings
- [ ] 3.3 Update `stop_args.yml` and `repeatable_tasks/stop_region.yml` assertions to the new shape; verify the cics_start_stop target passes on z/OS for normal, immediate, cancel, name-only, ID-only, and name-and-ID
- [ ] 3.4 Run two concurrent `stop_region` tasks as the same user on z/OS; verify neither fails on console name collision, or document the limitation
