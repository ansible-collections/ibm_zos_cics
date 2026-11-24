## Purpose

Defines how the collection creates sequential data sets for CICS auxiliary trace, transaction dump, and region JCL, using ZOAU command-line tools.

## ADDED Requirements

### Requirement: Sequential data sets are created with ZOAU dtouch
The collection SHALL create a sequential data set by running the ZOAU `dtouch` command with data set type sequential and the requested record format, record length, block size, primary space, and secondary space.

#### Scenario: Fully specified data set
- **WHEN** a sequential data set is requested with record format FB, record length 4096, block size 4096, primary 5 and secondary 1 in megabytes
- **THEN** `dtouch` is run for that name with those attributes and the new data set is cataloged

#### Scenario: Space units
- **WHEN** space is requested in K, M, CYL, or TRK
- **THEN** the matching ZOAU unit suffix is used and no unit is silently changed

#### Scenario: Attribute not requested
- **WHEN** an attribute such as secondary space is not supplied
- **THEN** it is omitted from the command and the ZOAU default applies

### Requirement: All requested volumes are honoured
When one or more volumes are requested, the collection SHALL request allocation on all of them.

#### Scenario: Two volumes
- **WHEN** volumes `VOL001` and `VOL002` are requested
- **THEN** both are passed to `dtouch`

#### Scenario: No volume
- **WHEN** no volume is requested
- **THEN** no volume option is passed and SMS or system defaults apply

### Requirement: Creation result is recorded and judged by exit code
The collection SHALL add an entry to the module's `executions` list with name, exit code, standard output, and standard error, SHALL treat exit code 0 as success even when both outputs are empty, and SHALL fail with the recorded executions when the exit code is not 0.

#### Scenario: Success with no output
- **WHEN** `dtouch` exits 0 and prints nothing
- **THEN** the creation succeeds and one execution entry is recorded

#### Scenario: Failure
- **WHEN** `dtouch` exits with a non-zero code
- **THEN** the module fails with a message containing that code, and the execution entry with stdout and stderr is returned to the user

### Requirement: Names are safe to use in the command
A data set name or volume reaching the command SHALL be passed so that shell metacharacters in it are not interpreted.

#### Scenario: Metacharacter in name
- **WHEN** a name contains `;` or a quote
- **THEN** it is passed as one literal argument or rejected by name validation, and no other command runs
