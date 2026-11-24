## Purpose

Defines how the collection runs an MVS program on the managed node using ZOAU command-line tools and returns its exit code and output, without `ibm.ibm_zos_core`.

## ADDED Requirements

### Requirement: Programs run through ZOAU mvscmd or mvscmdauth
The collection SHALL run an MVS program with the ZOAU `mvscmdauth` command when authorization is required and with `mvscmd` otherwise, passing each DD definition as a DD argument and a verbose flag when requested.

#### Scenario: Authorized program
- **WHEN** a program is run with authorization required
- **THEN** `mvscmdauth` is used and `mvscmd` is not

#### Scenario: Unauthorized program
- **WHEN** a program is run without authorization
- **THEN** `mvscmd` is used

#### Scenario: Existing data set DD
- **WHEN** a DD names an existing data set with no disposition
- **THEN** the data set is allocated shared

#### Scenario: New data set DD
- **WHEN** a DD names a data set with `NEW` disposition and space, record, and class attributes
- **THEN** each supplied attribute is passed to the allocation

### Requirement: Inline input is supplied through a temporary MVS data set
The collection SHALL pass inline input content to a program by writing it to a temporary sequential MVS data set (fixed-block, 80-byte records) and allocating that data set to the DD, and SHALL NOT use a Unix file for it.

#### Scenario: Input with content
- **WHEN** a DD has inline content `COUNT FROM(DD1)`
- **THEN** a temporary data set containing that content is allocated to the DD

#### Scenario: Input with special characters
- **WHEN** the content contains single quotes, double quotes, `$`, backticks, or newlines
- **THEN** the data set receives the content exactly as given and nothing in it is interpreted as a command

#### Scenario: Empty input
- **WHEN** the content is empty
- **THEN** an empty temporary data set is allocated and the program sees a DD with zero records

#### Scenario: Write failure
- **WHEN** allocating or writing the temporary data set fails
- **THEN** the run is aborted with an error that includes the underlying message, and any temporary data set already created is deleted

### Requirement: Output is captured as text
The collection SHALL return a DD's output to the caller as part of the command's standard output when the DD is marked for capture.

#### Scenario: SYSPRINT captured
- **WHEN** a DD is defined for output capture
- **THEN** its text is available in the result's standard output

### Requirement: Result carries exit code and text
Each run SHALL yield an exit code, standard output, and standard error, and SHALL NOT raise for a non-zero exit code of the program itself.

#### Scenario: Program fails
- **WHEN** the program ends with a non-zero code
- **THEN** that code and the captured text are returned to the caller

#### Scenario: Command does not finish
- **WHEN** the command does not finish within its time limit
- **THEN** the run returns a non-zero code and standard error states that it timed out

#### Scenario: Command cannot be started
- **WHEN** the ZOAU command is missing or cannot be started
- **THEN** the run returns a non-zero code and standard error states why

### Requirement: Temporary data sets are always removed
After a run, the collection SHALL delete every temporary data set it created for that run, whether the run succeeded, failed, timed out, or was aborted while building the command.

#### Scenario: Successful run
- **WHEN** a program completes with rc 0
- **THEN** its temporary input data sets no longer exist

#### Scenario: Program failure
- **WHEN** a program completes with a non-zero rc
- **THEN** its temporary input data sets no longer exist

#### Scenario: Build aborted midway
- **WHEN** the second of two inline inputs fails to be written
- **THEN** the first one's temporary data set is deleted

### Requirement: Caller-supplied text is not interpreted by a shell
Data set names, volumes, and inline content passed to ZOAU commands SHALL be delivered so that no character in them is interpreted by a shell, so that a crafted value cannot run additional commands.

#### Scenario: Data set name containing shell metacharacters
- **WHEN** a value containing `;`, `$(...)`, backticks, or `'` reaches the runner as a data set name or content
- **THEN** it is passed as a single literal argument and no extra command executes

### Requirement: Unsupported DD definitions are rejected
The collection SHALL fail with a clear error, and SHALL NOT silently substitute a default, when asked to render a DD it cannot express.

#### Scenario: Data set DD with no name
- **WHEN** a data set DD has no data set name
- **THEN** command building fails with an error naming the DD
