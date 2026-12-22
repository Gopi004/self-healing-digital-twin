# attack-generation Specification

## Purpose

Generates reproducible synthetic attacks inside the Mininet production emulation with logged ground truth, so detection and response can be demonstrated and measured safely.

## Requirements

### Requirement: Minimum demo attack set
The system SHALL implement hping3 SYN flood (DoS), Hydra brute force (SSH) and Nmap port scan as the minimum attack set for evaluation and demonstration.

#### Scenario: Demo attack catalogue
- **WHEN** the attack generator is invoked with any of the three minimum attack types
- **THEN** the corresponding attack is launched from the attacker host against a target inside the topology

### Requirement: Emulation-only target enforcement
The scenario runner SHALL refuse any target address outside the topology's subnet and SHALL launch attack tools only from the attacker host inside Mininet.

#### Scenario: Target outside topology
- **WHEN** a scenario requests an attack against an address outside the topology subnet
- **THEN** the runner rejects the request before executing any tool

### Requirement: Reproducible scenario runner
The system SHALL provide a scenario runner with fixed seeds and timings that reproduces the same attack sequence across repeated runs.

#### Scenario: Repeated run
- **WHEN** the same scenario is executed twice
- **THEN** attack start times, tools, source and target hosts and logged ground truth match

### Requirement: Intensity calibration
The scenario runner SHALL calibrate attack intensity so that attacks are visible in flow features without saturating host CPU.

#### Scenario: Rate-limited flood
- **WHEN** the SYN flood scenario runs at its configured intensity
- **THEN** the generated flow features are classified as malicious while host CPU remains below the calibrated ceiling

### Requirement: Ground-truth logging
The system SHALL log attack start and stop timestamps, attack type, source host and target host for later scoring.

#### Scenario: Ground-truth record
- **WHEN** a scenario finishes
- **THEN** a ground-truth record exists with start/stop timestamps, attack type, source and target
