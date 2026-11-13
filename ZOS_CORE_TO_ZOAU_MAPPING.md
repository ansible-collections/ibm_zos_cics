# IBM zos_core to ZOAU Direct Calls Mapping

This document identifies all usage of `ansible_collections.ibm.ibm_zos_core` in the codebase and maps them to their equivalent ZOAU shell utility calls.

## Critical Issue: Action Plugin Dependencies

**IMPORTANT**: The `stop_region` action plugin has a problematic dependency on zos_core **modules** (not just utilities):
- **plugins/action/stop_region.py** calls `ibm.ibm_zos_core.zos_tso_command` (line 238)
- **plugins/action/stop_region.py** calls `ibm.ibm_zos_core.zos_operator` (line 245)

These are full module invocations with a looser API contract, making them difficult to replace directly.

### Recommended Solution

**Move TSO and Operator functionality into the stop_region module itself** to eliminate the cross-collection module dependency:

1. Add new parameters to `stop_region` module to support job status queries:
   - `query_only`: Boolean flag to only query job status without stopping
   - Return job name and status when querying

2. Replace action plugin's calls to `zos_tso_command` with direct ZOAU calls:
   - Use subprocess calls to `jls` command
   - Parse TSO STATUS command output directly

3. Replace action plugin's calls to `zos_operator` with direct operator commands:
   - Use subprocess to call `opercmd` directly
   - Or use ZOAU's operator command utilities

This approach maintains the same user-facing API while eliminating the zos_core module dependencies.

---

## Summary

The collection uses the following components from ibm_zos_core:
1. **MVSCmd** - For executing MVS programs with DD statements
2. **DD Statement classes** - For defining dataset allocations
3. **job_status** - For checking job status
4. **is_member** - For checking if a dataset is a member
5. **BetterArgParser** - For argument parsing
6. **AnsibleModuleHelper** - For running shell commands
7. **ZOAUImportError** - For import error handling

---

## 1. MVSCmd.execute() and MVSCmd.execute_authorized()

### Usage Locations

#### plugins/module_utils/_data_set_utils.py
- **Function**: `_execute_idcams()` (line 82)
  - **Program**: IDCAMS
  - **Parameters**: pgm="IDCAMS", dds=[sysin, sysprint], verbose=True, debug=False
  - **Authorization**: execute_authorized
  - **ZOAU Equivalent**: `mvscmdauth --pgm=IDCAMS --sysin=<content> --sysprint=STDOUT`

- **Function**: `_execute_listds()` (line 98)
  - **Program**: IKJEFT01
  - **Parameters**: pgm="IKJEFT01", dds=[systsin, systsprt], verbose=True, debug=False
  - **Authorization**: execute_authorized
  - **ZOAU Equivalent**: `mvscmdauth --pgm=IKJEFT01 --systsin=<content> --systsprt=STDOUT`

- **Function**: `_execute_iefbr14()` (line 263)
  - **Program**: IEFBR14
  - **Parameters**: pgm="IEFBR14", dds=[ddname with DatasetDefinition], verbose=True, debug=False
  - **Authorization**: execute (non-authorized)
  - **Purpose**: Create sequential datasets
  - **ZOAU Equivalent**: `dtouch` command (simpler than mvscmd)
    - Shell: `dtouch -tseq -l<reclen> -b<blksize> -rfb <dataset_name>`

#### plugins/module_utils/_global_catalog.py
- **Function**: `_execute_dfhrmutl()` (line 132)
  - **Program**: DFHRMUTL
  - **Parameters**: pgm="DFHRMUTL", dds=[steplib, dfhgcd, sysin, sysprint], verbose=True, debug=False
  - **Authorization**: execute (non-authorized)
  - **ZOAU Equivalent**: `mvscmd --pgm=DFHRMUTL --steplib=<sdfhload> --dfhgcd=<location> --sysin=<content> --sysprint=<temp_ds>`

#### plugins/module_utils/_icetool.py
- **Function**: `_execute_icetool()` (line 89)
  - **Program**: ICETOOL
  - **Parameters**: pgm="ICETOOL", dds=[sysprint, dd1, toolmsg, dfsmsg, showdef, toolin], verbose=True, debug=False
  - **Authorization**: execute (non-authorized)
  - **ZOAU Equivalent**: `mvscmd --pgm=ICETOOL --sysprint=STDOUT --dd1=<dataset>,SHR --toolmsg=STDOUT --dfsmsg=STDOUT --showdef=STDOUT --toolin=<content>`

