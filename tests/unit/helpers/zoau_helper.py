# -*- coding: utf-8 -*-

# (c) Copyright IBM Corp. 2026
# Apache License, Version 2.0 (see https://opensource.org/licenses/Apache-2.0)

# ZOAU (zoautil_py) cannot be installed in CI, so these fakes reproduce the parts of the
# zoautil_py ``datasets`` and ``exceptions`` modules that the collection uses, as they
# behave in each ZOAU major release line. They are modelled on the zoautil_py source:
#
#   1.3.x  datasets.write(...) -> int, raises DatasetWriteException(response)
#          datasets.read(...)  -> str, raises ZOAUException(response)
#   1.4.x  datasets.write(...) -> None, raises ValueError / FileExistsError / DatasetWriteError
#          datasets.read(...)  -> str, does not raise ZOAU exceptions (I/O errors surface as OSError)
#
# The behaviour is stable across the releases within a line, so one fake per line is enough.

from __future__ import absolute_import, division, print_function

__metaclass__ = type

from collections import namedtuple
from types import SimpleNamespace

try:
    from unittest.mock import MagicMock
except ImportError:
    from mock import MagicMock

ZOAUApi = namedtuple("ZOAUApi", ["datasets", "exceptions"])

ZOAU_1_3 = "1.3.x"
ZOAU_1_4 = "1.4.x"

WRITE_FAILURE_RC = 8


class ZOAUResponse(object):
    def __init__(self, rc=WRITE_FAILURE_RC, stdout_response="", stderr_response=""):
        self.rc = rc
        self.stdout_response = stdout_response
        self.stderr_response = stderr_response

    def __str__(self):
        return "rc={0} stdout={1} stderr={2}".format(self.rc, self.stdout_response, self.stderr_response)


class _ZOAUExtendableException(Exception):
    def __init__(self, response_obj):
        super(_ZOAUExtendableException, self).__init__(str(response_obj))
        self.response = response_obj


class ZOAUException(_ZOAUExtendableException):
    pass


class DatasetWriteException(_ZOAUExtendableException):
    pass


class DatasetWriteError(Exception):
    pass


def _exceptions(version):
    exceptions = SimpleNamespace(
        ZOAUException=ZOAUException,
        DatasetWriteException=DatasetWriteException,
    )
    if version == ZOAU_1_4:
        exceptions.DatasetWriteError = DatasetWriteError
    return exceptions


def zoau_1_3(write_error=None, read_error=None, read_content=""):
    """ZOAU 1.3.x: write returns the rc and failures raise exceptions carrying a response.

    write_error / read_error: a ZOAUResponse to raise inside the matching exception.
    """
    def write(dataset_name, content, append=False, **kwargs):
        if write_error is not None:
            raise DatasetWriteException(write_error)
        return 0

    def read(dataset, **kwargs):
        if read_error is not None:
            raise ZOAUException(read_error)
        return read_content

    datasets = SimpleNamespace(
        write=MagicMock(side_effect=write),
        read=MagicMock(side_effect=read),
        delete=MagicMock(return_value=0),
    )
    return ZOAUApi(datasets, _exceptions(ZOAU_1_3))


def zoau_1_4(write_error=None, read_error=None, read_content=""):
    """ZOAU 1.4.x: write returns None and failures are plain Python or ZOAU *Error exceptions.

    write_error / read_error: the exception instance to raise.
    """
    def write(dataset_name, content, append=False, **kwargs):
        if write_error is not None:
            raise write_error
        return None

    def read(dataset_name=None, **kwargs):
        if read_error is not None:
            raise read_error
        return read_content

    datasets = SimpleNamespace(
        write=MagicMock(side_effect=write),
        read=MagicMock(side_effect=read),
        delete=MagicMock(return_value=0),
    )
    return ZOAUApi(datasets, _exceptions(ZOAU_1_4))


def get_zoau(version, write_error=None, read_error=None, read_content=""):
    factory = zoau_1_3 if version == ZOAU_1_3 else zoau_1_4
    return factory(write_error=write_error, read_error=read_error, read_content=read_content)
