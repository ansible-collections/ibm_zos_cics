# Tasks

## 1. Implementation

- [ ] 1.1 Add `plugins/module_utils/_dd_statement.py` from commit `b8a1ee4` with the Apache-2.0 IBM header; verify `ansible-test sanity --python 3.12 --test pylint --test pep8 plugins/module_utils/_dd_statement.py` is clean
- [ ] 1.2 Grep every `DatasetDefinition(`, `StdinDefinition(`, `InputDefinition(`, `OutputDefinition(`, `StdoutDefinition(`, `DDStatement(` call in `plugins/` and confirm each keyword used is supported; verify with a short checklist in the PR description
- [ ] 1.3 Remove unused classes or parameters no caller needs only if the grep in 1.2 shows no use; verify unit tests still pass

## 2. Tests

- [ ] 2.1 Add `tests/unit/module_utils/test_dd_statement.py` covering each spec scenario (name-only data set, allocation attributes retained, empty vs supplied inline content, dataset-backed input, captured output default, output attributes, `is_input`/`is_output`/`is_dataset`); verify `ansible-test units --python 3.12 tests/unit/module_utils/test_dd_statement.py`
- [ ] 2.2 Verify no existing caller was changed: `git diff --stat main` for this change lists only the new module and its test
