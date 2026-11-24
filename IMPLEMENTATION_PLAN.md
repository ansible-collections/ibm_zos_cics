# Implementation Plan: zos_core to ZOAU Replacement API

## Executive Summary

This document outlines the detailed implementation plan for replacing `ibm_zos_core` dependencies with direct ZOAU shell command calls. The migration is organized into 5 phases, with Phase 1 requiring immediate recreation of lost foundation code.

---

## Current State Analysis

### What Was Lost (Phase 1)
- `_dd_statement.py` (289 lines) - DD statement classes
- `_mvscmd_builder.py` (327 lines) - Command builder
- `_arg_parser.py` (390 lines) - Argument parser

### What Remains to Be Done
- **Phase 1**: Recreate foundation (3 files + 1 modification)
- **Phase 2**: Replace MVSCmd calls (5 files)
- **Phase 3**: Replace utility functions (3 files)
- **Phase 4**: Refactor stop_region (2 files)
- **Phase 5**: Cleanup and documentation (2 files)

**Total**: 16 files, ~29 import eliminations

---

## Phase 1: Foundation Layer (CRITICAL - NEEDS RECREATION)

### Priority: IMMEDIATE
**Status**: ❌ Lost - Must recreate before any other work

### Deliverables

#### 1. `plugins/module_utils/_dd_statement.py` (289 lines)

**Purpose**: Internal DD statement classes to replace zos_core dependencies

**Classes to Implement**:

```python
class DatasetDefinition:
    """
    Represents a dataset allocation for MVS programs.

    Parameters match zos_core's DatasetDefinition for compatibility:
    - name: Dataset name
    - disposition: NEW, OLD, SHR, MOD
    - primary: Primary space allocation
    - secondary: Secondary space allocation
    - primary_unit: Space unit (TRK, CYL, K, M, G)
    - record_format: FB, VB, U, etc.
    - record_length: Logical record length
    - block_size: Block size
    - directory_blocks: For PDS/PDSE
    - type: SEQ, PDS, PDSE, LIBRARY, etc.
    - volumes: Volume serial list
    - storage_class: SMS storage class
    - data_class: SMS data class
    - management_class: SMS management class
    """

class StdinDefinition:
    """
    Represents inline content (SYSIN).

    Parameters:
    - content: String content to pass as input
    """

class StdoutDefinition:
    """
    Represents output capture (SYSPRINT).

    Parameters:
    - return_content: Boolean to capture output
    """

class InputDefinition:
    """
    Represents input content with dataset reference.

    Parameters:
    - content: Input content
    - dataset: Optional dataset reference
    """

class OutputDefinition:
    """
    Represents output with attributes.

    Parameters:
    - dataset: Dataset name
    - disposition: Disposition
    - record_format: Record format
    - record_length: Record length
    - block_size: Block size
    """

class DDStatement:
    """
    Container for DD definitions.

    Parameters:
    - name: DD name (SYSIN, SYSPRINT, etc.)
    - definition: One of the above definition types
    """
```

**Key Implementation Notes**:
- Must maintain 100% API compatibility with zos_core classes
- All parameters must match zos_core's parameter names and types
- Validation logic should mirror zos_core's validation

#### 2. `plugins/module_utils/_mvscmd_builder.py` (327 lines)

**Purpose**: Build mvscmd/mvscmdauth command lines from DD statements

**Functions to Implement**:

```python
def build_mvscmd_command(program, dd_statements, authorized=False, verbose=False, debug=False):
    """
    Build mvscmd or mvscmdauth command from DD statements.

    Parameters:
    - program: Program name (IDCAMS, IKJEFT01, etc.)
    - dd_statements: List of DDStatement objects
    - authorized: Use mvscmdauth if True
    - verbose: Add -v flag
    - debug: Add -d flag

    Returns:
    - command: String command to execute
    - temp_datasets: List of temporary datasets to cleanup
    """

def build_dd_parameter(dd_statement):
    """
    Convert DDStatement to --ddname=value,options format.

    Examples:
    - SYSIN with content → --sysin="content"
    - SYSPRINT capture → --sysprint=*
    - Dataset allocation → --ddname=DATASET.NAME,SHR
    - New dataset → --ddname=DATASET.NAME,new,lrecl=80,recfm=fb,blksize=3200

    Returns:
    - parameter: String parameter for mvscmd
    - temp_dataset: Temporary dataset name if created (or None)
    """

def create_temp_dataset_name():
    """
    Create temporary dataset name using ZOAU mvstmp command.

    Returns:
    - dataset_name: Temporary dataset name
    """

def map_disposition(disposition):
    """Map zos_core disposition to mvscmd format."""

def map_record_format(record_format):
    """Map zos_core record format to mvscmd format."""

def map_space_unit(unit):
    """Map zos_core space unit to mvscmd format."""
```

