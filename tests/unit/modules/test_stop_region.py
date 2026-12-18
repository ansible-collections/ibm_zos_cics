# -*- coding: utf-8 -*-

# (c) Copyright IBM Corp. 2024
# Apache License, Version 2.0 (see https://opensource.org/licenses/Apache-2.0)
import pytest

from mock import MagicMock
from ansible_collections.ibm.ibm_zos_cics.plugins.modules import (
    stop_region
)
from ansible_collections.ibm.ibm_zos_core.plugins.module_utils import job as zos_core_job

from ansible_collections.ibm.ibm_zos_cics.tests.unit.helpers.data_set_helper import (
    set_module_args
)

# Tests below replace stop_region.get_jobs_wrapper, so keep a reference to the real one
REAL_GET_JOBS_WRAPPER = stop_region.get_jobs_wrapper

DEFAULT_JOB_ID = "ANS12345"
DEFAULT_MODE = "normal"


class AnsibleExitJson(Exception):
    def __init__(self, args, kwargs) -> None:
        self.args = args
        self.kwargs = kwargs


class AnsibleFailJson(Exception):
    def __init__(self, args, kwargs) -> None:
        self.args = args
        self.kwargs = kwargs


def exit_json(*args, **kwargs):
    if 'changed' not in kwargs:
        kwargs['changed'] = False
    raise AnsibleExitJson(args, kwargs)


def fail_json(*args, **kwargs):
    if 'changed' not in kwargs:
        kwargs['changed'] = False
    raise AnsibleFailJson(args, kwargs)


def initialise_module(monkeypatch, **kwargs):
    initial_args = {
        "job_id": DEFAULT_JOB_ID,
        "mode": DEFAULT_MODE
    }
    initial_args.update(kwargs)
    set_module_args(initial_args)

    stop_module = stop_region.AnsibleStopCICSModule()
    # Mock the ZOAU API check
    stop_region._check_zoau_version = MagicMock(return_value=None)

    # Monkeypatch module exits, so we can assert the correct one
    monkeypatch.setattr(stop_module._module, "fail_json", fail_json)
    monkeypatch.setattr(stop_module._module, "exit_json", exit_json)
    return stop_module


def test_get_job_name_from_query(monkeypatch):
    job_name = "JOBNAM"

    stop_module = initialise_module(monkeypatch)

    stop_region.get_jobs_wrapper = MagicMock(
        return_value=[{
            "job_name": job_name,
            "job_id": DEFAULT_JOB_ID,
            "ret_code": {
                "msg": "AC"
            }
        }]
    )

    with pytest.raises(AnsibleExitJson) as exit_json:
        stop_module.main()

    e = exit_json.value
    assert e.kwargs["job_name"] == job_name
    assert e.kwargs["job_status"] == "EXECUTING"

    stop_region.get_jobs_wrapper.assert_called_once_with(DEFAULT_JOB_ID)


def test_get_job_name_from_query_not_executing(monkeypatch):
    job_name = "JOBNAM"

    stop_module = initialise_module(monkeypatch)

    stop_region.get_jobs_wrapper = MagicMock(
        return_value=[{
            "job_name": job_name,
            "job_id": DEFAULT_JOB_ID,
            "ret_code": {
                "msg": "CC"
            }
        }]
    )

    with pytest.raises(AnsibleExitJson) as exit_json:
        stop_module.main()

    e = exit_json.value
    assert e.kwargs["job_name"] == job_name
    assert e.kwargs["job_status"] == "NOT_EXECUTING"

    stop_region.get_jobs_wrapper.assert_called_once_with(DEFAULT_JOB_ID)


def test_get_job_name_from_query_missing(monkeypatch):
    stop_module = initialise_module(monkeypatch)

    stop_region.get_jobs_wrapper = MagicMock(
        return_value=[]
    )

    with pytest.raises(AnsibleFailJson) as fail_json:
        stop_module.main()

    e = fail_json.value
    assert e.args[0] == f"No jobs found with id {DEFAULT_JOB_ID}"

    stop_region.get_jobs_wrapper.assert_called_once_with(DEFAULT_JOB_ID)


