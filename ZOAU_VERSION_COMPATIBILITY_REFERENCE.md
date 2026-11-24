# ZOAU Command Version Compatibility Reference

**Purpose**: Technical reference documenting all command-line utility changes across ZOAU versions.

**Scope**: Command-line utilities only (excludes Python library changes).

**Version Coverage**: 1.3.0.0 through 1.4.1.1

**Last Updated**: Based on official IBM ZOAU release notes through 1.4.1.1

---

## Version Timeline

- **1.3.0.0** - December 2023
- **1.3.0.1** - January 2024
- **1.3.0.2** - February 2024
- **1.3.0.3** - February 2024
- **1.3.0.4** - February 2024
- **1.3.1.0** - March 2024
- **1.3.1.1** - April 2024
- **1.3.1.2** - June 2024
- **1.3.2.0** - June 2024
- **1.3.2.1** - August 2024
- **1.3.2.2** - (Not listed in release notes)
- **1.3.3.0** - September 2024
- **1.3.3.1** - October 2024
- **1.3.3.2** - October 2024
- **1.3.4.0** - December 2024
- **1.3.4.1** - February 2025
- **1.3.5.0** - March 2025
- **1.3.5.1** - May 2025
- **1.3.6.0** - June 2025
- **1.3.6.1** - October 2025
- **1.3.6.2** - October 2025
- **1.3.6.3** - January 2026
- **1.4.0.0** - (Date not specified)
- **1.4.1.0** - (Date not specified)
- **1.4.1.1** - (Date not specified)

---

## mvscmd - MVS Command Executor (Non-Authorized)

### Changes by Version

| Version | Change Type | Description | Compatibility Notes |
|---------|-------------|-------------|---------------------|
| 1.3.1.0 | Enhancement | Added JSON output support (`-j` flag) | Not available in 1.3.0.x |
| 1.3.4.0 | Enhancement | Added `unit` suboption for dataset allocations | Backward compatible |
| 1.3.5.0 | Enhancement | Added `raw` suboption for data definitions (allows MVS program to set defaults) | Backward compatible |
| 1.3.5.0 | Bug Fix | Enhanced error messages to include severe dynamic allocation error descriptions | Backward compatible |
| 1.3.5.0 | Bug Fix | Fixed crash when certain dataset error messages were printed | Backward compatible |
| 1.3.5.0 | Bug Fix | Fixed inability to allocate dataset concatenation when unit suboption specified | Backward compatible |
| 1.3.6.2 | Bug Fix | Fixed error allocating z/OS UNIX path with read-write access when read-only requested with statusgroup argument | Backward compatible |
| 1.3.6.2 | Bug Fix | Fixed argument parsing failure with statusgroup option in dataset/file concatenation | Backward compatible |

### JSON Output

| Version Range | JSON Support |
|---------------|--------------|
| 1.3.0.x | ✗ Not available |
| 1.3.1.0+ | ✓ Available (`-j` flag) |

### Compatibility Notes

- All enhancements are additive (new options)
- No breaking changes across any version
- JSON output added in 1.3.1.0

---

## mvscmdauth - MVS Command Executor (Authorized)

### Changes by Version

| Version | Change Type | Description | Compatibility Notes |
|---------|-------------|-------------|---------------------|
| 1.3.1.0 | Enhancement | Added JSON output support (`-j` flag) | Not available in 1.3.0.x |
| 1.3.4.0 | Enhancement | Added `unit` suboption for dataset allocations | Backward compatible |
| 1.3.5.0 | Enhancement | Added `raw` suboption for data definitions (allows MVS program to set defaults) | Backward compatible |
| 1.3.5.0 | Bug Fix | Enhanced error messages to include severe dynamic allocation error descriptions | Backward compatible |
| 1.3.5.0 | Bug Fix | Fixed crash when certain dataset error messages were printed | Backward compatible |
| 1.3.5.0 | Bug Fix | Fixed inability to allocate dataset concatenation when unit suboption specified | Backward compatible |
| 1.3.6.2 | Bug Fix | Fixed error allocating z/OS UNIX path with read-write access when read-only requested with statusgroup argument | Backward compatible |
| 1.3.6.2 | Bug Fix | Fixed argument parsing failure with statusgroup option in dataset/file concatenation | Backward compatible |

