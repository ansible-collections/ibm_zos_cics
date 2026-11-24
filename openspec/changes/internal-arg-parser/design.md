# Design

## Context

`DataSet.get_arg_defs()` copies the module `argument_spec` and swaps some types for `BetterArgParser` types; `validate_parameters()` then calls `BetterArgParser(arg_defs).parse_args(params)`. Only `_data_set.py` imports the parser. The branch implementation (`_arg_parser.py`) re-implements it with the same MVS name regexes and raises `ValueError`.

## Goals / Non-Goals

**Goals:**
- Equivalent accept/reject behavior for the argument definitions the collection builds.

**Non-Goals:**
- Reproducing `ibm_zos_core`'s exact error strings.
- Supporting arg types the collection never builds.

## Decisions

- **Separate from the DD model and runner.** The parser has no coupling to MVS execution, and it is the one place where a swap is safe on its own.
- **Parity proven by tests, not by claim.** Generate the set of argument definitions via `DataSet.get_arg_defs()` for every module, and feed a shared table of valid/invalid values through the new parser. If `ibm_zos_core` is present in the dev environment, an optional comparison test can assert agreement; it is skipped when it is not installed so the collection does not regain a dependency.
- **Keep `ValueError`.** `validate_parameters()` already catches it.

## Risks / Trade-offs

- [Silent divergence from zos_core regexes (for example `-` in later characters of a qualifier; the branch regex requires at least two qualifiers and does not enforce the 44-character total)] → Add boundary tests on qualifier count and total length; compare with zos_core during development and decide whether to enforce 44.
- [Unknown `arg_type` values raise a generic error] → Test that every `arg_type` emitted by `get_arg_defs()` is handled.
- [Parser accepts extra undeclared keys inside nested dicts] → Confirm this matches current behavior; add a test documenting the choice.