#### plugins/module_utils/_csd.py
- **Function**: `_execute_dfhcsdup()` (line 59)
  - **Program**: DFHCSDUP
  - **Parameters**: pgm="DFHCSDUP", dds=[steplib, dfhcsd, sysprint, sysudump, sysin], verbose=True, debug=False
  - **Authorization**: execute (non-authorized)
  - **ZOAU Equivalent**: `mvscmd --pgm=DFHCSDUP --steplib=<sdfhload>,SHR --dfhcsd=<dataset>,SHR --sysprint=STDOUT --sysudump=STDOUT --sysin=<content>`

#### plugins/module_utils/_local_catalog.py
- **Function**: `_execute_dfhccutl()` (line 56)
  - **Program**: DFHCCUTL
  - **Parameters**: pgm="DFHCCUTL", dds=[steplib, sysprint, sysudump, dfhlcd], verbose=True, debug=False
  - **Authorization**: execute (non-authorized)
  - **ZOAU Equivalent**: `mvscmd --pgm=DFHCCUTL --steplib=<sdfhload> --sysprint=STDOUT --sysudump=STDOUT --dfhlcd=<dataset>,SHR`

---

## 2. DD Statement Classes

### DatasetDefinition, StdinDefinition, StdoutDefinition, InputDefinition, OutputDefinition, DDStatement

**Usage Locations**: Multiple files across module_utils and modules

**Purpose**: Define dataset allocations for MVS programs

**ZOAU Equivalent**: DD statement parameters in `mvscmd` command line:
- `--ddname=<dataset_name>,<disposition>`
- `--ddname=<content>` for inline data (SYSIN)
- `--ddname=*` for STDOUT capture (SYSPRINT)
- Space allocation handled via IEFBR14 or IDCAMS before use

---

## 3. job_status()

**Usage Location**: plugins/modules/stop_region.py (line 250, 363)

**Purpose**: Check if a job is running

**Parameters**: Job name/ID

**ZOAU Equivalent**: `jls` command with JSON output
- Shell: `jls -j '/IBMUSER/JOBNAME'`
- Parse JSON to check status field

---

## 4. is_member()

**Usage Location**: plugins/modules/region_jcl.py (line 190)

**Purpose**: Check if a dataset reference is a member of a PDS

**Parameters**: Dataset name (format: DATASET.NAME(MEMBER))

**ZOAU Equivalent**: Parse dataset name for parentheses, or use `dls <dataset>` to list members

---

## 5. BetterArgParser

**Usage Location**: plugins/module_utils/_data_set.py (line 24)

**Purpose**: Parse and validate module arguments

**ZOAU Equivalent**: Not applicable - this is Ansible-specific argument parsing, not a ZOAU function

**Implementation**: Internal `_arg_parser.py` module with same validation logic

---

## 6. AnsibleModuleHelper

**Usage Location**: plugins/module_utils/_data_set_utils.py (line 12, 272)

**Function**: `run_command()` (line 273)

**Purpose**: Execute shell commands (specifically `dcat` command)

**Command Used**: `dcat '<dataset_name>'` (line 278)

**ZOAU Equivalent**: Direct subprocess call to `dcat` command

---

## 7. ZOAUImportError

**Usage Locations**:
- plugins/module_utils/_zoau_version_checker.py (line 7)
- plugins/module_utils/_global_catalog.py (lines 18-19, 26-27)
- plugins/modules/region_jcl.py (lines 212-213, 220)
- plugins/modules/stop_region.py (line 252)

**Purpose**: Handle import errors for zoautil_py gracefully

**ZOAU Equivalent**: Not applicable - this is error handling for ZOAU imports

---

## 8. zoautil_py Python API Usage (TO BE REPLACED)

**Strategy**: Replace ALL zoautil_py Python API calls with shell command subprocess calls for clean interface and version control.

### datasets.write()
- **Location**: plugins/modules/region_jcl.py, line 701
- **Purpose**: Write JCL content to dataset
- **Current**: `datasets.write(data_set_name, jcl)`
- **Replace with**: `decho` command via subprocess
- **Shell equivalent**: `decho "<content>" "<dataset>"`

### datasets.read()
- **Location**: plugins/module_utils/_global_catalog.py, line 139
- **Purpose**: Read temporary SYSPRINT dataset
- **Current**: `datasets.read(sysprint.name)`
- **Replace with**: `dcat` command via subprocess
- **Shell equivalent**: `dcat "<dataset>"`

### datasets.delete()
- **Location**: plugins/module_utils/_global_catalog.py, line 140
- **Purpose**: Delete temporary dataset
- **Current**: `datasets.delete(sysprint.name)`
- **Replace with**: `drm` command via subprocess
- **Shell equivalent**: `drm "<dataset>"`

