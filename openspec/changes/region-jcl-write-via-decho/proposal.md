# Proposal

## Why

`region_jcl` writes the generated startup JCL into a data set or PDS member with ZOAU's Python `datasets.write`, and decides whether a name is a PDS member with `ibm_zos_core`'s `is_member`. Both are small, isolated uses of `ibm_zos_core` and `zoautil_py`, and the ZOAU `decho` command is the direct equivalent.

## What Changes

- Write JCL to the target data set or member with `decho`, recording the same "Copy JCL contents to data set" execution and failing with the same message when it does not succeed.
- Decide "is this a member" inside the collection instead of importing `is_member`.
- Remove the `zoautil_py` and `ibm_zos_core` imports from `plugins/modules/region_jcl.py`.
- Deliver the JCL text to `decho` without any shell interpretation of its content.

## Capabilities

### New Capabilities
- `region-jcl-write`: how generated region JCL is written to its target data set or member.

### Modified Capabilities
<!-- None -->

## Impact

- Code: `plugins/modules/region_jcl.py` (`_write_jcl_to_data_set`, the member check, imports).
- Tests: `tests/unit/modules/test_region_jcl.py` mocks `_write_jcl_to_data_set` entirely, so the write path has no test today; add tests for success, failure, and awkward JCL content.
- Security: the branch builds `decho '<escaped JCL>' '<dsn>'` as a shell string with `shell=True` and a single-quote replace; this change removes that.
- Depends on: `dataset-allocation-and-read-via-zoau-cli` (shared runner usage and import-line pattern), `mvscmd-subprocess-runner`. Source on branch: commit `b8a1ee4`.
