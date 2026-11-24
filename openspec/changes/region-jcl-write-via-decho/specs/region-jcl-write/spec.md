## Purpose

Defines how the `region_jcl` module writes generated CICS startup JCL into a sequential data set or a PDS/PDSE member.

## ADDED Requirements

### Requirement: JCL is written with ZOAU decho
The module SHALL write the generated JCL to the target data set or member by running the ZOAU `decho` command, replacing any existing content.

#### Scenario: Sequential target
- **WHEN** JCL is written to `DFH.REGION.DFHSTART`
- **THEN** `decho` is run for that data set and the data set contains the JCL afterwards

#### Scenario: Member target
- **WHEN** JCL is written to `DFH.REGION.JCL(START)`
- **THEN** `decho` is run for that member and the member contains the JCL afterwards

#### Scenario: Existing content
- **WHEN** the target already holds different JCL
- **THEN** it is replaced, not appended to

### Requirement: JCL text is delivered unchanged
The module SHALL deliver the JCL to `decho` exactly as generated, including single quotes, double quotes, `$`, backticks, backslashes, and newlines, and no part of it SHALL be interpreted as a command.

#### Scenario: JCL with quotes and symbols
- **WHEN** the JCL contains `PARM='...'`, `&SYSUID`, and `$` characters
- **THEN** the written data set holds those characters unchanged

### Requirement: Write result is recorded and failure reported
The module SHALL add an execution entry named "Copy JCL contents to data set" with the exit code, standard output, and standard error, and SHALL fail with message "Failed to copy JCL content to data set" including that entry when the exit code is not 0 or the command cannot run.

#### Scenario: Successful write
- **WHEN** `decho` exits 0
- **THEN** one execution entry with rc 0 is recorded and the module continues

#### Scenario: Failed write
- **WHEN** `decho` exits non-zero
- **THEN** the module fails with "Failed to copy JCL content to data set" and returns the execution entry

#### Scenario: Command times out or is missing
- **WHEN** `decho` cannot be started or does not finish in time
- **THEN** the module fails with the same message and an execution entry stating the cause, not an unhandled exception

### Requirement: Member targets are recognised by name
The module SHALL treat a `location` of the form `DATASET(MEMBER)` as a member of a partitioned data set and any other valid name as a sequential data set.

#### Scenario: Member name
- **WHEN** `location` is `DFH.REGION.JCL(START)`
- **THEN** the target is handled as a member

#### Scenario: Plain data set name
- **WHEN** `location` is `DFH.REGION.DFHSTART`
- **THEN** the target is handled as a sequential data set