**ZOAU Command Compatibility**:
- Use `mvscmd` for non-authorized programs
- Use `mvscmdauth` for authorized programs (IDCAMS, IKJEFT01)
- JSON output (`-j`) available from ZOAU 1.3.1.0+
- All DD statement options stable across ZOAU 1.3.x and 1.4.x

**Key Implementation Notes**:
- Must handle all DD statement types from `_dd_statement.py`
- Must create temporary datasets for STDOUT capture
- Must track temporary datasets for cleanup
- Must properly escape content for shell execution
- Must handle dataset concatenations

#### 3. `plugins/module_utils/_arg_parser.py` (390 lines)

**Purpose**: Drop-in replacement for zos_core's BetterArgParser

**Class to Implement**:

```python
class BetterArgParser:
    """
    Argument parser with z/OS-specific validation.

    Uses zos_core's exact regex patterns for 100% compatibility:
    - Dataset: ^(?:(?:[A-Z$#@]{1}[A-Z0-9$#@-]{0,7})(?:[.]{1})){1,21}[A-Z$#@]{1}[A-Z0-9$#@-]{0,7}$
    - Volume: ^[A-Z0-9@#$]{1,6}$
    - Member: ^[A-Z$#@]{1}[A-Z0-9$#@]{0,7}$

    Validates z/OS-specific types:
    - data_set_base: Dataset name without member
    - data_set_member: Dataset name with member
    - volume: Volume serial
    - list: List of values
    - dict: Dictionary
    - str: String
    - int: Integer
    - bool: Boolean
    """

    def __init__(self, arg_defs):
        """Initialize with argument definitions."""

    def parse_args(self, params):
        """
        Parse and validate arguments.

        Returns:
        - Validated arguments dictionary

        Raises:
        - ValueError: If validation fails
        """
```

**Key Implementation Notes**:
- Must use EXACT regex patterns from zos_core for compatibility
- Must provide same error messages as zos_core
- Must handle all validation types used in the collection
- Must be a drop-in replacement (same API)

#### 4. Update `plugins/module_utils/_data_set.py`

**Changes Required**:

```python
# Line 25: Replace
# from ansible_collections.ibm.ibm_zos_core.plugins.module_utils.better_arg_parser import BetterArgParser
# With:
from ansible_collections.ibm.ibm_zos_cics.plugins.module_utils._arg_parser import BetterArgParser

# Line 27: Replace
# from ansible_collections.ibm.ibm_zos_core.plugins.module_utils.dd_statement import DatasetDefinition
# With:
from ansible_collections.ibm.ibm_zos_cics.plugins.module_utils._dd_statement import DatasetDefinition
```

**Testing**: After changes, verify `BetterArgParser(...).parse_args()` on line 196 works correctly.

---

## Phase 2: MVSCmd Replacement

### Priority: HIGH (After Phase 1 complete)
**Status**: ⏳ Pending Phase 1 completion

### Strategy

Replace all `MVSCmd.execute()` and `MVSCmd.execute_authorized()` calls with subprocess calls to ZOAU shell commands.

### Files to Update

#### 1. `plugins/module_utils/_data_set_utils.py`

**Current Usage**:
- Line 82: `_execute_idcams()` - IDCAMS (authorized)
- Line 98: `_execute_listds()` - IKJEFT01 (authorized)
- Line 263: `_execute_iefbr14()` - IEFBR14 (non-authorized)
- Line 278: `dcat` command (already using subprocess via AnsibleModuleHelper)

**Replacements**:

```python
# IDCAMS (authorized)
def _execute_idcams(sysin_content):
    command = f'mvscmdauth --pgm=IDCAMS --sysin="{sysin_content}" --sysprint=* -j'
    rc, stdout, stderr = subprocess_run(command)
    return parse_json_output(stdout) if rc == 0 else handle_error(stderr)

# IKJEFT01 (authorized)
def _execute_listds(dataset_name):
    command = f'mvscmdauth --pgm=IKJEFT01 --systsin="LISTDS \'{dataset_name}\'" --systsprt=* -j'
    rc, stdout, stderr = subprocess_run(command)
    return parse_json_output(stdout) if rc == 0 else handle_error(stderr)

# IEFBR14 → Replace with dtouch (simpler)
def _execute_iefbr14(dataset_name, record_length, block_size):
    command = f'dtouch -tseq -l{record_length} -b{block_size} -rfb "{dataset_name}"'
    rc, stdout, stderr = subprocess_run(command)
    return rc == 0
```

