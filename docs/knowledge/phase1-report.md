# Phase I report — condensed

Source: `C:\Users\aksha\Downloads\Network_Intrusion_Report_Intro_Updated.pdf` (47 pages, downloaded 22 Dec 2026). Earlier version `Network_Intrusion_Report_Final.pdf` (48 pages) also exists. The report explicitly states it covers the requirements and design phase; **no experimental results have been produced yet**.

## Structure

1 Introduction; 2 Literature Review (12 works); 3 Problem Statement and Proposed System; 4 SRS (with numbered FR/NFR); 5 System Design; 6 Data Flow and Behavioural Diagrams; 7 Performance Metrics and Validation Plan; 8 Conclusion and Future Scope; References.

## Functional requirements (numbered, authoritative)

- **FR-1.1 Traffic Monitoring:** process live traffic and extract flow features continuously.
- **FR-1.2 Attack Classification:** classify flows into standard attack types (DoS, PortScan, brute force, etc.) in real time; output attack type, confidence score, source and target nodes.
- **FR-2.1 State Mirroring:** mirror active connections, node status and traffic load to a Mininet-based twin in an isolated namespace.
- **FR-2.2 Consistency Check:** verify twin state consistency before candidate responses are tested.
- **FR-3.1 Candidate Simulation:** apply at least three candidates (Isolate Node, Block IP, Rate-Limit) against an active simulated threat on the twin.
- **FR-3.2 Measurement:** per candidate measure newly infected devices (containment loss) and legitimate traffic slowed/blocked (user disruption).
- **FR-3.3 Scoring:** deterministic score weighing containment more heavily than disruption; select highest-scoring action.
- **FR-4.1 Provisional Response:** enforce lightweight temporary rule (e.g. rate-limiting) on targeted live device immediately upon detection.
- **FR-4.2 Optimal Response:** deploy optimal computed rule to production, replacing the provisional rule.
- **FR-5.1 Visualisation:** display production and twin topologies, alerts, candidate scores, applied actions on a live dashboard.
- **FR-5.2 Logging:** store all evaluation scores, selected actions and timestamps.
- **FR-5.3 Access Management:** role-based access for SOC Analysts, Network Operators, Researchers.
- **FR-5.4 Manual Override and Configuration:** analyst can override an autonomous action and configure scoring weights.

## Non-functional requirements and quantitative targets

| Metric | Target | Basis |
|---|---|---|
| Detection accuracy | > 90% | CICIDS2017 held-out test split (literature 95.6%) |
| Provisional response latency | < 1 s | Detection to provisional rule |
| Response testing latency | < 5 s | Twin evaluation of candidates |
| End-to-end pipeline | <= 8 s | Detection to optimal response on production |
| Attack containment rate | > 85% | Simulated intrusion events |
| Service disruption | < 10% | Legitimate traffic loss during twin testing |
| Dashboard refresh interval | <= 2 s | Live dashboard updates |

Safety and isolation: twin namespace isolated from production so test responses cannot affect real traffic; provisional response low-risk and reversible. Quality attributes: deterministic/human-readable scoring, in-process classifier, modular components, reproducible metrics and deterministic twin propagation.

## Response scoring formulation (section 5.3)

Candidates are applied inside the twin and observed over a short evaluation window while the attack propagates. `C` = containment loss, the number of additional nodes compromised under that response; `D` = disruption, the number of legitimate services or dependent hosts affected by the response itself. `S = -(w_c*C + w_d*D)` with initial `w_c = 10`, `w_d = 3`, calibrated during evaluation. Highest score wins. Because it is a fixed linear function of two measured counts, it is deterministic and explainable.

## REST API and data structures

`/detect` returns detection results; `/twin_state` returns twin network state. Core structures: Flow Record, Network Map, Alert Record, Action Evaluation Table (same as SDD section 4.3).

## Error handling (section 5.7)

Sync delay > 1 s → twin resets and re-fetches latest state. Low certainty → low-risk temporary restriction and notify human analyst. Candidate simulation > 5 s → drop option and rely on the safest standard fix. Rule application error → log failure, safely undo, attempt alternative rule update path.

## Metrics and validation (chapter 7)

Detection accuracy and per-class recall; end-to-end pipeline latency; Attack Containment Rate (ACR); Service Disruption Penalty (SDP). Validation protocols: offline classifier evaluation (confusion matrix, precision, recall, ROC-AUC on held-out CICIDS2017); twin fidelity verification (flow-statistics RMSE < 2%); synthetic intrusion injection (DoS, PortScan, brute force); comparative baseline via paired t-test against fixed rule-based and unvalidated direct-deployment policies.
