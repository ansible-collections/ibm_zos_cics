# -*- coding: utf-8 -*-

# (c) Copyright IBM Corp. 2026
# Apache License, Version 2.0 (see https://opensource.org/licenses/Apache-2.0)

# Produces the return values of ibm.ibm_zos_core modules by running the *installed*
# version of the real module code, with only the z/OS boundary (the process/ZOAU call)
# mocked. The only fixtures are raw z/OS text, so the response structure always matches
# the ibm_zos_core version the tests run against and never needs to be duplicated here.

from __future__ import absolute_import, division, print_function

__metaclass__ = type

import contextlib
import json

from ansible.module_utils import basic
from ansible.module_utils.common.text.converters import to_bytes

try:
    from unittest.mock import MagicMock, patch
except ImportError:
    from mock import MagicMock, patch

try:
    # ansible-core 2.19+ requires a serialization profile to be set for module args
    from ansible.module_utils.testing import patch_module_args
except ImportError:
    @contextlib.contextmanager
    def patch_module_args(args):
        with patch.object(basic, "_ANSIBLE_ARGS", to_bytes(json.dumps({"ANSIBLE_MODULE_ARGS": args}))):
            yield

from ansible_collections.ibm.ibm_zos_core.plugins.modules import zos_operator, zos_tso_command

OPERATOR_PRELUDE = [
    "MV2C       2024128  16:01:05.00             ISF031I CONSOLE ANSI0000 ACTIVATED",
    "MV2C       2024128  16:01:05.00            -{0} ",
]


# BaseException so that zos_core modules' own `except Exception` handlers can't swallow the exit
class _ModuleExit(BaseException):
    def __init__(self, kwargs):
        super(_ModuleExit, self).__init__()
        self.kwargs = kwargs


def _exit_json(self, **kwargs):
    raise _ModuleExit(kwargs)


def _fail_json(self, **kwargs):
    kwargs["failed"] = True
    raise _ModuleExit(kwargs)


def _run_real_module(module_main, module_args):
    with patch_module_args(module_args), \
            patch.object(basic.AnsibleModule, "exit_json", _exit_json), \
            patch.object(basic.AnsibleModule, "fail_json", _fail_json):
        try:
            module_main()
        except _ModuleExit as e:
            return e.kwargs
    raise AssertionError("ibm_zos_core module did not exit")


def run_zos_tso_command(command, stdout_lines, rc=0):
    """Return what zos_tso_command returns when the command produces these stdout lines."""
    with patch.object(basic.AnsibleModule, "run_command", return_value=(rc, "\n".join(stdout_lines), "")):
        return _run_real_module(zos_tso_command.main, {"commands": command})


def run_zos_operator(command, response_lines):
    """Return what zos_operator returns when the console responds with these lines."""
    prelude = [line.format(command) for line in OPERATOR_PRELUDE]
    response = MagicMock(rc=0, stdout_response="\n".join(prelude + response_lines), stderr_response="")
    with patch.object(zos_operator, "opercmd", MagicMock(execute=MagicMock(return_value=response))), \
            patch.object(zos_operator.zoau_version_checker, "is_zoau_version_higher_than", return_value=True):
        return _run_real_module(zos_operator.main, {"cmd": command})
