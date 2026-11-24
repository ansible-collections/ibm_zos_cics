# Proposal

## Why

When `stop_region` is given only a job ID, its module resolves the job's name and run state with `ibm_zos_core`'s `job_status()` and handles ZOAU's `JobFetchException` for the "no such job" case. Both depend on `zoautil_py`. The ZOAU `jls` command returns the same facts as JSON, so the module can work with a command-line call and a small parser. This change is the module half of `stop_region`; the action plugin half depends on the parser it introduces.

## What Changes

- The `stop_region` module queries `jls -j <job id>` and parses its JSON for job name, job ID, and status.
- Status `AC` is reported as `EXECUTING`; anything else as `NOT_EXECUTING`.
- A job-not-found response from `jls` (non-zero exit with message `BGYSC3503E`) becomes the module's clean "No jobs found with id <id>" failure, as before.
- Unparseable `jls` output and other `jls` failures become module failures with a message, not a Python traceback, and not "no job found".
- Remove the `ibm_zos_core` and `zoautil_py` imports from `plugins/modules/stop_region.py`.

## Capabilities

### New Capabilities
- `job-status-query`: determining a job's name and whether it is executing from its job ID.

### Modified Capabilities
<!-- None -->

## Impact

- Code: `plugins/modules/stop_region.py` (`get_jobs_wrapper`, new job-list parser, `main`, imports).
- Tests: `tests/unit/modules/test_stop_region.py` (fixture keys change from `job_name/job_id/ret_code.msg` to the keys `jls -j` actually emits on the target ZOAU levels).
- Doc: none; the module's `RETURN` for the job-ID lookup (`job_name`, `job_status`) is unchanged. The `executions` documentation belongs to the action plugin change.
- Out of scope: the branch also rewrote `def main(): if __name__ == '__main__': ...` to call the module directly. It is unrelated to this migration; submit it separately or drop it.
- Depends on: `zoau-cli-version-check`. Source on branch: commit `b8a1ee4`.
