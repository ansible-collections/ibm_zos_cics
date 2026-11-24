## Purpose

States what a user must install on the controller and on the managed z/OS node for the collection's modules and action plugins to run.

## ADDED Requirements

### Requirement: No dependency on ibm.ibm_zos_core
Every module and action plugin in the collection SHALL run with `ibm.ibm_zos_core` not installed on the controller or the managed node, and the collection metadata SHALL NOT declare it as a dependency.

#### Scenario: Provisioning module without zos_core
- **WHEN** `global_catalog`, `local_catalog`, `csd`, `region_jcl`, or any data set module runs on a node and controller without `ibm.ibm_zos_core`
- **THEN** it completes its task normally

#### Scenario: stop_region without zos_core
- **WHEN** `stop_region` runs without `ibm.ibm_zos_core` installed
- **THEN** it locates, stops or cancels, and waits for the region without referencing any `ibm.ibm_zos_core` module

#### Scenario: Collection metadata
- **WHEN** the collection's `galaxy.yml` is read
- **THEN** it declares no dependency on `ibm.ibm_zos_core`

### Requirement: ZOAU is required as command-line tools only
The managed node SHALL need the ZOAU command-line tools on its `PATH` at version 1.3.0.0 or later, and SHALL NOT need the ZOAU Python API (`zoautil_py`) to be importable.

#### Scenario: Node with ZOAU tools but no Python API
- **WHEN** a module runs on a node where `zoautil_py` cannot be imported but `zoaversion`, `mvscmd`, `mvscmdauth`, `dtouch`, `dcat`, `decho`, `drm`, `jls`, `jcan`, and `opercmd` work
- **THEN** the module completes its task

#### Scenario: ZOAU tools missing
- **WHEN** the ZOAU tools are not on the `PATH`
- **THEN** the module fails with the "incompatible ZOAU version" message from the version check, before changing anything

### Requirement: Documentation states the real requirements
The user documentation SHALL list ZOAU 1.3.0.0 or later (command-line tools) as a managed node requirement, SHALL NOT say ZOAU is optional, and SHALL NOT say `ibm.ibm_zos_core` must be installed.

#### Scenario: Requirements page
- **WHEN** a user reads the managed node requirements
- **THEN** ZOAU is listed as required and `ibm.ibm_zos_core` is not

### Requirement: Unit and sanity tests do not need ibm.ibm_zos_core
Unit tests, sanity tests, and lint SHALL run in an environment where `ibm.ibm_zos_core` is not installed.

#### Scenario: Unit tests in a clean environment
- **WHEN** `ansible-test units` runs in an environment without `ibm.ibm_zos_core`
- **THEN** all tests are collected and pass

#### Scenario: Remaining integration use
- **WHEN** integration playbooks create or delete data sets for set-up using `ibm.ibm_zos_core` modules
- **THEN** that dependency is limited to `tests/integration` and is stated in the developer guide