### zoautil_py.exceptions.JobFetchException
- **Location**: plugins/modules/stop_region.py, line 255
- **Purpose**: Handle job fetch errors
- **Current**: Exception handling for Python API
- **Replace with**: Parse stderr from `jls` command subprocess

### ZOAU_API_VERSION
- **Location**: plugins/module_utils/_zoau_version_checker.py, line 10
- **Used by**: _data_set.py (line 78), stop_region.py (line 286)
- **Purpose**: Check ZOAU version >= 1.3.0.0
- **Current**: `from zoautil_py import ZOAU_API_VERSION`
- **Replace with**: `zoaversion` command via subprocess
- **Shell equivalent**: `zoaversion` or `zoaversion -j` for JSON output

---

## 9. Action Plugin Module Dependencies (Critical)

### plugins/action/stop_region.py

This action plugin has dependencies on zos_core **modules** (not just utilities), which have looser API contracts:

#### zos_tso_command Module
- **Line**: 238
- **Usage**: `self._execute_module(module_name="ibm.ibm_zos_core.zos_tso_command", module_args={"commands": command})`
- **Purpose**: Execute TSO STATUS commands to query job status
- **Commands Used**:
  - `STATUS <jobname>` - Get all jobs with a name
  - `STATUS <jobname>(<jobid>)` - Get specific job by name and ID

**ZOAU Equivalent**:
- Use subprocess to call `jls` command and parse output
- Command: `jls -j '/IBMUSER/JOBNAME'`
- Parse JSON output for job status

#### zos_operator Module
- **Line**: 245
- **Usage**: `self._execute_module(module_name="ibm.ibm_zos_core.zos_operator", module_args={"cmd": command})`
- **Purpose**: Issue operator commands (MODIFY, etc.) to CICS region
- **Commands Used**:
  - `MODIFY <jobname>,CEMT PERFORM SHUTDOWN`
  - `MODIFY <jobname>,CEMT PERFORM SHUTDOWN IMMEDIATE`

**ZOAU Equivalent**:
- Use subprocess to call operator console commands directly
- Command: `opercmd "<operator_command>"`
- Example: `opercmd -j "MODIFY JOBNAME,CEMT PERFORM SHUTDOWN"`

### Recommended Refactoring

**Option 1: Move functionality to stop_region module** (Recommended)
1. Add job query capability to stop_region module itself
2. Add operator command capability to stop_region module
3. Action plugin becomes a thin orchestration layer using only the stop_region module

**Option 2: Create internal utility functions in action plugin**
1. Replace `execute_zos_tso_cmd()` with direct ZOAU `jls` subprocess calls
2. Replace `execute_zos_operator_cmd()` with direct `opercmd` subprocess calls
3. Keep all logic in action plugin but remove zos_core module dependencies

**Option 1 is recommended** as it:
- Provides cleaner separation of concerns
- Makes the module more self-contained
- Reduces action plugin complexity
- Maintains backward compatibility

---

## ZOAU Command Version Compatibility

This section documents the ZOAU shell commands used and their compatibility between ZOAU 1.3.x and 1.4.x.

### mvscmd - MVS Command Executor (Non-Authorized)

**Versions**: Stable across all ZOAU 1.3.x and 1.4.x releases ✓

**Changes**: Only bug fixes across versions - no feature changes

**Used for**: IEFBR14, DFHRMUTL, ICETOOL, DFHCSDUP, DFHCCUTL

**Syntax**:
```bash
mvscmd [OPTION]* --pgm=<program_name> [--ddname=<value>,[options]]*
```

**Key Options**:
- `-p=<name>, --pgm=<name>` - Program to run
- `--steplib=<dataset>` - Dataset to search for program
- `--<ddname>=<value>,[options]*` - DD statement definitions
- `-j, --json` - JSON output (available 1.3.1.0+)
- `-v, --verbose` - Verbose messages
- `-d, --debug` - Debug mode with retained temp datasets

**DD Statement Options**:
- `new` - Create dataset with suboptions (blksize, lrecl, recfm, primary, secondary, etc.)
- `old/excl` - Exclusive allocation
- `mod` - Modification mode
- `shr` - Shared allocation

**Compatibility**: ✓ No differences between versions - safe to use all features

---

### mvscmdauth - MVS Command Executor (Authorized)

**Versions**: Stable across all ZOAU 1.3.x and 1.4.x releases ✓

**Changes**: Only bug fixes across versions - no feature changes

**Used for**: IDCAMS, IKJEFT01 (authorized programs)

**Syntax**:
```bash
mvscmdauth [OPTION]* --pgm=<program_name> [--ddname=<value>,[options]]*
```

