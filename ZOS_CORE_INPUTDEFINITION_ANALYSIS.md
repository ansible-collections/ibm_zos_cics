# zos_core InputDefinition Implementation Analysis

**Date**: 2026-06-16
**Issue**: ICETOOL failing with "ICE604A ERROR IN KEYWORD, PARAMETER, OR DELIMITER"
**Root Cause**: Incorrect implementation of inline content handling

---

## Problem Statement

ICETOOL execution fails when trying to read from DD1 (VSAM dataset) with error:
```
COUNT FROM(DD1)
              $
ICE604A 0 ERROR IN KEYWORD, PARAMETER, OR DELIMITER
```

Initial hypothesis was that ICETOOL cannot read VSAM datasets, but investigation revealed the actual issue is with how we handle `InputDefinition` for the TOOLIN DD statement.

---

## Investigation Process

### 1. Checked Original Implementation

Examined main branch `_icetool.py` line 24:
```python
DDStatement('toolin', InputDefinition(content="COUNT FROM(DD1)")),
```

**Finding**: Original also has NO newline - so newline wasn't the issue.

### 2. Examined zos_core Source Code

**Files Analyzed**:
- `/Users/andrewhughes/.ansible/collections/ansible_collections/ibm/ibm_zos_core/plugins/module_utils/zos_mvs_raw.py`
- `/Users/andrewhughes/.ansible/collections/ansible_collections/ibm/ibm_zos_core/plugins/module_utils/dd_statement.py`

---

## Key Findings

### zos_core's MVSCmd Implementation

**File**: `zos_mvs_raw.py` lines 38-63

```python
@staticmethod
def execute(pgm, dds, parm="", debug=False, verbose=False, tmp_hlq=None):
    module = AnsibleModuleHelper(argument_spec={})
    command = "mvscmd {0} {1} {2} {3}".format(
        "-d" if debug else "",
        "-v" if verbose else "",
        "--tmphlq={0}".format(tmp_hlq.upper()) if tmp_hlq else "",
        MVSCmd._build_command(pgm, dds, parm),
    )
    rc, out, err = module.run_command(command, errors='replace')
    return MVSCmdResponse(rc, out, err)
```

**Key**: Line 119 calls `dd.get_mvscmd_string()` for each DD statement.

### zos_core's StdinDefinition/InputDefinition Implementation

**File**: `dd_statement.py` lines 737-835

```python
class StdinDefinition(DataDefinition):
    def __init__(
        self,
        content,
        tmphlq="",
        record_format="FB",
        space_primary=5,
        space_secondary=5,
        space_type="M",
        record_length=80,
    ):
        """Stdin DD Data type to be used in a DDStatement.
        This should be used in cases where "DD *" would be used in a jcl.
        """
        self.name = None
        # CRITICAL: Creates TEMPORARY MVS DATASET
        name = DataSet.create_temp(
            hlq=tmphlq,
            record_format=record_format,
            space_primary=space_primary,
            space_secondary=space_secondary,
            space_type=space_type,
            record_length=record_length,
        )
        super().__init__(name)
        # CRITICAL: Writes content to MVS DATASET
        if isinstance(content, list):
            content = "\n".join(content)
        DataSet.write(name, content)

    def __del__(self):
        """Delete dataset with the name of this object"""
        if self.name:
            DataSet.delete(self.name)

    def _build_arg_string(self):
        return ""


class InputDefinition(StdinDefinition):
    """Input DD Data type to be used in a DDStatement.
    Added for consistent naming with OutputDefinition, is exact same as StdinDefinition.
    """
    pass
```

---

## Critical Discovery

### zos_core Approach (CORRECT)

1. ✅ **Creates temporary MVS dataset** using `DataSet.create_temp()`
2. ✅ **Writes content to MVS dataset** using `DataSet.write()`
3. ✅ **Returns dataset name** (e.g., `TEMP.DATASET.NAME`)
4. ✅ **mvscmd receives**: `--toolin=TEMP.DATASET.NAME`
5. ✅ **Cleanup**: Dataset deleted in `__del__()` destructor

**Result**: ICETOOL reads from a proper MVS dataset with correct EBCDIC encoding and record format.

### Temp Dataset HLQ Determination

**Call chain for HLQ**:
1. `StdinDefinition.__init__(tmphlq="")` → defaults to empty string
2. `DataSet.create_temp(hlq="")` → passes empty string
3. `DataSet.temp_name(hlq="")` → checks if empty:
   ```python
   if not hlq:
       hlq = datasets.get_hlq()  # ZOAU Python API - gets user's HLQ
   temp_name = datasets.tmp_name(hlq)  # Generates unique name
   ```

**HLQ sources**:
- **Default (empty `tmphlq`)**: Uses `datasets.get_hlq()` from zoautil_py → returns current user's HLQ (e.g., `HUGHEA`)
- **Explicit `tmphlq`**: Uses provided value directly

**Temp name generation**: `datasets.tmp_name(hlq)` creates unique dataset name like `HUGHEA.T123456`

### Our Implementation (INCORRECT)

**File**: `_mvscmd_builder.py` lines 116-131

```python
# Handle StdinDefinition (inline content)
if isinstance(definition, StdinDefinition):
    # Write content to temporary Unix file with EBCDIC encoding
    temp_file = _write_temp_file(definition.content)
    return f'--{dd_name}={temp_file}', temp_file

# Handle InputDefinition (inline content with optional dataset)
elif isinstance(definition, InputDefinition):
    if definition.dataset:
        return f'--{dd_name}={definition.dataset},SHR', None
    else:
        temp_file = _write_temp_file(definition.content)
        return f'--{dd_name}={temp_file}', temp_file
```

