# zos_core Dependency Removal - Migration Progress

**Last Updated**: 2026-06-16
**Overall Progress**: 20% Complete (Phase 1 of 5)

---

## Executive Summary

Eliminate `ibm_zos_core` dependency by replacing with direct ZOAU shell commands. Phase 1 foundation is complete but requires a critical bug fix before proceeding to Phase 2.

### Current Status
- ✅ **Phase 1**: Complete (with critical bug requiring fix)
- ⏳ **Phases 2-5**: Not started (80% remaining)

### Critical Issue
⚠️ **InputDefinition/StdinDefinition Bug**: Implementation uses Unix temp files instead of MVS datasets, causing ICETOOL and other MVS programs to fail. See [Bug Details](#critical-bug-inputdefinition-implementation) below.

---

## ✅ Phase 1: Foundation Layer (COMPLETE - BUG FIX REQUIRED)

**Status**: ✅ Complete with critical bug
**Progress**: 100% of Phase 1 deliverables created
**Blocker**: InputDefinition implementation incorrect

### Deliverables Created

#### 1. ✅ `plugins/module_utils/_dd_statement.py` (298 lines)
**Purpose**: Internal DD statement classes for MVS program execution

**Classes Implemented**:
- `DatasetDefinition` - Dataset allocation with all parameters
- `StdinDefinition` - Inline content (SYSIN)
- `StdoutDefinition` - Output capture (SYSPRINT)
- `InputDefinition` - Input content with optional dataset reference
- `OutputDefinition` - Output with dataset attributes
- `DDStatement` - Container for DD definitions
- `DataDefinition` - Generic data definition

**Status**: ✅ Complete - 100% API compatible with zos_core

#### 2. ⚠️ `plugins/module_utils/_mvscmd_builder.py` (356 lines)
**Purpose**: Build mvscmd/mvscmdauth command lines from DD statements

**Functions Implemented**:
- `build_mvscmd_command()` - Main command builder
- `build_dd_parameter()` - Convert DD to --ddname=value,options format
- `create_temp_dataset_name()` - Generate temp dataset names
- `map_disposition()` - Map dispositions (NEW, OLD, SHR, MOD)
- `map_record_format()` - Map record formats (FB, VB, U, etc.)
- `map_space_unit()` - Map space units (TRK, CYL, K, M, G)

**Status**: ⚠️ Complete but contains critical bug (see below)

#### 3. ✅ `plugins/module_utils/_arg_parser.py` (368 lines)
**Purpose**: Drop-in replacement for zos_core's BetterArgParser

**Features**:
- Uses EXACT regex patterns from zos_core for 100% compatibility
- Validates z/OS-specific types: data_set_base, data_set_member, volume, list, dict, str, int, bool
- Handles nested options (dict with options)
- Provides same error messages as zos_core

**Status**: ✅ Complete - 100% API compatible

#### 4. ✅ Import Updates (9 files)
All files updated to use internal modules instead of zos_core:
- ✅ `plugins/module_utils/_data_set.py` (lines 20-21)
- ✅ `plugins/module_utils/_data_set_utils.py` (lines 17-18)
- ✅ `plugins/module_utils/_icetool.py` (lines 15-16)
- ✅ `plugins/module_utils/_aux_trace.py` (line 10)
- ✅ `plugins/module_utils/_transaction_dump.py` (lines 10-11)
- ✅ `plugins/module_utils/_local_catalog.py` (lines 15-16)
- ✅ `plugins/module_utils/_global_catalog.py` (lines 17-18)
- ✅ `plugins/module_utils/_csd.py` (lines 15-17)
- ✅ `plugins/module_utils/_mvscmd_builder.py` (lines 24-26)

### Critical Bug: InputDefinition Implementation

**Issue Location**: `plugins/module_utils/_mvscmd_builder.py` lines 116-131

**Problem**: Implementation uses Unix temp files instead of MVS datasets for inline content

**Current INCORRECT Code**:
```python
# Handle StdinDefinition (inline content)
if isinstance(definition, StdinDefinition):
    temp_file = _write_temp_file(definition.content)  # ❌ Unix file
    return f'--{dd_name}={temp_file}', temp_file

# Handle InputDefinition (inline content with optional dataset)
elif isinstance(definition, InputDefinition):
    if definition.dataset:
        return f'--{dd_name}={definition.dataset},SHR', None
    else:
        temp_file = _write_temp_file(definition.content)  # ❌ Unix file
        return f'--{dd_name}={temp_file}', temp_file
```

**Why This Is Wrong**:
- zos_core creates temporary **MVS datasets** using `DataSet.create_temp()` and writes content using `DataSet.write()`
- Our implementation uses **Unix temp files** (zFS) with `_write_temp_file()`
- MVS programs expect MVS datasets with proper record format, LRECL, BLKSIZE, and EBCDIC encoding
- Unix files (even with cp1047 encoding) are not equivalent to MVS datasets

**Impact**:
- ❌ ICETOOL fails with "ICE604A ERROR IN KEYWORD, PARAMETER, OR DELIMITER"
- ❌ All programs using inline content affected:
  - IDCAMS (SYSIN) - Uses StdinDefinition
  - IKJEFT01 (SYSTSIN) - Uses StdinDefinition
  - ICETOOL (TOOLIN) - Uses InputDefinition
  - DFHRMUTL (SYSIN) - Uses InputDefinition
  - DFHCSDUP (SYSIN) - Uses StdinDefinition

**Required Fix**:

1. **Add `_write_to_dataset()` function**:
```python
def _write_to_dataset(dataset_name, content):
    """Write content to MVS dataset using decho command."""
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

2. **Update `_build_dd_parameter()` for StdinDefinition/InputDefinition**:
```python
# Handle StdinDefinition (inline content)
if isinstance(definition, StdinDefinition):
    temp_dataset = create_temp_dataset_name()
    _write_to_dataset(temp_dataset, definition.content)
    return f'--{dd_name}={temp_dataset}', temp_dataset

# Handle InputDefinition (inline content with optional dataset)
elif isinstance(definition, InputDefinition):
    if definition.dataset:
        return f'--{dd_name}={definition.dataset},SHR', None
    else:
        temp_dataset = create_temp_dataset_name()
        _write_to_dataset(temp_dataset, definition.content)
        return f'--{dd_name}={temp_dataset}', temp_dataset
```

3. **Remove `_write_temp_file()` function** (lines 323+)

**Reference**: See [`ZOS_CORE_INPUTDEFINITION_ANALYSIS.md`](ZOS_CORE_INPUTDEFINITION_ANALYSIS.md) for detailed analysis

### Phase 1 Summary

| Component | Status | Notes |
|-----------|--------|-------|
| DD Statement Classes | ✅ Complete | 100% API compatible |
| MVS Command Builder | ⚠️ Bug Fix Needed | InputDefinition uses Unix files |
| Argument Parser | ✅ Complete | 100% API compatible |
| Import Updates | ✅ Complete | All 8 files updated |
| **Overall Phase 1** | **⚠️ 95% Complete** | **Fix bug before Phase 2** |

---

## ⏳ Phase 2: MVSCmd Replacement (NOT STARTED)

**Status**: ⏳ Pending Phase 1 bug fix
**Progress**: 0%

**Goal**: Replace all `MVSCmd.execute()` calls with ZOAU shell commands

### Files to Update (5 files)

1. **`_data_set_utils.py`** - IDCAMS, IKJEFT01, IEFBR14 (use dtouch), dcat
2. **`_global_catalog.py`** - DFHRMUTL
3. **`_icetool.py`** - ICETOOL
4. **`_csd.py`** - DFHCSDUP
5. **`_local_catalog.py`** - DFHCCUTL

### Key Changes Required
- Replace `MVSCmd.execute()` → subprocess calls to `mvscmd`
- Replace `MVSCmd.execute_authorized()` → subprocess calls to `mvscmdauth`
- Replace IEFBR14 → `dtouch` command (simpler)
- Parse return codes, stdout, stderr from subprocess
- Use `-j` flag for JSON output (ZOAU 1.3.1.0+)

### Checklist
- [ ] Update `_data_set_utils.py`
- [ ] Update `_global_catalog.py`
- [ ] Update `_icetool.py`
- [ ] Update `_csd.py`
- [ ] Update `_local_catalog.py`
- [ ] Create unit tests
- [ ] Run integration tests

---

## ⏳ Phase 3: Utility Functions (NOT STARTED)

**Status**: ⏳ Pending Phase 2 completion
**Progress**: 0%

**Goal**: Replace simple zos_core utility functions with ZOAU commands

### Changes Required

| Current (zos_core) | Replacement (ZOAU) | File |
|-------------------|-------------------|------|
| `is_member()` | String parsing (check for parentheses) | `region_jcl.py` line 190 |
| `datasets.write()` | `decho` command | `region_jcl.py` line 701 |
| `datasets.read()` | `dcat` command | `_global_catalog.py` line 139 |
| `datasets.delete()` | `drm -f` command | `_global_catalog.py` line 140 |
| `ZOAU_API_VERSION` | `zoaversion` command | `_zoau_version_checker.py` line 10 |
| `AnsibleModuleHelper.run_command()` | Direct subprocess | Various files |

### Checklist
- [ ] Replace `is_member()` with string parsing
- [ ] Replace `datasets.write()` with `decho`
- [ ] Replace `datasets.read()` with `dcat`
- [ ] Replace `datasets.delete()` with `drm`
- [ ] Replace `ZOAU_API_VERSION` with `zoaversion`
- [ ] Replace `AnsibleModuleHelper.run_command()`
- [ ] Create unit tests
- [ ] Run integration tests

---

## ⏳ Phase 4: stop_region Refactoring (NOT STARTED)

**Status**: ⏳ Pending Phase 3 completion
**Progress**: 0%

**Goal**: Eliminate cross-collection module dependencies

### Critical Issue
Action plugin (`plugins/action/stop_region.py`) calls zos_core modules:
- Line 238: `zos_tso_command` - TSO STATUS commands
- Line 245: `zos_operator` - Operator commands (MODIFY)

### Recommended Solution: Direct ZOAU Calls

Replace module calls with direct ZOAU commands in action plugin:

1. **Replace `zos_tso_command` → `jls` command**
   - Query job status using `jls -j` with JSON output
   - Parse job status (ACTIVE, etc.)

2. **Replace `zos_operator` → `opercmd` command**
   - Execute operator commands using `opercmd -j`
   - Issue CICS shutdown commands

3. **Replace `job_status()` in module**
   - Use same `jls` approach as action plugin

### Checklist
- [ ] Update `plugins/action/stop_region.py`
- [ ] Update `plugins/modules/stop_region.py`
- [ ] Create unit tests with mocked ZOAU commands
- [ ] Run integration tests

---

## ⏳ Phase 5: Cleanup and Documentation (NOT STARTED)

**Status**: ⏳ Pending Phase 4 completion
**Progress**: 0%

**Goal**: Remove all remaining zos_core dependencies and update documentation

### Tasks

#### 1. Remove zos_core Imports
- [ ] Search for all `from ansible_collections.ibm.ibm_zos_core` imports
- [ ] Remove imports (except `ZOAUImportError` - keep for zoautil_py)
- [ ] Verify no runtime dependencies remain

#### 2. Update Collection Metadata
- [ ] Remove `ibm.ibm_zos_core` from `galaxy.yml` dependencies
- [ ] Update minimum Ansible version if needed
- [ ] Update collection version

#### 3. Update Documentation
- [ ] Update `README.md` - Remove zos_core from requirements
- [ ] Update `docs/source/requirements.rst` - Update dependencies
- [ ] Update `docs/source/installation.rst` - Update installation instructions
- [ ] Create `MIGRATION_GUIDE.md` for users

#### 4. Testing
- [ ] Run full unit test suite
- [ ] Run full integration test suite
- [ ] Test with ZOAU 1.3.x (minimum supported)
- [ ] Test with ZOAU 1.4.x (latest)

### Checklist
- [ ] Remove zos_core imports (except ZOAUImportError)
- [ ] Update `galaxy.yml`
- [ ] Update `README.md`
- [ ] Update `docs/source/requirements.rst`
- [ ] Update `docs/source/installation.rst`
- [ ] Create `MIGRATION_GUIDE.md`
- [ ] Run all tests
- [ ] Verify ZOAU version compatibility

---

## Overall Progress Summary

| Phase | Status | Files | Imports Eliminated | Progress |
|-------|--------|-------|-------------------|----------|
| 1. Foundation | ⚠️ Complete (bug fix needed) | 4 | 2 | 95% |
| 2. MVSCmd | ⏳ Not Started | 5 | ~15 | 0% |
| 3. Utilities | ⏳ Not Started | 3 | ~8 | 0% |
| 4. stop_region | ⏳ Not Started | 2 | 4 | 0% |
| 5. Cleanup | ⏳ Not Started | 2 | All remaining | 0% |
| **TOTAL** | **20%** | **16** | **~29** | **20%** |

---

## Remaining zos_core Dependencies

### Intentional (To Keep)
Only 2 imports remain, both intentional per Phase 5 plan:
1. `_zoau_version_checker.py` line 7: `ZOAUImportError` - ✅ Keep (error handling pattern)
2. `_global_catalog.py` line 23: `ZOAUImportError` - ✅ Keep (error handling pattern)

These are **not** dependencies to remove - they're error handling patterns for zoautil_py imports.

### To Be Removed (Phases 2-5)
All other zos_core imports will be eliminated in subsequent phases.

---

## Next Actions

### Immediate (Before Phase 2)
1. ⚠️ **FIX CRITICAL BUG**: Update `_mvscmd_builder.py` to use MVS datasets instead of Unix files
   - Add `_write_to_dataset()` function
   - Update `_build_dd_parameter()` for StdinDefinition/InputDefinition
   - Remove `_write_temp_file()` function
2. ✅ **Test Fix**: Verify ICETOOL and other MVS programs work correctly
3. ✅ **Update Tests**: Ensure unit tests cover MVS dataset approach

### After Bug Fix
4. ⏳ **Start Phase 2**: Begin MVSCmd replacement in 5 module_utils files
5. ⏳ **Continue Phases 3-5**: Complete remaining migration work

---

## Reference Documentation

- [`IMPLEMENTATION_PLAN.md`](IMPLEMENTATION_PLAN.md) - Detailed implementation plan for all phases
- [`ZOS_CORE_INPUTDEFINITION_ANALYSIS.md`](ZOS_CORE_INPUTDEFINITION_ANALYSIS.md) - Analysis of InputDefinition bug
- [`Architecture.md`](Architecture.md) - Collection architecture overview

---

## Timeline Estimate

| Phase | Effort | Duration | Status |
|-------|--------|----------|--------|
| Phase 1 Bug Fix | Low | 0.5 days | ⚠️ Required |
| Phase 2 | High | 3-4 days | ⏳ Pending |
| Phase 3 | Low | 1 day | ⏳ Pending |
| Phase 4 | Medium | 2 days | ⏳ Pending |
| Phase 5 | Low | 1 day | ⏳ Pending |
| **Total Remaining** | | **7.5-8.5 days** | **80%** |

**Note**: Assumes full-time dedicated work. Adjust for part-time or interrupted work.

---

*Last Updated: 2026-06-16*
*Status: Phase 1 Complete with Critical Bug - Fix Required Before Phase 2*