**Key Difference from mvscmd**: Runs programs with authorization (APF-authorized)

**All Options**: Identical to `mvscmd` - see mvscmd section above for complete option list

**Common Usage Patterns**:

**IDCAMS** (Dataset operations):
```bash
mvscmdauth --pgm=IDCAMS \
  --sysin="DEFINE CLUSTER(...)" \
  --sysprint=* \
  -j
```

**IKJEFT01** (TSO commands like LISTDS):
```bash
mvscmdauth --pgm=IKJEFT01 \
  --systsin="LISTDS 'MY.DATASET'" \
  --systsprt=* \
  -j
```

**Compatibility**: ✓ No differences between versions - safe to use all features

---

### dtouch - Dataset Creation

**Versions**: Feature addition in ZOAU 1.4.0.0

**Syntax**:
```bash
dtouch [OPTIONS] <DATASET>
```

**Common Options (Both Versions)**:
- `-t <DATASET_TYPE>` - Type: ESDS, KSDS, LARGE, LDS, LIBRARY, PDS, PDSE, SEQ (default: PDSE)
- `-s <PRIMARY_SPACE>` - Primary space (default: 100 tracks)
- `-e <SECONDARY_SPACE>` - Secondary space (default: 1/10 of primary)
- `-l <LOGICAL_RECORD_LENGTH>` - Record length in bytes
- `-B <BLOCK_SIZE>` - Block size
- `-r <RECORD_FORMAT>` - Format: F, FB, VB, FBA, VBA, U, FBS, VBS (default: FB)
- `-b <DIRECTORY_BLOCKS>` - Directory blocks for PDS (default: 5)
- `-k <KEY_LENGTH>:<KEY_OFFSET>` - For KSDS datasets
- `-V <VOLUMES>` - Comma-separated volume serials
- `-u <DEVICE_UNIT>` - Device unit name
- `-c <STORAGE_CLASS>` - SMS storage class
- `-D <DATA_CLASS>` - SMS data class
- `-m <MANAGEMENT_CLASS>` - SMS management class
- `-F <SPACE_FORMAT>` - ALX, CONTIG, or MXIG
- `-j` - JSON output (available 1.3.1.0+)
- `-v` - Verbose output

**ZOAU 1.4.0.0 Addition**:
- `-C <AVERAGE_BLOCK_LENGTH>` - Average block length for BLK suffix in space allocation
  - **⚠️ DO NOT USE** - Not available in ZOAU 1.3.x
  - Must be combined with `-s` and `-e` options using BLK suffix
  - Example: `-s 1000BLK -e 100BLK -C 4096`
- `-s` and `-e` options support new BLK suffix to request space in block units
  - **⚠️ DO NOT USE BLK suffix** - Not available in ZOAU 1.3.x

**Compatibility**:
- ✓ All ZOAU 1.3.x options work in 1.4.x
- ⚠️ **AVOID** using `-C` option or BLK suffix to maintain 1.3.x compatibility
- ✓ Use standard suffixes: K/KB, M/MB, G/GB, C/CYL, T/TRK (compatible with all versions)

---

### dcat - Dataset Content Reader

**Versions**: ⚠️ Behavior change in ZOAU 1.4.0.0

**Status**: Already in use via `AnsibleModuleHelper.run_command()` in `_data_set_utils.py:278`

**Current Usage**:
```python
command = "dcat '{0}'".format(data_set_name)
rc, stdout, stderr = _execute_command(command)
```

**ZOAU 1.4.0.0 Behavior Change**:
- **Null bytes (0x00)**: Always converted to space characters before printing
- **Other unprintable characters**: Converted to spaces before printing unless `-b` (binary) argument is used
- **Impact**: May affect reading datasets with binary or unprintable content
- **Rationale**: Prevents terminal corruption from control characters

**Compatibility Assessment**:
- ✓ Current usage should be compatible (reading text datasets like SYSPRINT)
- ✓ CICS datasets typically contain printable text
- ⚠️ If binary data handling is needed, use `-b` flag: `dcat -b '<dataset>'`
- ⚠️ Test with datasets containing unprintable characters if concerned

**Replacement Strategy**: Continue using direct subprocess call (no zos_core dependency)

---

### opercmd - Operator Command Executor

**Versions**: Stable across all ZOAU 1.3.x and 1.4.x releases ✓

**Changes**: Only bug fixes and improvements - no breaking changes

**Purpose**: Execute z/OS operator commands (replaces `zos_operator` module)

**Syntax**:
```bash
opercmd [OPTIONS] OPERATOR-COMMAND
```

