## Purpose

Defines how the collection verifies that the ZOAU installation on a managed node meets the minimum supported version before any provisioning work is attempted.

## ADDED Requirements

### Requirement: ZOAU version is read from the ZOAU command-line tools
The collection SHALL determine the installed ZOAU version by running the ZOAU `zoaversion` command, and SHALL NOT require the ZOAU Python API (`zoautil_py`) or the `ibm.ibm_zos_core` collection to be importable.

#### Scenario: Version at or above the minimum
- **WHEN** `zoaversion` reports a version greater than or equal to 1.3.0.0
- **THEN** the version check succeeds and the module continues

#### Scenario: Version below the minimum
- **WHEN** `zoaversion` reports a version lower than 1.3.0.0
- **THEN** the check fails with an "incompatible ZOAU version" message that states the minimum supported version

#### Scenario: Version command unavailable
- **WHEN** `zoaversion` is not on the path, exits non-zero, or times out
- **THEN** the check fails with the same "incompatible ZOAU version" message

### Requirement: Version output is parsed tolerantly
The collection SHALL extract the dotted version number from `zoaversion` output even when it carries a prefix or trailing text, and SHALL compare it numerically component by component against the minimum.

#### Scenario: Decorated version string
- **WHEN** `zoaversion` prints `v1.3.0.1 extra-text`
- **THEN** the version is read as 1.3.0.1 and accepted

#### Scenario: Fewer than four components
- **WHEN** `zoaversion` prints a version with fewer than four numeric components that is not below the minimum, such as `1.3`
- **THEN** missing components are treated as zero and the version is judged against 1.3.0.0, not rejected for being shorter

#### Scenario: Output with no version number
- **WHEN** `zoaversion` exits zero but prints no dotted number
- **THEN** the check fails with the "incompatible ZOAU version" message

### Requirement: Version check runs before module work
Provisioning modules and the `stop_region` module SHALL run the version check before performing any z/OS operation, and SHALL fail the task with the check's message when it fails.

#### Scenario: Module started on an old ZOAU
- **WHEN** a provisioning module starts on a node whose ZOAU is below the minimum
- **THEN** the task fails without creating, modifying, or deleting any data set