def test_get_job_name_from_query_no_ret_code(monkeypatch):
    job_name = "JOBNAM"

    stop_module = initialise_module(monkeypatch)

    stop_region.get_jobs_wrapper = MagicMock(
        return_value=[{
            "job_name": job_name,
            "job_id": DEFAULT_JOB_ID
        }]
    )

    with pytest.raises(AnsibleFailJson) as fail_json:
        stop_module.main()

    e = fail_json.value
    assert e.args[0] == f"Couldn't determine status for job ID {DEFAULT_JOB_ID} with name JOBNAM"

    stop_region.get_jobs_wrapper.assert_called_once_with(DEFAULT_JOB_ID)


def test_get_job_name_from_query_wrong_job_id(monkeypatch):
    job_name = "JOBNAM"

    stop_module = initialise_module(monkeypatch)

    stop_region.get_jobs_wrapper = MagicMock(
        return_value=[{
            "job_name": job_name,
            "job_id": "ASDF",
            "ret_code": {
                "msg": "CC"
            }
        }]
    )

    with pytest.raises(AnsibleFailJson) as fail_json:
        stop_module.main()

    e = fail_json.value
    assert e.args[0] == f"Couldn't determine job name for job ID {DEFAULT_JOB_ID}"

    stop_region.get_jobs_wrapper.assert_called_once_with(DEFAULT_JOB_ID)


def test_get_job_name_from_query_wrong_no_job_name(monkeypatch):
    job_name = "JOBNAM"

    stop_module = initialise_module(monkeypatch)

    stop_region.get_jobs_wrapper = MagicMock(
        return_value=[{
            "job_id": DEFAULT_JOB_ID,
            "ret_code": {
                "msg": "CC"
            }
        }]
    )

    with pytest.raises(AnsibleFailJson) as fail_json:
        stop_module.main()

    e = fail_json.value
    assert e.args[0] == f"Couldn't determine job name for job ID {DEFAULT_JOB_ID}"

    stop_region.get_jobs_wrapper.assert_called_once_with(DEFAULT_JOB_ID)


def test_get_job_name_from_query_wrong_no_msg(monkeypatch):
    job_name = "JOBNAM"

    stop_module = initialise_module(monkeypatch)

    stop_region.get_jobs_wrapper = MagicMock(
        return_value=[{
            "job_name": job_name,
            "job_id": DEFAULT_JOB_ID,
            "ret_code": {}
        }]
    )

    with pytest.raises(AnsibleFailJson) as fail_json:
        stop_module.main()

    e = fail_json.value
    assert e.args[0] == f"Couldn't determine status for job ID {DEFAULT_JOB_ID} with name JOBNAM"

    stop_region.get_jobs_wrapper.assert_called_once_with(DEFAULT_JOB_ID)


def test_get_jobs_wrapper_no_job_found(monkeypatch):
    # Run the installed ibm_zos_core job_status, mocking only the ZOAU call, so the
    # "not found" shape is whatever the installed ibm_zos_core really returns
    monkeypatch.setattr(zos_core_job, "jobs", MagicMock(fetch_multiple=MagicMock(return_value=[])))

    assert REAL_GET_JOBS_WRAPPER(DEFAULT_JOB_ID) == []


def test_get_jobs_wrapper_returns_found_jobs(monkeypatch):
    entry = MagicMock(
        job_id=DEFAULT_JOB_ID,
        job_type="STC",
        status="AC",
        return_code=None,
        creation_datetime="2026-01-01 00:00:00",
    )
    entry.name = "JOBNAM"
    monkeypatch.setattr(zos_core_job, "jobs", MagicMock(fetch_multiple=MagicMock(return_value=[entry])))

    result = REAL_GET_JOBS_WRAPPER(DEFAULT_JOB_ID)

    assert len(result) == 1
    assert result[0]["job_id"] == DEFAULT_JOB_ID
    assert result[0]["job_name"] == "JOBNAM"
    assert result[0]["ret_code"]["msg"] == "AC"
