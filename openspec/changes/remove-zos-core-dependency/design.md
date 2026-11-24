# Design

## Context

After the preceding changes, `grep -rn "ibm_zos_core\|zoautil_py" plugins` should find nothing. The branch still has: unit tests that import `ibm_zos_core` classes (three files, handled in `migrate-cics-utilities-to-mvscmd`); CI workflows that `ansible-galaxy collection install ibm.ibm_zos_core` for lint, sanity, units, and the weekly smoke matrix; the devcontainer; `docs/source/requirements_managed.rst` (says ZOAU is *not* required and points at zos_core's requirements); and integration playbooks that use `ibm.ibm_zos_core.zos_data_set`, `zos_copy`, and `zos_job_query` for set-up.

## Goals / Non-Goals

**Goals:**
- Documentation, CI, and tests agree with the code.
- A test proves modules run without `ibm_zos_core`.

**Non-Goals:**
- Rewriting integration playbook set-up to avoid `ibm_zos_core`. That is test tooling, not a product dependency.
- Version bump or release timing.

## Decisions

- **Keep `ibm_zos_core` as a documented test-only dependency for integration playbooks.** Replacing every set-up task with raw `command` calls is large churn for no user benefit. The local integration output on the branch also shows the cost of that coupling: `csdup_script` fails in test set-up with `zos_copy` reporting a ZOAU shared-library version mismatch, which is unrelated to the collection under test.
- **Replace, don't just delete, `cics_missing_zos_core`.** Its premise (modules must fail when zos_core is absent) is gone, but its mechanism (uninstalling the collection, running playbooks, reinstalling) is exactly the right check for the new promise. Alternative: unit-level import check only. Insufficient: it would not catch a module-level `ansible-galaxy` dependency or a stray module reference.
- **The five root planning documents do not ship as-is.** `MIGRATION_PROGRESS.md` is stale (says 20% and Phase 2-5 not started; the code is done) and contradicts `IMPLEMENTATION_PLAN.md`; `ZOS_CORE_TO_ZOAU_MAPPING.md` documents a `jls` JSON shape the code does not use. Their durable content is captured in these changes' designs. If a ZOAU version compatibility reference is wanted, it belongs under `docs/` after being verified.

## Risks / Trade-offs

- [Removing zos_core from CI could hide a leftover import] → The unit suite and sanity run in an environment without it; a leftover import then fails CI.
- [`PYTHONPATH`/`LIBPATH` guidance in the README may still be needed for ZOAU shared libraries even without the Python API] → Verify on z/OS before deleting any environment variable from the docs; remove only `PYTHONPATH` if nothing needs it.
- [Docs say "ZOAU is not required" today] → Corrected here; confirm with the team that the intent is to require the CLI tools, since that is a stricter statement than the old doc.

## Open Questions

- Delete the planning documents outright, or relocate a verified ZOAU command reference to `docs/`?
- Should the collection version and `galaxy.yml` metadata change with this release (the removal of a runtime requirement is user-visible)?
