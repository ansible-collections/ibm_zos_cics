# -*- coding: utf-8 -*-

# (c) Copyright IBM Corp. 2026
# Apache License, Version 2.0 (see https://opensource.org/licenses/Apache-2.0)

# Verifies that the collection copes with the zoautil_py API of every supported ZOAU major
# release line. ZOAU cannot be installed in CI, so zoautil_py is replaced by the fakes in
# zoau_helper, which reproduce the behaviour of each line (see that module for details).

from __future__ import absolute_import, division, print_function

__metaclass__ = type

import pytest

try:
    from unittest.mock import MagicMock, patch
except ImportError:
    from mock import MagicMock, patch

from ansible_collections.ibm.ibm_zos_cics.plugins.module_utils import _global_catalog as global_catalog
from ansible_collections.ibm.ibm_zos_cics.plugins.module_utils._response import MVSExecutionException
from ansible_collections.ibm.ibm_zos_cics.plugins.modules import region_jcl
from ansible_collections.ibm.ibm_zos_cics.tests.unit.helpers.zoau_helper import (
    ZOAU_1_3,
    ZOAU_1_4,
    ZOAUResponse,
    DatasetWriteError,
    get_zoau,
)
from ansible_collections.ibm.ibm_zos_core.plugins.module_utils.zos_mvs_raw import MVSCmdResponse

# Other unit tests replace this function on the module without restoring it, so keep a
# reference to the real one from import (collection) time.
REAL_EXECUTE_DFHRMUTL = global_catalog._execute_dfhrmutl

DATA_SET = "TEST.DATA.START"
JCL = "//APPLID JOB\n//STEP EXEC PGM=DFHSIP"
SYSPRINT_CONTENT = " REASON: X'A8'\n GLOBAL CATALOG RECORDS"

WRITE_FAILURES = [
    pytest.param(ZOAU_1_3, ZOAUResponse(rc=8, stderr_response="write failed"), id="1.3.x-DatasetWriteException"),
    pytest.param(ZOAU_1_4, DatasetWriteError("Unable to open dataset for writing."), id="1.4.x-DatasetWriteError"),
    pytest.param(ZOAU_1_4, ValueError("Line 3 of length 90 exceeds max_record_length: 80."), id="1.4.x-ValueError"),
    pytest.param(ZOAU_1_4, FileExistsError("Unable to locate //'TEST.DATA.START'"), id="1.4.x-FileExistsError"),
]

READ_FAILURES = [
    pytest.param(
        ZOAU_1_3, ZOAUResponse(rc=8, stderr_response="read failed"),
        id="1.3.x-ZOAUException",
        marks=pytest.mark.xfail(
            strict=True,
            reason="Existing bug: _execute_dfhrmutl builds MVSExecutionException with msg/rc/stdout/stderr "
                   "arguments, which its constructor does not accept"
        ),
    ),
    pytest.param(ZOAU_1_4, OSError(67, "Unable to read dataset"), id="1.4.x-OSError"),
]


def _write_jcl(zoau):
    with patch.object(region_jcl, "datasets", zoau.datasets), patch.object(region_jcl, "exceptions", zoau.exceptions):
        return region_jcl.AnsibleRegionJCLModule._write_jcl_to_data_set(JCL, DATA_SET)


def _execute_dfhrmutl(zoau):
    mvscmd = MagicMock()
    mvscmd.execute.return_value = MVSCmdResponse(rc=0, stdout="", stderr="")
    # The z/OS data set definitions need ZOAU to be importable
    with patch.object(global_catalog, "datasets", zoau.datasets), \
            patch.object(global_catalog, "exceptions", zoau.exceptions), \
            patch.object(global_catalog, "MVSCmd", mvscmd), \
            patch.object(global_catalog, "OutputDefinition", MagicMock(return_value=MagicMock(name="sysprint"))), \
            patch.object(global_catalog, "DatasetDefinition"), \
            patch.object(global_catalog, "InputDefinition"), \
            patch.object(global_catalog, "DDStatement"):
        return REAL_EXECUTE_DFHRMUTL("CICS.CATALOG.DFHGCD", "CICS.SDFHLOAD", "PRINT")


@pytest.mark.parametrize("zoau_version", [ZOAU_1_3, ZOAU_1_4])
def test_region_jcl_write_succeeds(zoau_version):
    zoau = get_zoau(zoau_version)

    executions = _write_jcl(zoau)

    zoau.datasets.write.assert_called_once_with(DATA_SET, JCL)
    assert len(executions) == 1
    # ZOAU 1.4.x no longer returns the return code, but a successful write is always rc 0
    assert executions[0]["rc"] == 0


@pytest.mark.parametrize("zoau_version,write_error", WRITE_FAILURES)
def test_region_jcl_write_failure_is_reported(zoau_version, write_error):
    zoau = get_zoau(zoau_version, write_error=write_error)

    with pytest.raises(MVSExecutionException) as e:
        _write_jcl(zoau)

    assert e.value.message == "Failed to copy JCL content to data set"
    assert len(e.value.executions) == 1
    assert isinstance(e.value.executions[0]["rc"], int)
    assert e.value.executions[0]["rc"] != 0


@pytest.mark.parametrize("zoau_version", [ZOAU_1_3, ZOAU_1_4])
def test_global_catalog_sysprint_is_read_and_deleted(zoau_version):
    zoau = get_zoau(zoau_version, read_content=SYSPRINT_CONTENT)

    response = _execute_dfhrmutl(zoau)

    assert response.stdout == SYSPRINT_CONTENT
    zoau.datasets.delete.assert_called_once()
    assert zoau.datasets.read.call_args[0][0] == zoau.datasets.delete.call_args[0][0]


@pytest.mark.parametrize("zoau_version,read_error", READ_FAILURES)
def test_global_catalog_sysprint_read_failure_is_reported(zoau_version, read_error):
    zoau = get_zoau(zoau_version, read_error=read_error)

    with pytest.raises(MVSExecutionException) as e:
        _execute_dfhrmutl(zoau)

    assert "Unable to read SYSPRINT dataset" in e.value.message