**Key Options**:
- `-c CONSOLE` - Console suffix (0-9999, default: 0000)
- `-T TIMEOUT` - Timeout in centiseconds (default: 100 = 1 second)
- `-j` - JSON output
- `-J` - Pretty JSON output
- `-t` - Terse output (command response only)
- `-p` - Preserve case (default: uppercase)
- `-v` - Verbose output
- `-w` - Always wait for full timeout period

**Console Naming**: Generated as `<first4chars_of_userid><4digit_suffix>`
- Example: User "ZOAUSER" with `-c 0` → Console "ZOAU0000"
- Required for concurrent opercmd invocations with same user ID

**Usage for stop_region**:
```bash
# Normal shutdown
opercmd -j "MODIFY JOBNAME,CEMT PERFORM SHUTDOWN"

# Immediate shutdown
opercmd -j "MODIFY JOBNAME,CEMT PERFORM SHUTDOWN IMMEDIATE"

# With SDTRAN
opercmd -j "MODIFY JOBNAME,CEMT PERFORM SHUTDOWN SDTRAN(CESD)"
```

**Compatibility**: ✓ No differences between versions - safe to use all features

---

### decho - Write to Dataset

**Versions**: Stable across all ZOAU 1.3.x and 1.4.x releases ✓

**Changes**: Only bug fixes - no feature changes

**Purpose**: Write text content to datasets (replaces `datasets.write()`)

**Syntax**:
```bash
decho [OPTIONS] "text" <DATASET>
```

**Key Options**:
- `-a` - Append to dataset instead of overwriting
- `-f` - Force open in DISP=SHR mode (default: DISP=OLD)
- `-v` - Verbose output
- `-d` - Debug messages

**Usage for region_jcl**:
```bash
# Write JCL to dataset (overwrites)
decho "//JOBCARD JOB..." "MY.JCL.DATASET"

# Append to dataset
decho -a "//STEP1 EXEC..." "MY.JCL.DATASET"
```

**Compatibility**: ✓ No differences between versions - safe to use all features

---

### drm - Delete Dataset

**Versions**: Feature addition in ZOAU 1.4.1.0

**Purpose**: Delete datasets (replaces `datasets.delete()`)

**Syntax**:
```bash
drm [OPTIONS] [<dataset_pattern>]+
```

**Common Options (Both Versions)**:
- `-f` - Don't issue message if dataset doesn't exist
- `-F` - Force deletion of non-empty GDG
- `-n` - Uncatalog but don't scratch from VTOC
- `-v` - Verbose - message for each deleted dataset
- `-d` - Debug messages

**ZOAU 1.4.1.0 Addition**:
- `-p` - Purge non-VSAM datasets (force deletion despite retention period)
  - **⚠️ DO NOT USE** - Not available in ZOAU 1.3.x or 1.4.0.x

**Usage for _global_catalog**:
```bash
# Delete temporary dataset
drm -f "TEMP.SYSPRINT.DATASET"

# Delete with verbose output
drm -v -f "TEMP.DATASET"
```

**Compatibility**:
- ✓ All ZOAU 1.3.x options work in 1.4.x
- ⚠️ **AVOID** using `-p` option to maintain 1.3.x compatibility

---

### zoaversion - ZOAU Version Information

**Versions**: Stable across all ZOAU 1.3.x and 1.4.x releases ✓

**Changes**: Minor improvements to health check (`-c`) - no breaking changes

**Purpose**: Get ZOAU version and installation information (replaces `ZOAU_API_VERSION`)

**Syntax**:
```bash
zoaversion [OPTIONS]
```

**Key Options**:
- `-b` - Print build information (default: on)
- `-c` - Check ZOAU installation and print diagnostic report
- `-j` - Display output in JSON format (available 1.3.2.0+)
- `-v` - Verbose output
- `-d` - Debug information

**Output Format**:
```
2025/08/21 14:44:11 CUT v1.4.0.0 5242fbe2 8327 HAL5140 1535 9096771a
```

**Format Structure**: `YYYY/MM/DD HH:MM:SS TIMEZONE vX.Y.Z.W <build_hash> <build_number> <PTF> <other_info>`

**Version Extraction**:
```bash
# Extract version from field 3, remove 'v' prefix
zoaversion | awk '{print $3}' | sed 's/^v//'
```

**Output**: `1.4.0.0`

**Compatibility**: ✓ No differences between versions - safe to use all features

---

### jls - Job Listing

**Versions**: Stable across all ZOAU 1.3.x and 1.4.x releases ✓

**Changes**: New fields added in 1.3.x and 1.4.x (executiontime, system, subsystem, etc.) but core functionality unchanged

**Purpose**: List and query job information (replaces `job_status()` and TSO STATUS commands)

