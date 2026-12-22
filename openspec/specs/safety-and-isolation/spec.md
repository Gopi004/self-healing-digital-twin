# safety-and-isolation Specification

## Purpose

Enforces the non-negotiable safety boundaries of the capstone: verified twin isolation, emulation-only attack and rule execution, error handling, structured logging and protection of secrets and dataset files.

## Requirements

### Requirement: Verified namespace isolation
The system SHALL prove by automated test that no action applied inside the twin can affect production traffic or nodes.

#### Scenario: Isolation test
- **WHEN** the isolation test applies isolate, block and rate-limit actions in the twin
- **THEN** production reachability, active connections and traffic volume remain unchanged

### Requirement: Emulation-only attack and rule scope
The system SHALL restrict attack generation and rule application to Mininet host namespaces and the emulated switch, and SHALL refuse targets or interfaces outside that scope.

#### Scenario: Out-of-scope rule target
- **WHEN** a response action names a host interface or an address outside the topology subnet
- **THEN** the action is refused and the refusal is logged

### Requirement: Safe provisional response
The provisional rate-limit SHALL be reversible, auto-expiring and incapable of cascading failures across dependent nodes.

#### Scenario: Provisional expiry
- **WHEN** the provisional rule's expiry time passes without replacement
- **THEN** the rule is removed automatically

### Requirement: Structured error handling
The system SHALL skip and log malformed flow data, fall back to the provisional action on sync failure, retain the provisional action and alert when no candidate is acceptable, and retry dashboard update failures without halting the pipeline.

#### Scenario: Malformed flow data
- **WHEN** a captured flow record is malformed
- **THEN** the record is skipped, a structured log entry is written and classification continues

### Requirement: Structured audit logging
All components SHALL emit structured logs with timestamps covering detection events, candidates, `C`, `D`, scores, chosen actions, fallbacks and overrides.

#### Scenario: Log correlation
- **WHEN** an incident is audited
- **THEN** timestamped structured entries allow correlation of detection, evaluation, application and any override

### Requirement: Secrets and dataset protection
The system SHALL keep credentials and keys out of chat, git and spec files, and SHALL keep CICIDS2017 CSVs out of git using a download script and `.gitignore`.

#### Scenario: Repository check
- **WHEN** git status is inspected after dataset download
- **THEN** no CICIDS2017 CSV or credential file is tracked or staged
