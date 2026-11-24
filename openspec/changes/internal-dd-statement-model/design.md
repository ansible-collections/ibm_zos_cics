# Design

## Context

`ibm_zos_core.module_utils.dd_statement` classes are imported in `_data_set.py`, `_data_set_utils.py`, `_csd.py`, `_global_catalog.py`, `_local_catalog.py`, `_icetool.py`, `_aux_trace.py`, `_transaction_dump.py`, `modules/csd.py`, `modules/region_jcl.py` and several unit tests.

## Goals / Non-Goals

**Goals:**
- Drop-in constructor compatibility for the attributes this collection actually uses.

**Non-Goals:**
- Full parity with every zos_core DD feature (concatenation, `DataDefinition` subclasses it never uses).
- Wiring the classes into any caller (that is the runner and migration changes).

## Decisions

- **Separate, unused-until-later change.** The classes cannot be swapped in before the runner is migrated, because `ibm_zos_core`'s `MVSCmd.execute` only accepts its own classes. Adding them first keeps this PR to one new file plus tests.
- **Plain classes with comment-style type hints**, per `AGENTS.md`. Alternative: dataclasses. Rejected to stay consistent with the codebase's comment-style type hints (`AGENTS.md`).

## Risks / Trade-offs

- [Attributes the zos_core classes had that this collection never uses are silently dropped] → The spec limits the contract to attributes used by the collection; a grep of callers is a task.
- [Docstring-only `type=` shadows the builtin in the constructor] → Accepted for zos_core signature compatibility; document in the class.
- [No tests on the branch] → This change owns them.