**Syntax**:
```bash
jls [OPTIONS] '[/owner][/job]'
```

**Key Options**:
- `-j` - JSON output format
- `-J` - Pretty JSON output
- `-l` - Print additional fields (may be slow)
- `-o <field_list>` - Specify output fields
- `-v` - Verbose with header
- `-d` - Debug information

**JSON Output Format**:
```json
{
  "data": {
    "JOBXXXXX": {
      "job_name": "MYREG01",
      "job_id": "JOB12345",
      "owner": "IBMUSER",
      "status": "ACTIVE",
      "ret_code": {"msg": "AC"}
    }
  },
  "meta": {...}
}
```

**Usage for stop_region**:
```bash
# Query by job name
jls -j '/IBMUSER/MYREG01'

# Query by job ID
jls -j '//JOB12345'

# Query specific fields
jls -j -o "job_name,job_id,status,ret_code" '/IBMUSER/MYREG01'
```

**Status Values**:
- `AC` or `ACTIVE` - Job is executing
- Other values indicate job is not executing

**Compatibility**: ✓ No differences between versions - safe to use all features

---

## Output Format Stability and Parsing Considerations

**CRITICAL**: When parsing command output (stdout, stderr, rc), version differences in output format can break parsing logic.

### JSON Output Availability by Version

**IMPORTANT**: Not all commands support JSON in all versions. Check availability before using `-j` flag.

| Command | JSON Support | Available Since | Notes |
|---------|--------------|-----------------|-------|
| **mvscmd** | ✓ `-j` | 1.3.1.0 | Not in 1.3.0.x |
| **mvscmdauth** | ✓ `-j` | 1.3.1.0 | Not in 1.3.0.x |
| **jls** | ✓ `-j`, `-J` | Unknown | Version not documented |
| **opercmd** | ✓ `-j`, `-J` | Unknown | Version not documented |
| **dtouch** | ✓ `-j` | 1.3.1.0 | Not in 1.3.0.x |
| **zoaversion** | ✓ `-j` | 1.3.2.0 | Not in 1.3.0.x or 1.3.1.x |
| **dcat** | ✓ `-j`, `-J` | Unknown | Version not documented |
| **decho** | ✗ No JSON | N/A | Writes to dataset (no output) |
| **drm** | ✗ No JSON | N/A | Deletes datasets (minimal output) |

**Recommendation for Maximum Compatibility**:
- ✓ **Use JSON** for: mvscmd, mvscmdauth, jls, opercmd (available in target versions)
- ⚠️ **Avoid JSON** for: dtouch, zoaversion (not available in early 1.3.x)
- ✗ **No JSON** for: decho, drm (never supported)

### Commands with Stable Output Formats

**mvscmd and mvscmdauth**:
- ✓ Return code: Stable (reflects MVS program return code)
- ✓ stdout: Stable (DD statement output, typically SYSPRINT)
- ✓ stderr: Stable (error messages with consistent BGYSC* message IDs)
- ✓ JSON output (`-j`): Available from 1.3.1.0+, stable structure
- **Parsing strategy**: **Use JSON output for reliable parsing** - safe in 1.3.1.0+

**decho**:
- ✓ Return code: Stable (0=success, 8=error)
- ✓ stdout: Minimal output, stable
- ✓ stderr: Error messages with consistent BGYSC* message IDs
- **Parsing strategy**: Safe to check return code only

**drm**:
- ✓ Return code: Stable (0=success, non-zero=error)
- ✓ stdout: Stable (deletion messages with `-v`)
- ✓ stderr: Error messages with consistent BGYSC* message IDs
- **Parsing strategy**: Safe to check return code and parse error messages

**opercmd**:
- ✓ Return code: Stable (0=success, non-zero=error)
- ✓ stdout: Operator command response (format depends on z/OS, not ZOAU)
- ✓ stderr: Error messages with consistent BGYSC* message IDs
- ✓ JSON output (`-j`, `-J`): Available (version unknown), stable structure
- **Parsing strategy**: Use JSON output for reliable parsing

**zoaversion**:
- ✓ Return code: Stable (0=success)
- ✓ stdout: Version information in consistent format
- ⚠️ JSON output (`-j`): Only available in 1.3.2.0+
- **Parsing strategy**:
  - **For 1.3.0.x and 1.3.1.x**: Parse text output
  - **For 1.3.2.0+**: Can use JSON output for structured parsing
  - **Recommendation**: Parse text output for maximum compatibility