### JSON Output

| Version Range | JSON Support |
|---------------|--------------|
| 1.3.0.x | ✗ Not available |
| 1.3.1.0+ | ✓ Available (`-j` flag) |

### Compatibility Notes

- All enhancements are additive (new options)
- No breaking changes across any version
- JSON output added in 1.3.1.0
- Identical changes to mvscmd (non-authorized version)

---

## dtouch - Dataset Creation

### Changes by Version

| Version | Change Type | Description | Compatibility Notes |
|---------|-------------|-------------|---------------------|
| 1.3.1.0 | Enhancement | Added JSON output support (`-j` flag) | Not available in 1.3.0.x |
| 1.3.3.0 | Bug Fix | Fixed infinite loop when dataset name has no periods | Backward compatible |
| 1.3.3.0 | Bug Fix | Fixed allocation failure for datasets >2GB due to improper size calculation | Backward compatible |
| 1.3.3.0 | Bug Fix | Changed size calculation: 1KB=1024 bytes, 1MB=1024KB, 1GB=1024MB | Backward compatible |
| 1.3.4.0 | Enhancement | Added `-u` option to specify device unit | Backward compatible |
| 1.3.5.0 | Bug Fix | Enhanced error messages to include severe dynamic allocation error descriptions | Backward compatible |
| 1.4.0.0 | Enhancement | `-s` and `-e` options support new BLK suffix to request space in block units | Not available in 1.3.x |
| 1.4.0.0 | Enhancement | Added `-C` option to specify average data block length (used with BLK suffix) | Not available in 1.3.x |

### JSON Output

| Version Range | JSON Support |
|---------------|--------------|
| 1.3.0.x | ✗ Not available |
| 1.3.1.0+ | ✓ Available (`-j` flag) |

### Compatibility Notes

- **BLK suffix**: Only available in 1.4.0.0+, not in any 1.3.x version
- **`-C` option**: Only available in 1.4.0.0+, not in any 1.3.x version
- **Standard suffixes**: K/KB, M/MB, G/GB, C/CYL, T/TRK (availability not documented, assumed present in all versions)
- JSON output not available in 1.3.0.x

---

## dcat - Dataset Content Reader

### Changes by Version

| Version | Change Type | Description | Compatibility Notes |
|---------|-------------|-------------|---------------------|
| 1.3.4.1 | Bug Fix | Fixed abend when reading datasets containing JSON with quotes and control characters | Backward compatible |
| 1.3.5.0 | Bug Fix | Fixed abend when reading datasets containing JSON with quotes and control characters | Backward compatible |
| 1.4.0.0 | Behavior Change | NULL bytes (0x00) converted to spaces before printing | **Output format differs from 1.3.x** |
| 1.4.0.0 | Behavior Change | Unprintable characters converted to spaces before printing | **Output format differs from 1.3.x** |
| 1.4.0.0 | Enhancement | Added `-b` argument to leave unprintable characters unchanged | Not available in 1.3.x |

### JSON Output

| Version Range | JSON Support |
|---------------|--------------|
| Unknown | ✓ Available (`-j` and `-J` flags) - version not documented in release notes |

### Compatibility Notes

- **Breaking change in 1.4.0.0**: Output format differs between versions
  - **1.3.x behavior**: Unprintable characters passed through as-is
  - **1.4.0.0+ behavior**: NULL bytes and unprintable characters converted to spaces (unless `-b` used)
- **Impact**: Byte-for-byte output may differ between 1.3.x and 1.4.0.0+
- **Text datasets**: Both versions produce usable output
- **Binary datasets**: Output will differ unless `-b` flag used in 1.4.0.0+

