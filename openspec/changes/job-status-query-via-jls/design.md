# Design

## Context

On main `get_jobs_wrapper(job_id)` returns `job_status(job_id=...)` (zos_core, list of dicts with `job_name`, `job_id`, `ret_code.msg`) and converts `JobFetchException` containing `BGYSC3503E Failed to retrieve job list.` into an empty list. The branch parses `jls -j` JSON (`{"data": {key: {"name", "id", "status"}}}`) with `_parse_jls_response` and checks `BGYSC3503E` on stderr.

## Goals / Non-Goals

**Goals:**
- Same outcomes (success fields and failure messages) as main for the job-ID path.

**Non-Goals:**
- Choosing JSON keys by reading ZOAU docs alone (see risks).
- Changing the module's arguments or return values.

## Decisions

- **Parser tolerant of the key layout, strict on content.** It returns a list of job dicts from `data.values()`. Invalid JSON raises, and the module turns that into a clear failure. The branch's parser returns `[]` on bad JSON, so `get_jobs_wrapper`'s own `try/except` can never fire and the user sees "No jobs found".
- **Status `AC` only.** The branch narrows `"AC" in status` to `status == "AC"`. Retained, but covered by a fixture captured from a real `jls -j` run.
- **Run `jls` without a shell** (argument list).

## Risks / Trade-offs

- [`ZOS_CORE_TO_ZOAU_MAPPING.md` documents the `jls -j` JSON as `job_name`/`job_id`/`ret_code.msg`, while the branch code and its passing integration runs use `name`/`id`/`status`] → Capture real `jls -j` output from ZOAU 1.3.x and 1.4.x as test fixtures and use only what they show; correct or delete the stale doc.
- [Exit code for "no job" is assumed to be non-zero with `BGYSC3503E` in stderr (the branch comment says RC 4)] → Confirm on each supported ZOAU level; match on the message, not the code.
- [Job IDs are 8 characters (`JOB12345`, `J0012345`, `STC...`) but not validated] → Spec requires literal passing; format validation is a separate decision.
- [`jobs_raw: list[dict]` annotation in `main()` is Python 3-only syntax in a module file] → Existing on main; keep, but use a comment-style hint in new code.