**ZOAU Compatibility**:
- `mvscmdauth -j`: Available from ZOAU 1.3.1.0+
- `dtouch`: Stable across all versions (avoid `-C` and BLK suffix for 1.3.x compatibility)

#### 2. `plugins/module_utils/_global_catalog.py`

**Current Usage**:
- Line 132: `_execute_dfhrmutl()` - DFHRMUTL (non-authorized)
- Line 139: `datasets.read()` - Read SYSPRINT (replace in Phase 3)
- Line 140: `datasets.delete()` - Delete temp dataset (replace in Phase 3)

**Replacement**:

```python
def _execute_dfhrmutl(steplib, dfhgcd, sysin_content):
    # Create temp dataset for SYSPRINT
    temp_sysprint = create_temp_dataset()

    command = f'''mvscmd --pgm=DFHRMUTL \
        --steplib={steplib},SHR \
        --dfhgcd={dfhgcd},SHR \
        --sysin="{sysin_content}" \
        --sysprint={temp_sysprint},new,lrecl=133,recfm=fba,blksize=13300 \
        -j'''

    rc, stdout, stderr = subprocess_run(command)

    # Read output (Phase 3 will replace with dcat)
    output = read_dataset(temp_sysprint)

    # Cleanup (Phase 3 will replace with drm)
    delete_dataset(temp_sysprint)

    return parse_output(output) if rc == 0 else handle_error(stderr)
```

**ZOAU Compatibility**:
- `mvscmd -j`: Available from ZOAU 1.3.1.0+
- All DD options stable across versions

#### 3. `plugins/module_utils/_icetool.py`

**Current Usage**:
- Line 89: `_execute_icetool()` - ICETOOL (non-authorized)

**Replacement**:

```python
def _execute_icetool(dataset, toolin_content):
    command = f'''mvscmd --pgm=ICETOOL \
        --sysprint=* \
        --dd1={dataset},SHR \
        --toolmsg=* \
        --dfsmsg=* \
        --showdef=* \
        --toolin="{toolin_content}" \
        -j'''

    rc, stdout, stderr = subprocess_run(command)
    return parse_json_output(stdout) if rc == 0 else handle_error(stderr)
```

#### 4. `plugins/module_utils/_csd.py`

**Current Usage**:
- Line 59: `_execute_dfhcsdup()` - DFHCSDUP (non-authorized)

**Replacement**:

```python
def _execute_dfhcsdup(steplib, dfhcsd, sysin_content):
    command = f'''mvscmd --pgm=DFHCSDUP \
        --steplib={steplib},SHR \
        --dfhcsd={dfhcsd},SHR \
        --sysprint=* \
        --sysudump=* \
        --sysin="{sysin_content}" \
        -j'''

    rc, stdout, stderr = subprocess_run(command)
    return parse_json_output(stdout) if rc == 0 else handle_error(stderr)
```

#### 5. `plugins/module_utils/_local_catalog.py`

**Current Usage**:
- Line 56: `_execute_dfhccutl()` - DFHCCUTL (non-authorized)

**Replacement**:

```python
def _execute_dfhccutl(steplib, dfhlcd):
    command = f'''mvscmd --pgm=DFHCCUTL \
        --steplib={steplib},SHR \
        --sysprint=* \
        --sysudump=* \
        --dfhlcd={dfhlcd},SHR \
        -j'''

    rc, stdout, stderr = subprocess_run(command)
    return parse_json_output(stdout) if rc == 0 else handle_error(stderr)
```

### Common Patterns

**Subprocess Execution**:
```python
import subprocess
import json

def subprocess_run(command):
    """Execute shell command and return rc, stdout, stderr."""
    result = subprocess.run(
        command,
        shell=True,
        capture_output=True,
        text=True,
        encoding='utf-8'
    )
    return result.returncode, result.stdout, result.stderr

def parse_json_output(stdout):
    """Parse JSON output from mvscmd -j flag."""
    try:
        return json.loads(stdout)
    except json.JSONDecodeError:
        return {"raw_output": stdout}

def handle_error(stderr):
    """Extract BGYSC error messages from stderr."""
    # ZOAU errors follow pattern: BGYSC####E message text
    if "BGYSC" in stderr:
        # Extract and raise appropriate exception
        raise Exception(f"ZOAU command failed: {stderr}")
    raise Exception(f"Command failed: {stderr}")
```

