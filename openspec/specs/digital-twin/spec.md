# digital-twin Specification

## Purpose

Maintains an isolated Mininet replica of the production network, synchronised at flow level, in which candidate defensive actions can be tested safely without touching live traffic.

## Requirements

### Requirement: Shared topology definition
The system SHALL build both production and twin from a single configuration file defining 8–15 nodes across a user zone, a server zone with web and SSH targets, an attacker host and an Open vSwitch.

#### Scenario: Topology load
- **WHEN** production and twin are started from the shared configuration
- **THEN** both instantiate the same node count, roles and links

### Requirement: Isolated twin instance
The system SHALL run the twin as a second Mininet instance in its own isolated network namespace and OVS bridge, separate from production.

#### Scenario: Isolation verification
- **WHEN** the isolation test applies a blocking rule inside the twin
- **THEN** production flow reachability and traffic are unchanged

### Requirement: Python state model and flow-level sync
The system SHALL maintain a Python state model of production node status, active connections and traffic volume, and SHALL synchronise that state at flow level when a detection event triggers evaluation.

#### Scenario: Detection-triggered sync
- **WHEN** a high-confidence detection event occurs
- **THEN** flow-level state is mirrored into the twin before any candidate action is tested

### Requirement: Fidelity gate
Before testing candidates, the system SHALL compare twin flow statistics against production using RMSE and SHALL require RMSE < 2% to proceed.

#### Scenario: Twin out of fidelity
- **WHEN** the computed flow-statistics RMSE is 2% or greater
- **THEN** candidate testing is not started and the fallback path defined in `decision-application` is taken

### Requirement: Snapshot and reset
The system SHALL snapshot the twin state before each candidate test and reset to that snapshot between candidates so every candidate starts from the same state.

#### Scenario: Sequential candidate tests
- **WHEN** candidate A finishes and candidate B begins
- **THEN** the twin state for candidate B equals the pre-test snapshot used for candidate A

### Requirement: Benign traffic generators
The system SHALL provide realistic benign traffic generators (HTTP, SSH sessions, iperf, ping) on user-zone hosts so disruption can be measured.

#### Scenario: Baseline traffic
- **WHEN** the benign traffic generators are started
- **THEN** user-zone hosts generate measurable HTTP, SSH, iperf and ping traffic toward the server zone
