## Purpose

Defines how module parameters that name z/OS resources are validated and normalized, so malformed names are rejected before any z/OS command runs.

## ADDED Requirements

### Requirement: Data set names are validated and upper-cased
The collection SHALL accept a data set name made of two to 22 dot-separated qualifiers, each one to eight characters starting with a letter or `$`, `#`, `@` followed by letters, digits, `$`, `#`, `@`, or `-`, and SHALL return it upper-cased. Anything else SHALL be rejected with an error that names the argument.

#### Scenario: Lower-case valid name
- **WHEN** the value `dfh.test.dsn` is validated as a data set name
- **THEN** it is accepted and returned as `DFH.TEST.DSN`

#### Scenario: Qualifier too long
- **WHEN** a qualifier is nine characters long
- **THEN** validation fails and the error names the argument

#### Scenario: Single qualifier
- **WHEN** a name with no dot, such as `DFHTEST`, is validated as a data set name
- **THEN** validation fails

#### Scenario: Member given where only a data set is allowed
- **WHEN** `DFH.TEST(MEM)` is validated as a data set name without member
- **THEN** validation fails

### Requirement: Data set members are validated
Where a member is allowed, the collection SHALL accept `NAME(MEMBER)` with a valid data set name and a member of one to eight characters starting with a letter, `$`, `#`, or `@`, and SHALL return it upper-cased.

#### Scenario: Valid member
- **WHEN** `dfh.jcl(start)` is validated as a data set name with optional member
- **THEN** it is accepted and returned as `DFH.JCL(START)`

#### Scenario: Missing closing parenthesis
- **WHEN** `DFH.JCL(START` is validated
- **THEN** validation fails

#### Scenario: Plain data set accepted
- **WHEN** `DFH.JCL` is validated as a data set name with optional member
- **THEN** it is accepted unchanged

### Requirement: Volume serials are validated
The collection SHALL accept a volume serial of one to six letters, digits, `@`, `#`, or `$`, upper-cased, and reject anything else.

#### Scenario: Valid volume
- **WHEN** `vol001` is validated as a volume
- **THEN** it is returned as `VOL001`

#### Scenario: Seven-character volume
- **WHEN** a seven-character value is validated as a volume
- **THEN** validation fails

### Requirement: Required, absent, and typed values
The collection SHALL fail when a required argument is absent, SHALL pass through absent optional arguments as absent, and SHALL type-check string, integer, boolean, list, and dictionary values, including nested options of a dictionary.

#### Scenario: Missing required argument
- **WHEN** a required argument has no value
- **THEN** validation fails naming the argument

#### Scenario: Nested option invalid
- **WHEN** an option inside a dictionary argument has an invalid data set name
- **THEN** validation fails naming `argument.option`

#### Scenario: Absent optional argument
- **WHEN** an optional argument is not supplied
- **THEN** the validated result contains it as absent without error

### Requirement: Validation failure is surfaced as a module failure
When parameter validation fails, the module SHALL fail the task with the validation message instead of running any z/OS command.

#### Scenario: Bad data set name in a module task
- **WHEN** a module receives an invalid `location` or data set name
- **THEN** the task fails with a message naming the argument and no data set is touched
