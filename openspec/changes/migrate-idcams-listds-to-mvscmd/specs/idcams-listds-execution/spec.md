## Purpose

Defines how the collection runs IDCAMS and LISTDS on the managed node and interprets their results to create, delete, and inspect data sets.

## ADDED Requirements

### Requirement: IDCAMS runs authorized with command input and captured output
The collection SHALL run IDCAMS as an authorized program with the IDCAMS command text as its SYSIN input and its SYSPRINT output captured.

#### Scenario: Define a VSAM data set
- **WHEN** a DEFINE command is run for `DFH.REGION.DFHGCD`
- **THEN** IDCAMS is run with `mvscmdauth`, the DEFINE text as SYSIN, and SYSPRINT returned in standard output

#### Scenario: Command text with quotes and parentheses
- **WHEN** the command includes single quotes and parentheses
- **THEN** IDCAMS receives it unchanged

### Requirement: LISTDS runs through IKJEFT01 authorized
The collection SHALL run `LISTDS '<name>'` by running IKJEFT01 as an authorized program with the command as SYSTSIN input and SYSTSPRT captured.

#### Scenario: Data set exists
- **WHEN** LISTDS is run for an existing data set and ends with rc 0
- **THEN** the data set is reported as existing with its organization taken from the output

#### Scenario: Data set not cataloged
- **WHEN** LISTDS ends with rc 8 and the output says `NOT IN CATALOG`
- **THEN** the data set is reported as not existing

#### Scenario: Member not found
- **WHEN** LISTDS ends with rc 4 and the output says `MEMBER NAME NOT FOUND`
- **THEN** the data set member is reported as not existing

### Requirement: Unrecognized output is retried, then fails
For IDCAMS and LISTDS, when the output does not contain the data set name, the collection SHALL retry up to 10 times and then fail with a message saying the output was not recognized, returning all attempts in `executions`.

#### Scenario: Output never contains the name
- **WHEN** ten consecutive runs return output without the data set name
- **THEN** the module fails with "output not recognised" and ten execution entries

#### Scenario: Second attempt recognized
- **WHEN** the first run's output lacks the name and the second's contains it
- **THEN** processing continues with the second result and two executions are recorded

### Requirement: IDCAMS results are interpreted as before
The collection SHALL treat an IDCAMS DELETE that ends with rc 8 for an entry-not-found as success, a DEFINE that ends with rc 12 for a duplicate name as success, and any other non-zero rc as failure with the executions returned.

#### Scenario: Delete of an absent data set
- **WHEN** DELETE returns rc 8 and the output says the entry was not found
- **THEN** the call succeeds without error

#### Scenario: Define of an existing data set
- **WHEN** DEFINE returns rc 12 and the output reports a duplicate name in the catalog
- **THEN** the call succeeds without error

#### Scenario: Other failure
- **WHEN** DEFINE returns rc 16
- **THEN** the module fails with a message containing rc 16 and the executions
