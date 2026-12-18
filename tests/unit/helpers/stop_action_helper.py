# Builds the responses the stop_region action plugin receives from ibm_zos_core by running
# the installed ibm_zos_core modules (see zos_core_output_helper), so the structure of these
# responses always matches the ibm_zos_core version under test.

from ansible_collections.ibm.ibm_zos_cics.tests.unit.helpers.zos_core_output_helper import (
    run_zos_operator,
    run_zos_tso_command,
)

CONSOLE_UNDEFINED = "UNDEFINED"
CONSOLE_AUTOINSTALL_FAIL = "AUTOINSTALL"

SHUTDOWN_COMMAND = "MODIFY AN1234,CEMT PERFORM SHUTDOWN"


def get_operator_shutdown_response(console=None):
    content_msg = "MV2C       2024128  16:01:05.00             "
    if console == CONSOLE_UNDEFINED:
        content_msg += "+DFHAC2015  AN1234   Console ANSI0000 has not been defined to CICS. Input is ignored."
    elif console == CONSOLE_AUTOINSTALL_FAIL:
        content_msg += (
            "+DFHAC2032  AN1234   CICS autoinstall for console ANSI0000 has failed."
        )

    return run_zos_operator(SHUTDOWN_COMMAND, [content_msg])


def get_tso_status_response(
    jobname="LINKJOB",
    running=1,
    stopped=1,
    running_job_id="JOB12345",
    stopped_job_id="JOB98765",
):
    lines = ["STATUS {0}".format(jobname)]
    for i in range(running):
        lines.append(
            "IKJ56211I JOB {0}({1}) EXECUTING".format(jobname, running_job_id)
        )
    for i in range(stopped):
        lines.append(
            "IKJ56192I JOB {0}({1}) ON OUTPUT QUEUE".format(jobname, stopped_job_id)
        )

    return run_zos_tso_command("STATUS {0}".format(jobname), lines)