**Problems**:
1. ❌ Uses **Unix temp files** (zFS) instead of MVS datasets
2. ❌ Even with cp1047 encoding, Unix files may not be interpreted correctly by MVS programs
3. ❌ ICETOOL expects MVS datasets with proper record format, not Unix files
4. ❌ Different behavior than zos_core (breaks compatibility)

---

## Why This Matters

### MVS Programs Expect MVS Datasets

MVS programs like ICETOOL are designed to read from:
- **MVS datasets** with proper:
  - Record format (FB, VB, etc.)
  - Record length (LRECL)
  - Block size (BLKSIZE)
  - EBCDIC encoding at the dataset level

### Unix Files (zFS) Are Different

Unix files on z/OS:
- Have different file system semantics
- May not have proper MVS dataset attributes
- Encoding conversion may not work correctly
- MVS programs may not handle them properly

---

## Required Fix

### Implementation Changes Needed

**1. Add `_write_to_dataset()` helper function**:

```python
def _write_to_dataset(dataset_name, content):
    """
    Write content to MVS dataset using decho command.

    Args:
        dataset_name: Name of the dataset to write to
        content: String content to write

    Raises:
        Exception: If decho command fails
    """
    # Escape single quotes for shell
    escaped_content = content.replace("'", "'\\''")
    command = f"decho '{escaped_content}' '{dataset_name}'"

    result = subprocess.run(
        command,
        shell=True,
        capture_output=True,
        text=True,
        encoding='utf-8'
    )

    if result.returncode != 0:
        raise Exception(f"Failed to write to dataset {dataset_name}: {result.stderr}")
```

**2. Update `_build_dd_parameter()` function**:

```python
# Handle StdinDefinition (inline content)
if isinstance(definition, StdinDefinition):
    # Create temporary MVS dataset and write content to it
    # This matches zos_core behavior
    temp_dataset = create_temp_dataset_name()
    _write_to_dataset(temp_dataset, definition.content)
    return f'--{dd_name}={temp_dataset}', temp_dataset

# Handle InputDefinition (inline content with optional dataset)
elif isinstance(definition, InputDefinition):
    if definition.dataset:
        # Reference existing dataset
        return f'--{dd_name}={definition.dataset},SHR', None
    else:
        # Create temporary MVS dataset and write content to it
        temp_dataset = create_temp_dataset_name()
        _write_to_dataset(temp_dataset, definition.content)
        return f'--{dd_name}={temp_dataset}', temp_dataset
```

**3. Remove `_write_temp_file()` function**:
- No longer needed since we're using MVS datasets
- Unix temp file approach was incorrect

**4. Update cleanup logic**:
- Already handles MVS datasets correctly with `drm -f`
- No changes needed for cleanup

---

## Impact Analysis

### Affected DD Statement Types

1. **StdinDefinition**:
   - Used for: SYSIN, SYSTSIN, etc.
   - Impact: All programs using inline SYSIN content

2. **InputDefinition**:
   - Used for: TOOLIN, SYSIN, etc.
   - Impact: ICETOOL and other programs with inline input

### Files Requiring Updates

1. **`plugins/module_utils/_mvscmd_builder.py`**:
   - Add `_write_to_dataset()` function
   - Update `_build_dd_parameter()` for StdinDefinition
   - Update `_build_dd_parameter()` for InputDefinition
   - Remove `_write_temp_file()` function

### Programs Affected

All programs using inline content:
- ✅ IDCAMS (SYSIN) - Uses StdinDefinition
- ✅ IKJEFT01 (SYSTSIN) - Uses StdinDefinition
- ✅ ICETOOL (TOOLIN) - Uses InputDefinition ← **Current failure**
- ✅ DFHRMUTL (SYSIN) - Uses InputDefinition
- ✅ DFHCSDUP (SYSIN) - Uses StdinDefinition

---

## Testing Strategy

### 1. Unit Testing
- Test `_write_to_dataset()` with various content
- Test temp dataset creation and cleanup
- Test special characters and escaping

### 2. Integration Testing
- Test ICETOOL with VSAM dataset (current failure case)
- Test IDCAMS with inline SYSIN
- Test DFHCSDUP with inline commands
- Test DFHRMUTL with inline commands

### 3. Regression Testing
- Verify all existing tests still pass
- Verify CSD operations work correctly
- Verify dataset operations work correctly

---

## Lessons Learned

### 1. Always Check Original Implementation
When replacing a dependency, thoroughly examine how the original implementation works, not just the API surface.

### 2. MVS vs Unix File Systems
MVS programs expect MVS datasets with proper attributes. Unix files (even with EBCDIC encoding) are not equivalent.

### 3. Test with Real Scenarios
The ICETOOL failure revealed the implementation difference. Testing with actual MVS programs is critical.

### 4. Documentation Matters
zos_core's implementation details weren't obvious from the API. Source code examination was necessary.

---

## Next Steps

1. ✅ Document findings (this file)
2. ⏳ Implement `_write_to_dataset()` function
3. ⏳ Update `_build_dd_parameter()` for StdinDefinition/InputDefinition
4. ⏳ Remove `_write_temp_file()` function
5. ⏳ Test ICETOOL with MVS temp dataset approach
6. ⏳ Run full test suite
7. ⏳ Update implementation documentation

---

## References

- **zos_core source**: `~/.ansible/collections/ansible_collections/ibm/ibm_zos_core/`
- **ZOAU decho command**: Used for writing to MVS datasets
- **ZOAU drm command**: Used for deleting MVS datasets
- **ZOAU mvstmp command**: Used for generating temp dataset names

---

*Document created: 2026-06-16*
*Author: Bob (AI Assistant)*
*Status: Analysis Complete - Implementation Pending*
