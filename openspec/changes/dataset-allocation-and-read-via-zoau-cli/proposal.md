# Proposal

## Why

Sequential data sets (aux trace A/B, transaction dump A/B, region JCL) are created by running IEFBR14 through `ibm_zos_core`'s `MVSCmd`, and existing JCL is read with `ibm_zos_core`'s `AnsibleModuleHelper.run_command`. ZOAU's `dtouch` and `dcat` do the same jobs directly, with no MVS program or DD statements involved. This is the lowest-risk use of the new runner, so it migrates first, before the harder IDCAMS/LISTDS and CICS utility calls.

## What Changes

- Create sequential data sets with `dtouch -tseq` (record format, record length, block size, primary and secondary space, volumes) instead of IEFBR14.
- A zero exit code with no output now counts as success. The old "retry up to 10 times if the output is empty" loop existed to work around empty `MVSCmd` responses and is removed for this call.
- Read data set content with `dcat` through the shared subprocess runner instead of `AnsibleModuleHelper`.
- Switch the `DatasetDefinition` import to the internal class in the callers that only build sequential allocations (`_data_set.py`, `_aux_trace.py`, `_transaction_dump.py`, `modules/region_jcl.py`).
- **BEHAVIOR NOTE**: only the first volume was honoured by the branch implementation; this change requires all supplied volumes.

## Capabilities

### New Capabilities
- `sequential-data-set-allocation`: creating a sequential data set with the requested attributes.
- `data-set-content-read`: reading the text content of a data set or member.

### Modified Capabilities
<!-- None -->

## Impact

- Code: `plugins/module_utils/_data_set_utils.py` (`_run_iefbr14`, new `_build_dtouch_command`, `_read_data_set_content`, removal of `_execute_iefbr14` and `_execute_command`), import lines in `_data_set.py`, `_aux_trace.py`, `_transaction_dump.py`, `modules/region_jcl.py`.
- Tests: `tests/unit/module_utils/test_dataset_utils.py`, `tests/unit/modules/test_aux_trace.py`, `test_region_jcl.py`, `test_transaction_dump.py` and `tests/unit/module_utils/test_aux_trace.py`, `test_transaction_dump.py` (the branch mocks the runner function itself, so they never see the command; they need command-level assertions).
- User-visible: `executions` entries for sequential creation (name `IEFBR14 - <dd> - Run 1`) keep the same shape; the "IEFBR14 Command output not recognised" failure disappears.
- Depends on: `internal-dd-statement-model`, `mvscmd-subprocess-runner`. Source on branch: commit `b8a1ee4`.