**jls**:
- ✓ Return code: Stable (0=success, non-zero=error)
- ⚠️ stdout: New fields added in newer versions (executiontime, system, subsystem, etc.)
- ✓ JSON output (`-j`, `-J`): Available (version unknown), stable core fields
- **Parsing strategy**:
  - ✓ **Use JSON output (`-j`) for reliable parsing**
  - ✓ Parse core fields: job_name, job_id, owner, status, ret_code
  - ⚠️ New fields may appear but won't break parsing of existing fields

### Commands with Output Format Changes

**dcat**:
- ✓ Return code: Stable (0=success, non-zero=error)
- ⚠️ **stdout: BEHAVIOR CHANGE in 1.4.0.0**
  - **1.3.x**: Unprintable characters passed through as-is
  - **1.4.0.0+**: NULL bytes and unprintable characters converted to spaces
  - **Impact**: Content may differ between versions
- ✓ stderr: Error messages with consistent BGYSC* message IDs
- ✓ JSON output: Available (version unknown)
- **Parsing strategy**:
  - ✓ Safe for text datasets (SYSPRINT, JCL, etc.)
  - ⚠️ Use `-b` flag if binary data must be preserved
  - ⚠️ Don't rely on exact byte-for-byte output matching across versions

**dtouch**:
- ✓ Return code: Stable (0=success, non-zero=error)
- ✓ stdout: Minimal output, stable
- ✓ stderr: Error messages with consistent BGYSC* message IDs
- ⚠️ JSON output (`-j`): Only available in 1.3.1.0+
- **Parsing strategy**:
  - **For 1.3.0.x**: Check return code only
  - **For 1.3.1.0+**: Can use JSON output
  - **Recommendation**: Check return code only for maximum compatibility

### Recommended Parsing Patterns

**Return Code Checking** (All commands):
```python
rc, stdout, stderr = subprocess_run(command)
if rc != 0:
    # Handle error - stderr contains BGYSC* message
    raise Exception(f"Command failed: {stderr}")
```

**JSON Output Parsing** (ONLY for commands with JSON in target versions):
```python
# Safe for: mvscmd, mvscmdauth, jls, opercmd (in 1.3.1.0+)
rc, stdout, stderr = subprocess_run(command + " -j")
if rc == 0:
    data = json.loads(stdout)
    # Parse structured data - stable across versions

# NOT safe for: dtouch (needs 1.3.1.0+), zoaversion (needs 1.3.2.0+)
```

**Text Output Parsing** (For maximum compatibility):
```python
rc, stdout, stderr = subprocess_run(command)
if rc == 0:
    # For dcat: Content may have unprintable chars converted to spaces in 1.4.0+
    # For zoaversion: Parse text output
    # For dtouch: Check return code only (no useful stdout)
    # For decho/drm: Check return code only
```

**Error Message Parsing** (All commands):
```python
# ZOAU error messages follow pattern: BGYSC####E message text
if "BGYSC" in stderr:
    # Extract message ID and text for specific error handling
    # Message IDs are stable across versions
```

### Version-Specific Parsing Considerations

**Commands Safe for JSON Parsing in Target Versions (1.3.1.0+)**:
- **mvscmd/mvscmdauth**: Use `-j` flag - available from 1.3.1.0
- **jls**: Use `-j` flag - version unknown but assumed available
  - Core fields: `job_name`, `job_id`, `owner`, `status`, `ret_code`
  - Additional fields added over time (1.3.2.0+: job_type, 1.3.4.0+: executiontime, etc.)
  - **Strategy**: Parse only core fields, ignore unknown fields for forward compatibility
- **opercmd**: Use `-j` flag - version unknown but assumed available

**Commands Requiring Version Checks for JSON**:
- **dtouch**: JSON only in 1.3.1.0+ (not 1.3.0.x)
  - **Strategy**: Check return code only for maximum compatibility
- **zoaversion**: JSON only in 1.3.2.0+ (not 1.3.0.x or 1.3.1.x)
  - **Strategy**: Parse text output for maximum compatibility

**Commands Without JSON Support**:
- **dcat**: Has JSON support but version unknown
  - 1.3.x: May contain NULL bytes and unprintable characters
  - 1.4.0.0+: NULL bytes and unprintable characters converted to spaces
  - **Strategy**: For text datasets (SYSPRINT, etc.), both versions work. For binary data, use `-b` flag
- **decho**: No JSON - writes to dataset (minimal output)
  - **Strategy**: Check return code only
- **drm**: No JSON - deletes datasets (minimal output)
  - **Strategy**: Check return code only

---

## Implementation Strategy

### Phase 1: DD Statement Replacement (Foundation) ✅ COMPLETE
Create internal classes/functions to build mvscmd parameters from dataset definitions without depending on zos_core DD classes.

