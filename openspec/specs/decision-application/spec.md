# decision-application Specification

## Purpose

Applies a fast reversible provisional containment action at detection and replaces it with the twin-validated optimal response on the production emulation, with safe fallback and a complete audit trail.

## Requirements

### Requirement: Provisional tier
The system SHALL apply a reversible, auto-expiring rate-limit to the targeted production node within 1 second of detection.

#### Scenario: Immediate containment
- **WHEN** an attack is detected with confidence at or above theta
- **THEN** a rate-limit rule is active on the targeted node within 1 second and carries an expiry

### Requirement: Optimal replacement
The system SHALL apply the highest-scoring candidate to the production emulation after twin evaluation and SHALL remove the provisional rule so that both rules are never active simultaneously.

#### Scenario: Superseding provisional rule
- **WHEN** the optimal candidate has been chosen
- **THEN** the optimal rule is installed and the provisional rate-limit is removed

### Requirement: Emulation-only enforcement mechanism
The system SHALL enforce rules inside Mininet node namespaces or the emulated Open vSwitch using `iptables`, `tc` or `ovs-ofctl` commands only, with no Ryu controller dependency in the M1–M6 scope.

#### Scenario: Rule application boundary
- **WHEN** any response rule is applied
- **THEN** the target is a Mininet namespace or the emulated OVS bridge, never a host interface

### Requirement: End-to-end latency bound
The system SHALL complete detection, provisional application, twin sync, testing and optimal application within 8 seconds total.

#### Scenario: Timed pipeline
- **WHEN** a full response cycle is executed
- **THEN** the measured elapsed time from detection to optimal rule installation is at most 8 seconds

### Requirement: Fallback on sync or evaluation failure
If twin synchronisation or candidate evaluation fails, the system SHALL keep the provisional action, log the reason and flag the incident for manual review.

#### Scenario: Sync failure
- **WHEN** flow-level synchronisation fails or fidelity is below threshold
- **THEN** the provisional rate-limit remains active, the failure is logged and the incident is flagged for manual review

### Requirement: Rule application error handling
If a rule update fails, the system SHALL log the failure, roll back the partial change safely and attempt an alternative rule update path.

#### Scenario: Switch rule rejection
- **WHEN** the emulated switch rejects a flow rule
- **THEN** partial changes are undone, the error is logged and an alternative rule path is attempted

### Requirement: Rollback and operator override
The system SHALL support rollback of an applied action and operator override of an autonomous response.

#### Scenario: Analyst override
- **WHEN** an analyst triggers rollback or override
- **THEN** the applied rule is removed or replaced as requested and the action is recorded

### Requirement: Audit trail
The system SHALL log the detection event, all candidates, `C`, `D`, scores, chosen action, timestamps and any override to the evaluation/event store.

#### Scenario: Incident review
- **WHEN** an incident completes
- **THEN** the stored audit record allows reconstruction of every score and decision with timestamps
