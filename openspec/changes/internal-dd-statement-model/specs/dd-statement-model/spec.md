## Purpose

Describes the data sets and inline content handed to an MVS program, in terms owned by this collection, so MVS utilities can be run without `ibm.ibm_zos_core`.

## ADDED Requirements

### Requirement: Data set DDs carry allocation attributes
The model SHALL represent a data set DD with its name and, when allocating, its disposition, primary and secondary space with units, record format, record length, block size, directory blocks, data set type, volumes, and SMS storage, data, and management classes.

#### Scenario: Existing data set referenced by name
- **WHEN** a data set DD is created with only a name
- **THEN** it identifies that data set and carries no allocation attributes

#### Scenario: New data set with attributes
- **WHEN** a data set DD is created with a name, `NEW` disposition, space, and record attributes
- **THEN** every supplied attribute is retained and available to the command builder

### Requirement: Inline input DDs carry text content
The model SHALL represent inline program input (SYSIN-style and tool-input-style) as text content, and SHALL treat absent content as empty text.

#### Scenario: Inline content supplied
- **WHEN** an inline input DD is created with text
- **THEN** the exact text is available unmodified

#### Scenario: No content supplied
- **WHEN** an inline input DD is created without content
- **THEN** its content is the empty string

#### Scenario: Input taken from an existing data set
- **WHEN** an input DD is created with a data set name instead of content
- **THEN** it refers to that data set and has no inline content to write

### Requirement: Captured output DDs
The model SHALL represent program output the caller wants returned, and output DDs with explicit data set attributes.

#### Scenario: Output captured to the caller
- **WHEN** a captured-output DD is created with default settings
- **THEN** it is marked to return its content to the caller

#### Scenario: Output with attributes
- **WHEN** an output DD is created with record length 133
- **THEN** the record length is retained

### Requirement: Named DD container
The model SHALL associate each DD definition with a DD name and expose whether the definition is an input, an output, or a data set.

#### Scenario: Classify a DD
- **WHEN** a DD named `sysprint` wraps a captured-output definition
- **THEN** it reports as an output and not as an input