**Benefits of doing this first**:
- Establishes the foundation for all MVS program execution
- Self-contained, no external dependencies
- Can be tested independently

**Key Changes**:
1. Create internal `DatasetDefinition` class with same parameters
2. Create internal `DDStatement` builder functions
3. Create helper functions for StdinDefinition, StdoutDefinition, etc.

### Phase 2: MVSCmd Replacement (Core Functionality)
Replace all `MVSCmd.execute()` and `MVSCmd.execute_authorized()` calls with direct subprocess calls to `mvscmd` utility.

**Benefits of doing this second**:
- Uses the DD statement foundation from Phase 1
- Eliminates the bulk of zos_core Python API dependencies
- Demonstrates that Python API dependency is eliminated for data set operations
- All data set modules become independent

**Key Changes**:
1. Build mvscmd command line from DD statements
2. Handle authorization flag (--auth)
3. Parse return code, stdout, stderr from subprocess
4. Handle temporary datasets for STDOUT/SYSPRINT

**Affected Modules** (can be done incrementally):
- `_data_set_utils.py`:
  - IDCAMS → `mvscmdauth --pgm=IDCAMS`
  - IKJEFT01 → `mvscmdauth --pgm=IKJEFT01`
  - IEFBR14 → **`dtouch` command** (simpler than mvscmd)
  - `dcat` → Already using direct command via AnsibleModuleHelper
- `_global_catalog.py` - DFHRMUTL → `mvscmd --pgm=DFHRMUTL`
- `_icetool.py` - ICETOOL → `mvscmd --pgm=ICETOOL`
- `_csd.py` - DFHCSDUP → `mvscmd --pgm=DFHCSDUP`
- `_local_catalog.py` - DFHCCUTL → `mvscmd --pgm=DFHCCUTL`

**Note**: IEFBR14 can use the simpler `dtouch` command instead of mvscmd, as it's only used for creating sequential datasets.

### Phase 3: Simple Utility Function Replacement
Replace simple utility functions that don't require module calls.

**Benefits of doing this third**:
- Quick wins after major refactoring
- Low risk changes
- Further reduces zos_core footprint

**Key Changes**:
- Replace `is_member()` with string parsing (check for parentheses in dataset name)
- Replace `AnsibleModuleHelper.run_command()` with direct subprocess calls
- Replace `BetterArgParser` with standard Ansible argument parsing (or keep if needed)

### Phase 4: zoautil_py Python API Replacement
Replace all zoautil_py Python API calls with shell command subprocess calls.

**Key Changes**:
- Replace `datasets.write()` with `decho` subprocess
- Replace `datasets.read()` with `dcat` subprocess
- Replace `datasets.delete()` with `drm` subprocess
- Replace `ZOAU_API_VERSION` with `zoaversion` subprocess

### Phase 5: Stop Region Refactoring (Final, Most Complex)
**Done last** to eliminate remaining cross-collection module dependencies.

**Benefits of doing this last**:
1. **Demonstrates Python API elimination**: Phases 1-4 prove all data set operations work without zos_core Python APIs
2. **Builds on proven patterns**: Can reuse subprocess patterns from Phase 2
3. **Isolated complexity**: Action plugin refactoring is complex and can be done independently
4. **Incremental value**: Collection is already mostly independent after Phase 4

**Two Implementation Options**:

**Option A: Direct ZOAU calls in action plugin** (Simpler, Recommended)
1. Replace `execute_zos_tso_cmd()` with direct `jls` subprocess calls
2. Replace `execute_zos_operator_cmd()` with subprocess `opercmd` calls
3. Replace `job_status()` in module with `jls` subprocess

**Option B: Enhanced stop_region module** (More comprehensive)
1. Add `query_job` parameter to stop_region module
2. Add `operator_command` parameter to stop_region module
3. Action plugin uses only the enhanced stop_region module

### Phase 6: Cleanup and Documentation
- Remove all zos_core imports
- Update requirements and dependencies in galaxy.yml
- Update documentation
- Keep ZOAUImportError pattern for zoautil_py imports
- Add migration guide for users

---

## Summary of Benefits by Phase

| Phase | Benefit | Risk |
|-------|---------|------|
| 1. DD Statements | Foundation for all MVS calls | Low - self-contained |
| 2. MVSCmd | **Eliminates Python API dependency for data sets** | Medium - core functionality |
| 3. Utilities | Quick wins, further independence | Low - simple changes |
| 4. zoautil_py | Eliminates ALL Python API dependencies | Low - proven patterns |
| 5. stop_region | Complete independence from zos_core | Medium - action plugin complexity |
| 6. Cleanup | Clean codebase, updated docs | Low - final polish |