---

## Phase 3: Utility Function Replacement

### Priority: MEDIUM (After Phase 2 complete)
**Status**: ⏳ Pending Phase 2 completion

### Replacements

#### 1. `is_member()` → String Parsing

**Current**: `plugins/modules/region_jcl.py` line 190

**Replacement**:
```python
def is_member(dataset_name):
    """Check if dataset reference includes a member name."""
    return '(' in dataset_name and dataset_name.endswith(')')
```

#### 2. `datasets.write()` → `decho` Command

**Current**: `plugins/modules/region_jcl.py` line 701

**Replacement**:
```python
def write_dataset(dataset_name, content):
    """Write content to dataset using decho."""
    command = f'decho "{content}" "{dataset_name}"'
    rc, stdout, stderr = subprocess_run(command)
    if rc != 0:
        raise Exception(f"Failed to write dataset: {stderr}")
```

**ZOAU Compatibility**: Stable across all versions

#### 3. `datasets.read()` → `dcat` Command

**Current**: `plugins/module_utils/_global_catalog.py` line 139

**Replacement**:
```python
def read_dataset(dataset_name):
    """Read dataset content using dcat."""
    command = f"dcat '{dataset_name}'"
    rc, stdout, stderr = subprocess_run(command)
    if rc != 0:
        raise Exception(f"Failed to read dataset: {stderr}")
    return stdout
```

**ZOAU Compatibility**:
- ✓ Safe for text datasets (SYSPRINT, JCL)
- ⚠️ 1.4.0.0+ converts unprintable chars to spaces (use `-b` if needed)

#### 4. `datasets.delete()` → `drm` Command

**Current**: `plugins/module_utils/_global_catalog.py` line 140

**Replacement**:
```python
def delete_dataset(dataset_name):
    """Delete dataset using drm."""
    command = f"drm -f '{dataset_name}'"
    rc, stdout, stderr = subprocess_run(command)
    # -f flag suppresses error if dataset doesn't exist
    if rc != 0 and "BGYSC" in stderr:
        raise Exception(f"Failed to delete dataset: {stderr}")
```

**ZOAU Compatibility**:
- ✓ `-f` flag available in all versions
- ⚠️ Avoid `-p` flag (only in 1.4.1.0+)

#### 5. `ZOAU_API_VERSION` → `zoaversion` Command

**Current**:
- `plugins/module_utils/_zoau_version_checker.py` line 10
- Used by `_data_set.py` line 78, `stop_region.py` line 286

**Replacement**:
```python
def get_zoau_version():
    """Get ZOAU version using zoaversion command."""
    command = "zoaversion"
    rc, stdout, stderr = subprocess_run(command)
    if rc != 0:
        raise Exception(f"Failed to get ZOAU version: {stderr}")

    # Parse: "2025/08/21 14:44:11 CUT v1.4.0.0 ..."
    # Extract field 3, remove 'v' prefix
    version_str = stdout.split()[2].lstrip('v')
    return version_str

def check_zoau_version_minimum(minimum="1.3.0.0"):
    """Check if ZOAU version meets minimum requirement."""
    current = get_zoau_version()
    return version_compare(current, minimum) >= 0
```

**ZOAU Compatibility**:
- ✓ Text output stable across all versions
- ⚠️ JSON output (`-j`) only in 1.3.2.0+ (use text parsing for compatibility)

---

## Phase 4: stop_region Refactoring

### Priority: MEDIUM (After Phase 3 complete)
**Status**: ⏳ Pending Phase 3 completion

### Critical Issue

**Action plugin** (`plugins/action/stop_region.py`) calls zos_core **modules**:
- Line 238: `zos_tso_command` - TSO STATUS commands
- Line 245: `zos_operator` - Operator commands (MODIFY)

### Recommended Solution: Option A (Direct ZOAU Calls)

**Simpler and more maintainable** - Replace module calls with direct ZOAU commands in action plugin.

#### 1. Replace `zos_tso_command` → `jls` Command

**Current** (line 238):
```python
result = self._execute_module(
    module_name="ibm.ibm_zos_core.zos_tso_command",
    module_args={"commands": f"STATUS {jobname}"}
)
```

