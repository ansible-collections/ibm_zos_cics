# Proposal

## Why

`DataSet` validates module parameters with `BetterArgParser` from `ibm_zos_core`, so every provisioning module imports from another collection just to check data set names, volumes, and members. A collection-owned parser removes that import while keeping the validation rules users already experience.

## What Changes

- Add an internal argument parser that validates the z/OS-specific types the collection uses: data set name, data set name with member, volume serial, qualifier, DD name, plus string, integer, boolean, list, dict, and nested options.
- Switch the `BetterArgParser` import in `DataSet` to the internal parser.
- Add parity tests so accepted and rejected inputs match what `ibm_zos_core`'s parser accepted and rejected for the argument definitions this collection builds.

## Capabilities

### New Capabilities
- `arg-validation`: validation and normalization of z/OS-specific module parameters before a module acts on them.

### Modified Capabilities
<!-- None -->

## Impact

- Code: new `plugins/module_utils/_arg_parser.py` (about 400 lines); one import line in `plugins/module_utils/_data_set.py`.
- Tests: new `tests/unit/module_utils/test_arg_parser.py` (the branch ships none).
- User-visible: validation error text may differ from `ibm_zos_core`'s. The spec requires that invalid input is still rejected and the offending argument is named, not that the text is identical.
- Depends on: nothing. Source on branch: commit `b8a1ee4`.
