## Purpose

Defines how the collection finds a job's name and run state from its job ID using ZOAU, so that `stop_region` can decide whether a CICS region is running.

## ADDED Requirements

### Requirement: Job name and state come from jls
Given a job ID, the module SHALL run the ZOAU `jls` command with JSON output for that ID and report the job's name and whether it is executing.

#### Scenario: Job is active
- **WHEN** `jls` returns exactly one job with the requested ID, a name, and status `AC`
- **THEN** the module succeeds with that `job_name` and `job_status` `EXECUTING`, unchanged

#### Scenario: Job has ended
- **WHEN** `jls` returns the job with a status other than `AC`, such as `CC`
- **THEN** the module succeeds with `job_status` `NOT_EXECUTING`

### Requirement: Missing job gives a clear failure
When no job with the requested ID exists, the module SHALL fail with the message `No jobs found with id <id>`.

#### Scenario: Unknown job ID
- **WHEN** `jls` exits non-zero with message `BGYSC3503E`
- **THEN** the module fails with `No jobs found with id <id>`

#### Scenario: Empty job list
- **WHEN** `jls` succeeds and returns no jobs
- **THEN** the module fails with the same message

### Requirement: Unusable results are rejected explicitly
The module SHALL fail with a message naming the problem when the result is ambiguous or incomplete, and SHALL NOT report such cases as success or as a missing job.

#### Scenario: More than one job
- **WHEN** `jls` returns two jobs for the ID
- **THEN** the module fails with `Multiple jobs found with ID <id>`

#### Scenario: Wrong ID or no name
- **WHEN** the returned job's ID differs from the request or it has no name
- **THEN** the module fails with `Couldn't determine job name for job ID <id>`

#### Scenario: No status
- **WHEN** the returned job has no status
- **THEN** the module fails with `Couldn't determine status for job ID <id> with name <name>`

#### Scenario: Output is not JSON
- **WHEN** `jls` exits 0 but prints text that is not valid JSON
- **THEN** the module fails reporting unexpected `jls` output, not "No jobs found"

#### Scenario: Other jls failure
- **WHEN** `jls` exits non-zero without `BGYSC3503E`, times out, or cannot be started
- **THEN** the module fails with a message including the exit code and standard error, not an unhandled exception

### Requirement: Job ID is not interpreted by a shell
The job ID SHALL be passed to `jls` as a literal argument so that shell metacharacters in it have no effect.

#### Scenario: Injection attempt in job ID
- **WHEN** the job ID is `JOB00001; touch /tmp/x`
- **THEN** it is passed as one literal argument, `jls` finds no such job, and nothing else runs
