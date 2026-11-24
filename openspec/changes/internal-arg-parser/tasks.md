# Tasks

## 1. Implementation

- [ ] 1.1 Add `plugins/module_utils/_arg_parser.py` from commit `b8a1ee4`; verify pylint and pep8 sanity pass for the file
- [ ] 1.2 Change only the `BetterArgParser` import in `plugins/module_utils/_data_set.py` to the internal module; verify `git diff main -- plugins/module_utils/_data_set.py` shows that single import change and no reformatting of other imports
- [ ] 1.3 Enumerate every `arg_type`/`type` value produced by `get_arg_defs()` across all provisioning modules and confirm each is handled; verify with a unit test that iterates the modules' arg specs

## 2. Tests

- [ ] 2.1 Add `tests/unit/module_utils/test_arg_parser.py` covering each spec scenario plus boundaries (single qualifier, 22 and 23 qualifiers, 8- and 9-character qualifier, 8-character member, 6- and 7-character volume); verify `ansible-test units --python 3.12 tests/unit/module_utils/test_arg_parser.py`
- [ ] 2.2 Add a module-level test showing an invalid data set name fails the task without calling any z/OS helper; verify with a mocked `_run_idcams`/`_run_listds` asserted not called
- [ ] 2.3 Run the full unit suite; verify `ansible-test units --python 3.12` passes