---

## decho - Write to Dataset

### Changes by Version

| Version | Change Type | Description | Compatibility Notes |
|---------|-------------|-------------|---------------------|
| 1.3.5.0 | Enhancement | Improved error message BGYSC0705E (when writing to PDS/PDSE without member name) | Backward compatible |
| 1.3.5.0 | Bug Fix | Now returns RC=8 and displays error BGYSC0706E when appending to full dataset | Backward compatible |

### JSON Output

| Version Range | JSON Support |
|---------------|--------------|
| All versions | ✗ Not supported (writes to dataset) |

### Compatibility Notes

- No breaking changes across any version
- All changes are bug fixes or error message improvements

---

## drm - Delete Dataset

### Changes by Version

| Version | Change Type | Description | Compatibility Notes |
|---------|-------------|-------------|---------------------|
| 1.3.3.0 | Bug Fix | Fixed error when deleting datasets with wildcard in HLQ (incorrect BGYSC1503E message) | Backward compatible |
| 1.3.5.0 | Enhancement | Added `-n` argument to uncatalog dataset without scratching from VTOC | Backward compatible |
| 1.4.1.0 | Enhancement | Added `-p` option to purge non-VSAM datasets (force deletion despite retention period) | Not available in 1.3.x or 1.4.0.x |

### JSON Output

| Version Range | JSON Support |
|---------------|--------------|
| All versions | ✗ Not supported (deletes datasets) |

### Compatibility Notes

- **`-p` option**: Only available in 1.4.1.0+, not in 1.3.x or 1.4.0.x
- **`-n` option**: Available from 1.3.5.0+
- All other options available in all versions

---

## opercmd - Operator Command Executor

### Changes by Version

| Version | Change Type | Description | Compatibility Notes |
|---------|-------------|-------------|---------------------|
| 1.3.0.2 | Bug Fix | Fixed abend SD22 R=00000020 on some systems | Backward compatible |
| 1.3.2.0 | Enhancement | EMCS console now deleted after deactivation (prevents resource consumption) | Backward compatible |
| 1.3.2.0 | Enhancement | Retry with varying console names if two instances run simultaneously by same user | Backward compatible |

### JSON Output

| Version Range | JSON Support |
|---------------|--------------|
| Unknown | ✓ Available (`-j` and `-J` flags) - version not documented in release notes |

### Compatibility Notes

- No breaking changes across any version
- All changes are bug fixes or behavioral improvements

---

## jls - Job Listing

### Changes by Version

| Version | Change Type | Description | Compatibility Notes |
|---------|-------------|-------------|---------------------|
| 1.3.2.0 | Enhancement | Added `job_type` field | New field in JSON output |
| 1.3.3.0 | Enhancement | Status field has new possible values: SCAN and EOM | Backward compatible |
| 1.3.4.0 | Enhancement | Added fields: executiontime, executionseconds, system, subsystem, onode, xnode, membname | New fields in JSON output |
| 1.3.4.0 | Bug Fix | Fixed issue adding extra character to jobtype field | Backward compatible |
| 1.3.5.0 | Enhancement | Added fields: cputime, srbtime (available via `-l` and `-o` options) | New fields in JSON output |
| 1.3.6.0 | Enhancement | Jobs on hold have status "HOLD" until released or canceled | Backward compatible |
| 1.3.6.0 | Enhancement | Completion code for NOEXEC jobs shows '?' instead of '0000' | Backward compatible |
| 1.3.6.3 | Bug Fix | Fixed error in handling job step information (caused crash or incomplete data) | Backward compatible |

### JSON Output

| Version Range | JSON Support |
|---------------|--------------|
| Unknown | ✓ Available (`-j` and `-J` flags) - version not documented in release notes |

### Core Fields (Assumed Present in All Versions)

- `job_name`
- `job_id`
- `owner`
- `status`
- `ret_code`

**Note**: Core field list not explicitly documented in release notes, inferred from field additions.

