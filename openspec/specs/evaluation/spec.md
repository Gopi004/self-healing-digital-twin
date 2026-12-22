# evaluation Specification

## Purpose

Measures detection and response performance against SRS targets and compares the twin-evaluated strategy with baselines using reproducible experimental protocols.

## Requirements

### Requirement: Detection evaluation
The system SHALL measure accuracy, per-class precision, recall, F1 and a confusion matrix on the held-out CICIDS2017 test set and on live twin traffic, with the accuracy target above 90%.

#### Scenario: Detection report
- **WHEN** the evaluation script is run
- **THEN** it produces held-out and live-traffic accuracy plus per-class precision, recall, F1 and confusion matrices

### Requirement: Response effectiveness targets
The system SHALL measure attack traffic volume before and after a response, containment rate above 85% and legitimate traffic loss below 10%.

#### Scenario: Containment and disruption report
- **WHEN** scripted attacks are run through the full pipeline
- **THEN** the measured containment rate exceeds 85% and legitimate traffic loss stays below 10%

### Requirement: Latency targets
The system SHALL measure and report detection latency, twin testing latency below 5 seconds and end-to-end latency of 8 seconds or less.

#### Scenario: Latency report
- **WHEN** a timed incident run completes
- **THEN** recorded twin testing is under 5 seconds and end-to-end latency is at most 8 seconds

### Requirement: Baseline comparisons
The system SHALL implement five comparison strategies: no response, block-everything, fixed default action, threshold-gated static response and twin-evaluated response.

#### Scenario: Baseline run
- **WHEN** the benchmark harness runs all five strategies on the same attack scenarios
- **THEN** each strategy produces comparable containment, disruption and latency measurements

### Requirement: Statistical comparison and ablations
The system SHALL support repeated runs with paired statistical tests and ablations without the provisional tier, without the twin and with different weights.

#### Scenario: Paired comparison
- **WHEN** repeated paired runs are analysed
- **THEN** a paired statistical test reports the difference between twin-evaluated and baseline strategies

### Requirement: Failure injection
The system SHALL support failure-injection checks for twin out of sync, model unavailable and dashboard down, verifying that no injected failure halts the safety path.

#### Scenario: Twin out of sync
- **WHEN** a test injects a twin synchronisation failure
- **THEN** the provisional response remains active and the incident is flagged for manual review
