# Tasks

## 1. Implementation

- [ ] 1.1 Replace `datasets.write` in `_write_jcl_to_data_set` with a runner call to `decho`, content as a literal argument; verify `grep -n "shell=True\|zoautil_py\|datasets\." plugins/modules/region_jcl.py` returns nothing
- [ ] 1.2 Move the member check next to the other name helpers and remove the `is_member` definition from the import block; verify `ansible-test sanity --python 3.12 --test pylint plugins/modules/region_jcl.py` reports no import-order or E402 findings
- [ ] 1.3 Remove the `ZOAUImportError`, `traceback`, and duplicate `MVSExecutionException` imports; verify `git diff main -- plugins/modules/region_jcl.py` hunks are limited to the write path, member check, and import lines
- [ ] 1.4 Convert timeout and cannot-start into an execution entry plus "Failed to copy JCL content to data set"; verify with unit tests

## 2. Tests

- [ ] 2.1 Add unit tests for `_write_jcl_to_data_set` (success; non-zero rc; exception from runner; JCL with `'`, `"`, `$`, backticks, `&SYSUID`, newlines) with the runner patched at its boundary; verify `ansible-test units --python 3.12 tests/unit/modules/test_region_jcl.py`
- [ ] 2.2 Update the `MVSCmdResponse` import in `tests/unit/modules/test_region_jcl.py`; verify the module's existing tests still pass unchanged otherwise
- [ ] 2.3 Integration on z/OS: run `tests/integration/targets/cics_region_jcl` for sequential and member targets; verify `dcat` of the target equals the generated JCL

## 3. Docs

- [ ] 3.1 If `region_jcl` documentation mentions how JCL is written, update `plugins/doc_fragments/region_jcl.py`; verify `ansible-test sanity --test validate-modules plugins/modules/region_jcl.py` is clean
