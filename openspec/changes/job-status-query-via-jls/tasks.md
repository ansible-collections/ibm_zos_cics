# Tasks

## 1. Implementation

- [ ] 1.1 Replace `job_status` and `JobFetchException` use in `plugins/modules/stop_region.py` with a `jls -j` runner call and a job-list parser from commit `b8a1ee4`; verify `grep -n "zoautil_py\|ibm_zos_core\|ZOAUImportError" plugins/modules/stop_region.py` returns nothing
- [ ] 1.2 Make the parser raise on invalid JSON and map that, other `jls` failures, timeouts, and cannot-start to `fail_json` messages; verify unit tests for each spec scenario
- [ ] 1.3 Run `jls` with an argument list and no shell; verify `bandit -r plugins/modules/stop_region.py` reports no B602
- [ ] 1.4 Revert the unrelated `main()` rewrite, or move it to its own PR; verify `git diff main -- plugins/modules/stop_region.py` does not touch `def main`

## 2. Tests and fixtures

- [ ] 2.1 Capture real `jls -j` output for an active job, an ended job, and an unknown job on ZOAU 1.3.x and 1.4.x; store them under `tests/unit/helpers/` as fixtures; verify the parser tests use them
- [ ] 2.2 Update `tests/unit/modules/test_stop_region.py` fixtures to those real keys; verify `ansible-test units --python 3.12 tests/unit/modules/test_stop_region.py`
- [ ] 2.3 Correct the `jls` JSON example in `ZOS_CORE_TO_ZOAU_MAPPING.md` or remove the document from the PR; verify the example matches the captured fixture

## 3. Integration

- [ ] 3.1 Run `tests/integration/targets/cics_start_stop` playbooks that stop by job ID only; verify job name and status are reported and an unknown ID fails with `No jobs found with id`