### Additional Fields by Version

| Version | New Fields |
|---------|------------|
| 1.3.2.0+ | `job_type` |
| 1.3.4.0+ | `executiontime`, `executionseconds`, `system`, `subsystem`, `onode`, `xnode`, `membname` |
| 1.3.5.0+ | `cputime`, `srbtime` |

### Compatibility Notes

- Core fields stable across all versions
- New fields added over time but don't break parsing of existing fields
- JSON structure remains backward compatible (new fields are additions)

---

## zoaversion - ZOAU Version Information

### Changes by Version

| Version | Change Type | Description | Compatibility Notes |
|---------|-------------|-------------|---------------------|
| 1.3.2.0 | Enhancement | Added `zoauversion` symlink for consistent naming | Backward compatible |
| 1.3.2.0 | Enhancement | Added `-j` argument for JSON output | Not available in 1.3.0.x or 1.3.1.x |
| 1.3.3.0 | Enhancement | Health check (`-c`) now checks temporary directory | Backward compatible |

### JSON Output

| Version Range | JSON Support |
|---------------|--------------|
| 1.3.0.x - 1.3.1.x | ✗ Not available |
| 1.3.2.0+ | ✓ Available (`-j` flag) |

### Compatibility Notes

- Text output format stable across all versions
- JSON output not available in 1.3.0.x or 1.3.1.x
- `zoauversion` symlink available from 1.3.2.0+ (in addition to `zoaversion`)

---

## Summary Tables

### JSON Output Availability Matrix

| Command | 1.3.0.x | 1.3.1.x | 1.3.2.0+ | 1.4.x | Notes |
|---------|---------|---------|----------|-------|-------|
| mvscmd | ✗ | ✓ | ✓ | ✓ | Added 1.3.1.0 |
| mvscmdauth | ✗ | ✓ | ✓ | ✓ | Added 1.3.1.0 |
| jls | ? | ? | ? | ? | Not documented |
| opercmd | ? | ? | ? | ? | Not documented |
| dtouch | ✗ | ✓ | ✓ | ✓ | Added 1.3.1.0 |
| zoaversion | ✗ | ✗ | ✓ | ✓ | Added 1.3.2.0 |
| dcat | ? | ? | ? | ? | Not documented |
| decho | N/A | N/A | N/A | N/A | No JSON support |
| drm | N/A | N/A | N/A | N/A | No JSON support |

### Breaking Changes

| Command | Version | Change | Impact |
|---------|---------|--------|--------|
| dcat | 1.4.0.0 | NULL bytes and unprintable characters converted to spaces | Output format differs from 1.3.x |

### Version-Specific Features

| Feature | Available In | Not Available In |
|---------|--------------|------------------|
| dtouch `-C` option | 1.4.0.0+ | 1.3.x |
| dtouch BLK suffix | 1.4.0.0+ | 1.3.x |
| drm `-p` option | 1.4.1.0+ | 1.3.x, 1.4.0.x |
| dcat `-b` flag | 1.4.0.0+ | 1.3.x |
| dtouch JSON output | 1.3.1.0+ | 1.3.0.x |
| zoaversion JSON output | 1.3.2.0+ | 1.3.0.x, 1.3.1.x |
| mvscmd/mvscmdauth JSON | 1.3.1.0+ | 1.3.0.x |

---

## Version Detection

### zoaversion Command Output

**Command**:
```bash
zoaversion
```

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

### JSON Output (1.3.2.0+)

**Command**:
```bash
zoaversion -j
```

**Availability**: Only in 1.3.2.0 and later (not available in 1.3.0.x or 1.3.1.x)

**Note**: JSON structure not documented in release notes. Text parsing method works in all versions.

---

## Change Log

- **Initial Version**: Based on ZOAU release notes through 1.4.1.1
- **Scope**: Command-line utilities only (Python library changes excluded)
- **Purpose**: Technical reference for ZOAU command compatibility
