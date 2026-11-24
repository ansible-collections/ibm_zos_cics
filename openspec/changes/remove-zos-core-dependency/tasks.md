# Tasks

## 1. Verify code is clean

- [ ] 1.1 Confirm no leftovers; verify `grep -rn "ibm_zos_core\|zoautil_py\|ZOAUImportError" plugins tests/unit` returns nothing
- [ ] 1.2 Run the unit suite and sanity in an environment without `ibm.ibm_zos_core`; verify `ansible-test units --python 3.12` and `ansible-test sanity --python 3.12` pass

## 2. Integration tests

- [ ] 2.1 Replace `tests/integration/targets/cics_missing_zos_core` with a target that uninstalls `ibm.ibm_zos_core`, runs one provisioning module and `stop_region`, asserts success, and reinstalls; verify the target passes on z/OS
- [ ] 2.2 State in `DEVELOPER_GUIDE.md` that integration playbooks use `ibm.ibm_zos_core` for set-up only; verify the text appears in the integration testing section

## 3. CI and tooling

- [ ] 3.1 Remove the `ibm.ibm_zos_core` install step from `.github/workflows/ansible-lint.yml`, `ansible-sanity.yml`, `ansible-units.yml`; verify each workflow still passes on a PR
- [ ] 3.2 Remove the zos_core matrix axis from `.github/workflows/weekly-smoke.yml` and fix the job names; verify a manual `workflow_dispatch` run passes
- [ ] 3.3 Update `.devcontainer/setup.sh` to stop installing `ibm.ibm_zos_core` unless integration set-up is run from the devcontainer; verify `ansible-test units` works in a rebuilt devcontainer
- [ ] 3.4 Update `.bandit.baseline` for remaining justified findings; verify `./bandit.sh` exits 0
- [ ] 3.5 Do not include the `.devcontainer/setup.sh` `result_format=yaml` change or the GitHub Actions version bumps here; verify they are in separate PRs (commit `8cfa962` is already on `origin/main`)

## 4. Documentation

- [ ] 4.1 Rewrite `docs/source/requirements_managed.rst` (managed node requirements, ZOAU 1.3.0.0+ command-line tools, remove the zos_core references and "ZOAU is not required"); verify `cd docs && make html` builds without warnings
- [ ] 4.2 Update `AGENTS.md` (commands that need `ibm.ibm_zos_core`, the `_check_zoau_version` and `zoautil_py` rules, `BetterArgParser` source, `MVSCmd`-era notes) and `DEVELOPER_GUIDE.md`; verify `grep -n "ibm_zos_core\|zoautil_py\|BetterArgParser" AGENTS.md DEVELOPER_GUIDE.md` shows only the integration-test note
- [ ] 4.3 Fold the `Architecture.md` changes from commit `4c41c1a` in, removing statements that were only true of the intermediate state; verify every file link in the document resolves
- [ ] 4.4 Add changelog fragments in `changelogs/fragments/` (minor change: `ibm.ibm_zos_core` no longer required; breaking change reference to the `stop_region` result shape lives in `stop-region-zoau-cli`); verify `antsibull-changelog lint`
- [ ] 4.5 Resolve the five root planning documents (`IMPLEMENTATION_PLAN.md`, `MIGRATION_PROGRESS.md`, `ZOAU_VERSION_COMPATIBILITY_REFERENCE.md`, `ZOS_CORE_INPUTDEFINITION_ANALYSIS.md`, `ZOS_CORE_TO_ZOAU_MAPPING.md`): remove from the branch or relocate verified content under `docs/`; verify `git ls-files | grep -E "^(IMPLEMENTATION_PLAN|MIGRATION_PROGRESS|ZOAU_VERSION|ZOS_CORE)"` returns nothing

## 5. Final checks

- [ ] 5.1 Run `ansible-lint`, `yamllint -c yamllint.yaml .`, and `./bandit.sh`; verify all pass
- [ ] 5.2 Run the full integration suite on z/OS with ZOAU 1.3.x and 1.4.x; verify no failures other than those caused by test set-up tooling
