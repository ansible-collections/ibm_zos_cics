## Purpose

Defines how the collection runs the CICS utilities ICETOOL, DFHCSDUP, DFHCCUTL, and DFHRMUTL on the managed node and hands their output to the callers that interpret it.

## ADDED Requirements

### Requirement: CICS utilities run unauthorized with their libraries allocated
The collection SHALL run ICETOOL, DFHCSDUP, DFHCCUTL, and DFHRMUTL as non-authorized programs using `mvscmd`, with the CICS load library allocated to STEPLIB for the three CICS programs and each program's own data sets allocated shared.

#### Scenario: DFHCSDUP against a CSD
- **WHEN** DFHCSDUP is run for CSD `DFH.REGION.DFHCSD` and load library `DFH.CICS.SDFHLOAD`
- **THEN** `mvscmd` is run with STEPLIB set to the load library, DFHCSD set to the CSD shared, SYSIN set to the script, and SYSPRINT and SYSUDUMP captured

#### Scenario: ICETOOL count
- **WHEN** ICETOOL is run for a VSAM data set
- **THEN** the data set is allocated shared as DD1, TOOLIN holds `COUNT FROM(DD1)`, and TOOLMSG, DFSMSG, SYSPRINT, and SHOWDEF are captured

#### Scenario: DFHCCUTL for a local catalog
- **WHEN** DFHCCUTL is run for local catalog `DFH.REGION.DFHLCD`
- **THEN** the catalog is allocated shared as DFHLCD with STEPLIB set to the CICS load library

### Requirement: Utility output is returned to the caller
The collection SHALL return each utility's captured output in the result's standard output, and its program-level diagnostics in standard error, so that existing parsers of those outputs behave as before.

#### Scenario: DFHRMUTL report
- **WHEN** DFHRMUTL ends
- **THEN** its SYSPRINT report text, not a data set name, is in the result's standard output

#### Scenario: Output wider than 80 columns
- **WHEN** DFHRMUTL's report has lines of up to 133 characters
- **THEN** the lines are returned without truncation or wrapping

### Requirement: Inline input is delivered exactly
Inline input for DFHCSDUP SYSIN, DFHRMUTL SYSIN, and ICETOOL TOOLIN SHALL reach the program as the same records the caller supplied, including an empty SYSIN for DFHRMUTL read-only runs.

#### Scenario: Empty DFHRMUTL command
- **WHEN** DFHRMUTL is run with no command to read the current catalog values
- **THEN** SYSIN is allocated and empty, and the program reports the current values

#### Scenario: CSD script from a data set
- **WHEN** DFHCSDUP's input comes from an existing data set instead of inline text
- **THEN** that data set is allocated to SYSIN shared and no temporary input is created

### Requirement: Each utility's result rules are unchanged
The collection SHALL keep the rules each caller applies to the result: DFHCSDUP fails on rc 8 or higher; DFHCCUTL, DFHRMUTL, and ICETOOL retry up to 10 times on unusable output; DFHRMUTL accepts a non-zero rc when the run header is present and the subprocess exit message is in standard error; ICETOOL record counts are read from the report.

#### Scenario: DFHCSDUP warning
- **WHEN** DFHCSDUP ends with rc 4
- **THEN** the call succeeds

#### Scenario: DFHCSDUP error
- **WHEN** DFHCSDUP ends with rc 8
- **THEN** the call fails with a message containing rc 8 and the execution entry

#### Scenario: DFHRMUTL non-zero but completed
- **WHEN** DFHRMUTL ends non-zero, its output contains the program header, and standard error contains the subprocess exit message
- **THEN** the run is treated as successful

### Requirement: Temporary data sets do not outlive the run
Temporary data sets created for inline input or captured output SHALL be deleted after each run, whether it succeeded or failed.

#### Scenario: Failing utility
- **WHEN** DFHCSDUP fails with rc 12
- **THEN** its temporary SYSIN data set is deleted
