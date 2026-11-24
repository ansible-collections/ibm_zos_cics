## Purpose

Defines how the `stop_region` task locates a running CICS region's job, shuts it down or cancels it, and waits for it to end, using ZOAU command-line tools.

## ADDED Requirements

### Requirement: Region job is located with jls
The task SHALL find the CICS job with ZOAU `jls` JSON output, by job name when a name is given and by job ID when only an ID is given, and SHALL treat status `AC` as executing and any other status as not executing.

#### Scenario: Name only, one active job
- **WHEN** `job_name` is given and `jls` lists exactly one job of that name with status `AC`
- **THEN** the task takes its job ID, treats it as executing, and proceeds to stop it

#### Scenario: Name only, no job with that name
- **WHEN** `job_name` is given and `jls` lists no job with that name
- **THEN** the task fails with `Job with name <name> not found`

#### Scenario: Name only, none executing
- **WHEN** `job_name` is given and jobs with that name exist but none has status `AC`
- **THEN** the task makes no change and reports success with `changed` false

#### Scenario: Name only, several active jobs
- **WHEN** more than one job with that name is executing
- **THEN** the task fails with `Cannot disambiguate between multiple running jobs with the same name (<name>). Use `job_id` as a parameter to specify the correct job.`

#### Scenario: Name and ID, job not executing
- **WHEN** both are given and the matching job's status is not `AC`
- **THEN** the task makes no change and reports success with `changed` false

#### Scenario: Name and ID, no such combination
- **WHEN** no listed job matches both the name and the ID
- **THEN** the task fails with `No jobs found with name <name> and ID <id>`

#### Scenario: ID only
- **WHEN** only `job_id` is given
- **THEN** the job's name and state are obtained as in `job-status-query`

### Requirement: Normal and immediate shutdown use the operator command
For modes `normal` and `immediate`, the task SHALL issue `MODIFY <job>,CEMT PERFORM SHUTDOWN` (with `IMMEDIATE` for immediate mode) using ZOAU `opercmd`, appending `SDTRAN(<tran>)` or `NOSDTRAN` when requested.

#### Scenario: Normal shutdown
- **WHEN** mode is `normal` and no SDTRAN options are set
- **THEN** `opercmd` is run with `MODIFY <job>,CEMT PERFORM SHUTDOWN`

#### Scenario: Immediate with SDTRAN
- **WHEN** mode is `immediate` and `sdtran` is `CESD`
- **THEN** the command is `MODIFY <job>,CEMT PERFORM SHUTDOWN IMMEDIATE SDTRAN(CESD)`

#### Scenario: Console not defined to CICS
- **WHEN** the operator output contains `DFHAC2015`
- **THEN** the task fails with the same console-not-defined message as before

#### Scenario: Console autoinstall failed
- **WHEN** the operator output contains `DFHAC2032`
- **THEN** the task fails with the same autoinstall-failed message as before

### Requirement: Cancel uses jcan
For mode `cancel`, the task SHALL cancel the job with the ZOAU `jcan` command by job name and ID, and SHALL fail with `Error running job cancel command` when the command's exit code is not 0.

#### Scenario: Cancel succeeds
- **WHEN** mode is `cancel` and `jcan` exits 0
- **THEN** the task waits for the job to end

#### Scenario: Cancel fails
- **WHEN** `jcan` exits non-zero
- **THEN** the task fails with `Error running job cancel command`

### Requirement: Task waits for the job to end
After a stop request, the task SHALL poll the job's status every 15 seconds until it is no longer executing, or fail with `Timeout reached before region successfully stopped` when `timeout` seconds pass (0 or less means no limit), and SHALL report `changed` true on a clean stop.

#### Scenario: Region stops in time
- **WHEN** the job stops within the timeout
- **THEN** the task succeeds with `changed` true

#### Scenario: Region does not stop
- **WHEN** the job is still executing at the timeout
- **THEN** the task fails with the timeout message

### Requirement: Every command is recorded, and polling is bounded
The task SHALL record each distinct command it ran (status check, operator command, cancel) in `executions` with a name, exit code, and the raw `rc`, `stdout`, `stderr`, and `cmd` in `return`, and SHALL NOT add one entry per poll: the status check made while waiting is represented by its most recent result only.

#### Scenario: Long wait
- **WHEN** a stop takes 40 polls
- **THEN** `executions` holds one status entry for the wait, reflecting the last poll, not 40

#### Scenario: Failed stop
- **WHEN** the task fails
- **THEN** `executions` contains every command that ran before the failure

### Requirement: Remote commands are not subject to shell injection
Job names, job IDs, SDTRAN transaction names, and the operator command text SHALL be passed to the remote command so that shell metacharacters in them have no effect.

#### Scenario: Metacharacter in job name
- **WHEN** `job_name` contains `;`, `$(...)`, quotes, or backticks
- **THEN** it is delivered as literal text to `jls`/`opercmd`/`jcan`, or the task fails validation, and no additional command runs
