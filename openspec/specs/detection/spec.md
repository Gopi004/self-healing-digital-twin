# detection Specification

## Purpose

Classifies live network flows into attack types with a confidence score so that the response pipeline can react to detected intrusions without relying on an external inference service.

## Requirements

### Requirement: Random Forest classifier
The system SHALL use a Random Forest classifier trained on the prepared CICIDS2017 training split with class weights, targeting greater than 90% accuracy without heavy hyperparameter tuning.

#### Scenario: Baseline training
- **WHEN** the training pipeline is run on the cleaned dataset
- **THEN** a Random Forest model is produced and its held-out accuracy exceeds 90%

### Requirement: Detection event output
For every analysed flow classified as an attack, the system SHALL emit a detection event containing the attack type, confidence score, source node and target node.

#### Scenario: Attack classified
- **WHEN** a malicious flow is classified
- **THEN** a detection event includes attack type, confidence in [0, 1], source node and target node

### Requirement: Per-class evaluation reporting
The system SHALL report per-class precision, recall, F1 and a confusion matrix on the held-out test set and on live twin traffic, rather than aggregate accuracy alone.

#### Scenario: Weak class audit
- **WHEN** evaluation is run on the held-out split
- **THEN** the report contains per-class precision, recall, F1 and a confusion matrix showing weak classes such as SQL injection and XSS

### Requirement: In-process model inference
The system SHALL load a serialised joblib model and perform inference in process, with no external inference server.

#### Scenario: Runtime classification
- **WHEN** the detection layer starts
- **THEN** it loads the serialised model locally and classifies incoming flow feature vectors without a network call to an inference service

### Requirement: Live flow-feature extraction
The system SHALL extract CICIDS2017-compatible flow features from mirrored production traffic using `scapy`/`dpkt` with `tcpdump`, using a fixed time window and a defined policy for incomplete flows.

#### Scenario: Mirrored traffic capture
- **WHEN** mirrored production traffic is captured over one fixed window
- **THEN** flow feature vectors compatible with the trained model are produced and incomplete flows are handled deterministically

### Requirement: Confidence threshold gating
The system SHALL apply a configurable confidence threshold theta such that detections below theta receive only the cautious provisional action and are flagged for human review, without starting twin evaluation.

#### Scenario: Low-confidence alert
- **WHEN** a detection event has confidence below theta
- **THEN** no twin evaluation is started and the event is marked for human review

### Requirement: Feature importance on alerts
The system SHALL attach feature-importance values to each detection alert to support operator interpretation.

#### Scenario: Alert inspection
- **WHEN** an operator inspects a detection alert
- **THEN** the contributing features and their importances are available