**Replacement**:
```python
def query_job_status(self, jobname, jobid=None):
    """Query job status using jls command."""
    if jobid:
        pattern = f"//{jobid}"
    else:
        pattern = f"/{self._task.args.get('owner', 'IBMUSER')}/{jobname}"

    command = f"jls -j '{pattern}'"
    rc, stdout, stderr = self._execute_command(command)

    if rc != 0:
        return None

    # Parse JSON output
    data = json.loads(stdout)
    jobs = data.get('data', {})

    # Check if any job is ACTIVE
    for job_info in jobs.values():
        if job_info.get('status') in ['AC', 'ACTIVE']:
            return {
                'job_name': job_info.get('job_name'),
                'job_id': job_info.get('job_id'),
                'status': 'ACTIVE'
            }

    return None
```

**ZOAU Compatibility**:
- ✓ `jls -j` available (version unknown, assumed present)
- ✓ Core fields stable across all versions

#### 2. Replace `zos_operator` → `opercmd` Command

**Current** (line 245):
```python
result = self._execute_module(
    module_name="ibm.ibm_zos_core.zos_operator",
    module_args={"cmd": f"MODIFY {jobname},CEMT PERFORM SHUTDOWN"}
)
```

**Replacement**:
```python
def execute_operator_command(self, command):
    """Execute operator command using opercmd."""
    cmd = f'opercmd -j "{command}"'
    rc, stdout, stderr = self._execute_command(cmd)

    if rc != 0:
        raise Exception(f"Operator command failed: {stderr}")

    # Parse JSON output
    result = json.loads(stdout)
    return result

def shutdown_region(self, jobname, immediate=False, sdtran=None):
    """Issue CICS shutdown command."""
    if sdtran:
        command = f"MODIFY {jobname},CEMT PERFORM SHUTDOWN SDTRAN({sdtran})"
    elif immediate:
        command = f"MODIFY {jobname},CEMT PERFORM SHUTDOWN IMMEDIATE"
    else:
        command = f"MODIFY {jobname},CEMT PERFORM SHUTDOWN"

    return self.execute_operator_command(command)
```

**ZOAU Compatibility**:
- ✓ `opercmd -j` available (version unknown, assumed present)
- ✓ Stable across all versions

#### 3. Replace `job_status()` in Module

**Current**: `plugins/modules/stop_region.py` lines 250, 363

**Replacement**: Use same `jls` approach as action plugin

---

## Phase 5: Cleanup and Documentation

### Priority: LOW (Final phase)
**Status**: ⏳ Pending Phase 4 completion

### Tasks

#### 1. Remove zos_core Imports

**Files to Update**:
- All files in `plugins/module_utils/`
- All files in `plugins/modules/`
- All files in `plugins/action/`

**Search Pattern**: `from ansible_collections.ibm.ibm_zos_core`

#### 2. Update `galaxy.yml`

**Remove dependency**:
```yaml
dependencies:
  # Remove this line:
  ibm.ibm_zos_core: ">=1.10.0"
```

#### 3. Update Documentation

**Files to Update**:
- `README.md` - Remove zos_core from requirements
- `docs/source/requirements.rst` - Update dependencies
- `docs/source/installation.rst` - Update installation instructions

#### 4. Create Migration Guide

**New file**: `MIGRATION_GUIDE.md`

**Content**:
- What changed and why
- Breaking changes (if any)
- New ZOAU version requirements
- How to update playbooks (if needed)
- Troubleshooting common issues

#### 5. Keep ZOAUImportError Pattern

**Retain** for zoautil_py imports (not being removed):
```python
try:
    from zoautil_py import datasets
except ImportError:
    datasets = ZOAUImportError(datasets)
```

---

## Testing Strategy

### Unit Tests

**Phase 1**:
- Test DD statement classes with various parameters
- Test mvscmd command builder with different DD combinations
- Test argument parser with valid/invalid inputs

**Phase 2**:
- Mock subprocess calls
- Test command construction
- Test output parsing (JSON and text)
- Test error handling

**Phase 3**:
- Test utility function replacements
- Test version checking logic

**Phase 4**:
- Test action plugin with mocked ZOAU commands
- Test job status queries
- Test operator commands

### Integration Tests

**Existing Tests**: Verify all existing integration tests still pass

**New Tests**:
- Test with ZOAU 1.3.x (minimum supported version)
- Test with ZOAU 1.4.x (latest version)
- Test error scenarios (command failures, invalid datasets, etc.)

---

## ZOAU Version Compatibility Matrix

### Minimum Supported Version: 1.3.0.0

### Command Compatibility

