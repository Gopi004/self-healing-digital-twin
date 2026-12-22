# dashboard-api Specification

## Purpose

Presents live production and twin state, detection alerts, candidate scores and applied fixes through a Flask web dashboard and REST API refreshed by polling at least every 2 seconds.

## Requirements

### Requirement: Live refresh via polling
The system SHALL serve an HTML/CSS/JS frontend backed by Flask and SHALL poll for state updates at an interval of at most 2 seconds without freezing the UI.

#### Scenario: Live update
- **WHEN** the dashboard is open during an incident
- **THEN** displayed state refreshes within 2 seconds of each update

### Requirement: REST endpoints
The system SHALL expose `/detect` returning detection results and `/twin_state` returning the twin network state.

#### Scenario: API query
- **WHEN** a client requests `/detect` and `/twin_state`
- **THEN** both return current detection results and twin state respectively in structured form

### Requirement: Side-by-side topology view
The dashboard SHALL render production and twin topologies side by side, showing node status and active links.

#### Scenario: Topology inspection
- **WHEN** an operator opens the dashboard
- **THEN** both topologies are visible simultaneously with their current node states

### Requirement: Detection alerts and feature importance
The dashboard SHALL display each detection alert with attack type, confidence, source, target and feature importance, and SHALL flag low-confidence alerts for human review.

#### Scenario: Alert inspection
- **WHEN** a detection event is published
- **THEN** the alert view shows attack type, confidence, source, target, feature importances and review flag where applicable

### Requirement: Response comparison and applied fix
The dashboard SHALL display a comparison table of every tested candidate with `C`, `D` and score, together with the applied fix and the audit history.

#### Scenario: Score review
- **WHEN** twin evaluation completes
- **THEN** the comparison table lists each candidate's `C`, `D` and score and identifies the applied action

### Requirement: Live metrics and controls
The dashboard SHALL display latency, containment rate, disruption and per-class detection statistics, and SHALL provide controls to edit scoring weights, thresholds and candidate sets plus override and rollback actions.

#### Scenario: Operator configuration
- **WHEN** an analyst updates scoring weights or triggers override/rollback
- **THEN** the new configuration takes effect for subsequent evaluations and the action is logged

### Requirement: Resilient update handling
A dashboard update failure SHALL be retried without halting the detection and response pipeline.

#### Scenario: Browser disconnect
- **WHEN** a dashboard poll fails
- **THEN** polling retries and the detection-response pipeline continues operating
