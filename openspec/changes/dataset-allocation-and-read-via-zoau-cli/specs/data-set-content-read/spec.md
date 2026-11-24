## Purpose

Defines how the collection reads the existing text content of a data set or member, used to compare current region JCL with the JCL a task would generate.

## ADDED Requirements

### Requirement: Content is read with ZOAU dcat
The collection SHALL read a data set or data set member's content by running the ZOAU `dcat` command and returning its standard output unchanged.

#### Scenario: Read a sequential data set
- **WHEN** content of `DFH.REGION.DFHSTART` is requested and `dcat` exits 0
- **THEN** the standard output is returned as the content

#### Scenario: Read a member
- **WHEN** content of `DFH.JCL(START)` is requested
- **THEN** the member is read and its text returned

### Requirement: Read is recorded and failure is reported
Each read SHALL add an execution entry named for the data set. A non-zero exit code SHALL fail with that execution included.

#### Scenario: Data set cannot be read
- **WHEN** `dcat` exits non-zero
- **THEN** the module fails and the execution entry with stdout, stderr, and rc is returned

### Requirement: Name is not interpreted by a shell
The data set name SHALL be passed to `dcat` so that shell metacharacters in it are not interpreted.

#### Scenario: Quote in name
- **WHEN** a name contains a single quote
- **THEN** it is delivered as a literal argument or rejected by name validation, and no other command runs