| Command | 1.3.0.x | 1.3.1.0+ | 1.4.0.0+ | Notes |
|---------|---------|----------|----------|-------|
| mvscmd | ✓ | ✓ (JSON) | ✓ | JSON from 1.3.1.0 |
| mvscmdauth | ✓ | ✓ (JSON) | ✓ | JSON from 1.3.1.0 |
| dtouch | ✓ | ✓ (JSON) | ✓ (BLK) | Avoid BLK suffix |
| dcat | ✓ | ✓ | ✓ (behavior change) | Unprintable chars handling |
| decho | ✓ | ✓ | ✓ | Stable |
| drm | ✓ | ✓ | ✓ | Avoid `-p` flag |
| opercmd | ✓ | ✓ | ✓ | Stable |
| jls | ✓ | ✓ | ✓ | New fields added |
| zoaversion | ✓ | ✓ | ✓ (JSON 1.3.2.0+) | Use text parsing |

### Safe Practices

**✓ Always Safe**:
- Use return code checking for all commands
- Parse BGYSC error messages from stderr
- Use `-f` flag with drm (available in all versions)

**⚠️ Version-Specific**:
- JSON output: Check availability before using
- dcat binary data: Use `-b` flag in 1.4.0.0+ if needed
- dtouch BLK suffix: Only in 1.4.0.0+
- drm `-p` flag: Only in 1.4.1.0+

**✗ Never Use**:
- dtouch `-C` option (1.4.0.0+ only)
- dtouch BLK suffix (1.4.0.0+ only)
- drm `-p` option (1.4.1.0+ only)

---

## Risk Assessment

### Low Risk
- Phase 1: Self-contained, no external dependencies
- Phase 3: Simple utility replacements
- Phase 5: Documentation and cleanup

### Medium Risk
- Phase 2: Core functionality, but well-documented patterns
- Phase 4: Action plugin complexity, but isolated changes

### Mitigation Strategies

1. **Incremental Implementation**: Complete each phase fully before moving to next
2. **Comprehensive Testing**: Unit tests for each module, integration tests for workflows
3. **Version Compatibility**: Test with both ZOAU 1.3.x and 1.4.x
4. **Rollback Plan**: Keep zos_core dependency until all phases complete and tested
5. **Documentation**: Clear migration guide for users

---

## Success Criteria

### Phase 1 Complete When:
- [ ] All 3 internal modules created and tested
- [ ] `_data_set.py` imports updated
- [ ] Unit tests pass
- [ ] No zos_core imports in Phase 1 files

### Phase 2 Complete When:
- [ ] All MVSCmd calls replaced with subprocess
- [ ] All 5 module_utils files updated
- [ ] Unit tests pass
- [ ] Integration tests pass

### Phase 3 Complete When:
- [ ] All utility functions replaced
- [ ] No zoautil_py Python API usage (except imports)
- [ ] Unit tests pass

### Phase 4 Complete When:
- [ ] Action plugin uses only ZOAU commands
- [ ] No zos_core module calls
- [ ] Integration tests pass

### Phase 5 Complete When:
- [ ] All zos_core imports removed
- [ ] galaxy.yml updated
- [ ] Documentation updated
- [ ] Migration guide created
- [ ] All tests pass

---

## Timeline Estimate

| Phase | Effort | Duration |
|-------|--------|----------|
| Phase 1 | High | 2-3 days |
| Phase 2 | High | 3-4 days |
| Phase 3 | Low | 1 day |
| Phase 4 | Medium | 2 days |
| Phase 5 | Low | 1 day |
| **Total** | | **9-13 days** |

**Note**: Assumes full-time dedicated work. Adjust for part-time or interrupted work.

---

## Next Immediate Actions

1. **Start Phase 1**: Recreate `_dd_statement.py`
2. **Then**: Recreate `_mvscmd_builder.py`
3. **Then**: Recreate `_arg_parser.py`
4. **Then**: Update `_data_set.py` imports
5. **Then**: Create unit tests for Phase 1
6. **Then**: Proceed to Phase 2

---

## References

- [`ZOS_CORE_TO_ZOAU_MAPPING.md`](ZOS_CORE_TO_ZOAU_MAPPING.md) - Complete usage mapping
- [`ZOAU_VERSION_COMPATIBILITY_REFERENCE.md`](ZOAU_VERSION_COMPATIBILITY_REFERENCE.md) - Command compatibility
- [`MIGRATION_PROGRESS.md`](MIGRATION_PROGRESS.md) - Current progress tracking
