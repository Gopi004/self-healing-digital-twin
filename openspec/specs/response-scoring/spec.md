# response-scoring Specification

## Purpose

Tests candidate defensive actions on the digital twin and ranks them with a deterministic, explainable score balancing attack containment against service disruption.

## Requirements

### Requirement: Minimum candidate actions
The system SHALL implement at least three callable candidate actions on the twin: isolate node, block source IP and rate-limit traffic.

#### Scenario: Candidate set available
- **WHEN** a response evaluation starts
- **THEN** isolate node, block source IP and rate-limit are each applicable to the twin

### Requirement: Containment measurement
For each candidate, the system SHALL measure containment loss `C` over a short evaluation window while the attack continues to propagate, combining the number of additional nodes compromised and the residual attack traffic ratio, normalised to [0, 1].

#### Scenario: Propagation measured
- **WHEN** a candidate is applied and the evaluation window elapses
- **THEN** the recorded `C` reflects newly compromised nodes and remaining attack traffic

### Requirement: Disruption measurement
For each candidate, the system SHALL measure disruption `D` as the affected legitimate services or dependent hosts and the legitimate traffic loss, normalised to [0, 1].

#### Scenario: Legitimate impact measured
- **WHEN** a candidate is applied and the evaluation window elapses
- **THEN** the recorded `D` reflects affected legitimate services or hosts and lost legitimate traffic

### Requirement: Deterministic scoring formula
The system SHALL compute `S = -(w_c * C + w_d * D)` with configurable default weights `w_c = 10` and `w_d = 3`, and SHALL select the highest score using no learned policy or hidden heuristic.

#### Scenario: Ranking candidates
- **WHEN** all candidates have been measured
- **THEN** each has a reproducible score from the linear formula and the highest-scoring candidate wins

### Requirement: Tie-breaking
When scores are equal, the system SHALL prefer the more reversible and cheaper action, and SHALL record the tie-break reason.

#### Scenario: Equal scores
- **WHEN** two candidates produce the same score
- **THEN** the more reversible, lower-cost action is selected and the tie-break is logged

### Requirement: Evaluation latency bound
The system SHALL complete twin testing of all candidates within 5 seconds in total and SHALL drop any candidate that has not finished in that time.

#### Scenario: Slow candidate
- **WHEN** a candidate test exceeds the total 5-second evaluation budget
- **THEN** that candidate is discarded and the remaining ranked candidates are scored

### Requirement: Weight calibration support
The system SHALL allow scoring weights to be configured externally and SHALL support a weight sweep that produces a containment versus disruption trade-off curve.

#### Scenario: Weight sweep
- **WHEN** an evaluation sweeps `w_c` and `w_d` over configured values
- **THEN** the resulting trade-off curve is exported for the report
