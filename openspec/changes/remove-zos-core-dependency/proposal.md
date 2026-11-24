# Proposal

## Why

Once every call has moved to ZOAU command-line tools, the collection no longer needs `ibm.ibm_zos_core` at runtime, but the repository still tells users and CI that it does. Finishing the migration means the code, the docs, CI, and the tests all say the same thing, and a test proves it.

## What Changes

- Replace the `cics_missing_zos_core` integration target (which asserts that provisioning modules fail when `ibm_zos_core` is absent) with a check that they work when it is absent.
- Update the managed node requirements: ZOAU command-line tools on `PATH` (1.3.0.0 or later) are required; the ZOAU Python API and the `ibm_zos_core` managed node requirements are not.
- Stop installing `ibm.ibm_zos_core` in CI workflows and the devcontainer for unit tests, sanity, and lint; keep it only where integration playbooks use its modules for set-up and tear-down.
- Update `AGENTS.md`, `DEVELOPER_GUIDE.md`, `Architecture.md`, and release notes; add a changelog fragment announcing the removed requirement.
- Decide the fate of the five planning documents added at the repository root (see design.md).

## Capabilities

### New Capabilities
- `collection-dependencies`: what a user must have installed on the controller and the managed node for the collection to work.

### Modified Capabilities
<!-- None -->

## Impact

- Code: none expected; this change only removes leftovers (`grep` for `ibm_zos_core`, `zoautil_py`, `ZOAUImportError`).
- Tests: delete `tests/integration/targets/cics_missing_zos_core`, add its replacement.
- Docs: `docs/source/requirements_managed.rst` (lines about zos_core managed node requirements and "ZOAU is not required"), `README.md`, `DEVELOPER_GUIDE.md`, `AGENTS.md`, `Architecture.md`, `docs/source/release_notes.rst`.
- CI/tooling: `.github/workflows/ansible-lint.yml`, `ansible-sanity.yml`, `ansible-units.yml`, `weekly-smoke.yml`, `.devcontainer/setup.sh`.
- Depends on: all other changes in this series. Source on branch: commits `b8a1ee4` (test target removal) and `4c41c1a` (Architecture.md).
