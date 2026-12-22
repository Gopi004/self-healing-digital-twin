# Feature catalogue

Source: `Project Reference Features and Workplan (Self-Healing Digital Twin NIDS).pdf`, section 5. Priority tags: MUST (in SRS scope, needed for final demo), SHOULD (high value, do if time allows), COULD (stretch goal / future work).

Status as of December 2026 (from the reference doc): documentation and design DONE; environment setup and CICIDS2017 preparation IN PROGRESS (assumed); all implementation items TODO.

## 5.1 Data and dataset preparation

- MUST: Download CICIDS2017 (MachineLearningCSV, 8 CSV files, ~78 features, ~2.8M flows) from UNB/CIC; cite original source.
- MUST: Merge files, strip whitespace from column names, remove duplicates, handle NaN and infinite values.
- MUST: Keep multi-class labels (DoS, DDoS, brute force FTP/SSH, port scan, web attacks, botnet, infiltration, heartbleed), not only benign vs attack.
- MUST: Stratified train/test split and a held-out set never touched during tuning.
- SHOULD: Feature selection and scaling; check log-transform for skewed features.
- SHOULD: Class imbalance handling — class weights first, SMOTE or undersampling as comparison.
- SHOULD: Document dataset limits (2017 traffic, lab-generated, known label issues).
- COULD: Second dataset for generalisation checks (CIC-IDS2018 or UNSW-NB15).

## 5.2 Detection layer

- MUST: Random Forest trained on CICIDS2017, target >90% accuracy (literature 95.6%).
- MUST: Output attack type, confidence score and source/target nodes for every detection event.
- MUST: Report per-class precision, recall, F1 and confusion matrix, not just accuracy.
- MUST: Lightweight in-process inference, no external inference server; serialise model (joblib).
- SHOULD: Confidence threshold theta — low-confidence detections trigger only cautious provisional action; high-confidence go to full twin evaluation.
- MUST (DECISION): Live flow-feature extraction from mirrored traffic (scapy/dpkt with tcpdump, or CICFlowMeter for feature parity).
- MUST: Fixed time-window flow windowing and handling of incomplete flows.
- SHOULD: Benign baseline so false positives are measured on normal traffic.
- SHOULD (DECISION): Compare XGBoost against Random Forest and hyperparameter tuning (SRS assumes none).
- SHOULD: Feature importance shown with every alert (optionally SHAP).
- SHOULD: Handle distribution shift between CICIDS2017 and Mininet-generated traffic; measure it, fine-tune on twin-generated flows if gap is large.
- COULD: Concept-drift monitoring and scheduled retraining; adversarial evasion testing.

## 5.3 Digital twin

- MUST: Mininet topology with 8–15 nodes: user zone (benign hosts), server zone (web and SSH targets), attacker host, Open vSwitch.
- MUST: Topology defined in a config file (YAML or Python) so production and twin are built from the same definition.
- MUST: Twin isolated in its own network namespace so test responses can never touch production.
- MUST: Python state model of production network: node status, active connections, traffic volume.
- MUST: Flow-level (not packet-level) sync, triggered at detection.
- SHOULD: Fidelity check comparing twin flow statistics against production (e.g. RMSE) before testing a candidate.
- MUST: Twin snapshot and reset between candidate tests so each test starts from the same state.
- MUST: Realistic benign traffic generators (HTTP, SSH sessions, iperf, ping) on user-zone hosts.
- SHOULD (DECISION): Optional SDN controller (Ryu) for pushing flow rules programmatically instead of per-host commands.
- COULD: Larger/multi-switch topologies for scaling; automatic twin sync from real captured traffic or topology discovery.

## 5.4 Attack generation

- MUST: SYN flood / DoS with hping3.
- SHOULD: Slowloris-style slow DoS.
- MUST: Brute force with Hydra (SSH and FTP).
- MUST: Port scan with Nmap.
- COULD: Web attacks (SQL injection, XSS) against web server.
- SHOULD: Botnet or lateral-movement simulation so containment (spread to other nodes) is measurable.
- MUST: Scenario runner script with fixed seeds and timings for reproducibility.
- MUST: Intensity calibration so attacks are clearly malicious in flow features but do not saturate host CPU (watch htop).
- MUST: Ground-truth logging of attack start/stop and source/target for later scoring.
- COULD: Concurrent multi-attacker scenarios.

## 5.5 Response testing and scoring engine

- MUST: Candidate actions: isolate node, block source IP, rate-limit traffic.
- COULD: Extra candidates: session reset, redirect to honeypot, subnet quarantine, throttle bandwidth.
- MUST: Apply each candidate on the twin and observe over a short evaluation window while the attack is allowed to propagate.
- MUST: Measure containment C (additional nodes compromised) and disruption D (legitimate services or dependent hosts affected, or legitimate traffic loss).
- MUST: Scoring `S = -(w_c*C + w_d*D)`, highest score wins; deterministic and human-readable.
- SHOULD: Configurable weights; weight sweep and containment/disruption trade-off curve for the report.
- SHOULD: Tie-breaking rule and action-cost term (prefer reversible, cheaper actions).
- SHOULD: Candidate set depends on attack type and confidence (e.g. no node isolation for low-confidence port-scan alert).
- MUST: Twin testing latency under 5 s.
- COULD: Parallel testing of candidates on multiple twin instances.

## 5.5a Decision and application layer

- MUST: Provisional response (rate-limit) applied immediately at detection.
- MUST: Optimal response applied to production after twin evaluation, superseding the provisional one.
- MUST: Application mechanism: iptables, tc, OVS flow rules or Ryu REST calls.
- MUST: End-to-end detection → twin sync → testing → application within 8 s.
- MUST: Fallback to provisional response only if twin synchronisation fails, flagged for manual review.
- SHOULD: Auto-expiry or de-escalation of rules after attack ends; rollback of an applied action.
- SHOULD: Operator override of an applied response.
- MUST: Full audit trail: detection event, candidates, scores, chosen action, timestamps.

## 5.6 Dashboard and API

- MUST: Flask backend, HTML/CSS/JS frontend, updates at least every 2 s (polling or WebSockets).
- MUST: Production and twin topology side by side (vis-network.js or cytoscape.js).
- MUST: Detection alerts with attack type, confidence, source, target.
- MUST: Response comparison table (each candidate with C, D and score) and the applied fix.
- MUST: Live metrics: latency, containment rate, disruption, per-class detection stats.
- MUST: REST endpoints `/detect` and `/twin_state`.
- SHOULD: CLI to trigger synthetic attacks, observe response selection and query logs.
- SHOULD: Controls to edit scoring weights, candidate set and thresholds.
- SHOULD: Override and rollback buttons.
- SHOULD: Feature-importance view per alert.
- COULD: Attack timeline replay and report/CSV export; authentication on dashboard and API.

## 5.7 Evaluation and benchmarking

- MUST: Detection accuracy, per-class precision/recall/F1, confusion matrix on held-out CICIDS2017, plus the same on live twin traffic.
- MUST: Response: attack traffic volume before vs after response; containment rate above 85%.
- MUST: Disruption: legitimate traffic loss under 10% when a response is applied.
- MUST: Latency: detection, twin testing (<5 s), end-to-end (<=8 s).
- MUST: Baselines: no response, block-everything, fixed default action, threshold-gated static response, twin-evaluated response (supports novelty claim).
- SHOULD: Repeated runs with paired statistical tests; ablations (without provisional tier, without twin, different weights); failure injection (twin out of sync, model unavailable, dashboard down).
- COULD: Scalability test over node count; Jepsen-style or adversarial reliability checks.

## 5.8 Reliability, safety and security

- MUST: Twin namespace isolation verified (a test proving a twin action cannot affect production).
- MUST: Error handling: malformed flow data skipped and logged; twin sync failure falls back to provisional; no candidate meets threshold keeps provisional and alerts; dashboard update failure retries without halting pipeline.
- MUST: Provisional response must be safe (reversible, no cascading failures).
- MUST: Structured logging with timestamps across all components.
- SHOULD: Document limits: dual-use concerns, evasion risk, simulation-to-real gap.

## 5.9 Engineering and operations

- MUST: Repository layout with one module per layer, shared config, README.
- MUST: Unit tests per module and integration tests for full pipeline.
- MUST: Requirements file, setup script, notes for Ubuntu 20.04+, WSL2 and VM images.
- MUST: Inline code comments and API reference.
- SHOULD: Pre-built VM or demo machine so demo does not depend on fresh install.
- COULD: Docker or Kubernetes packaging.

## 5.10 Documentation and academic deliverables

- DONE: SRS, SDD, IEEE survey paper draft, work plan.
- TODO: Phase I and Phase II reports; final presentation slides and demo script (scripted attack sequence with expected dashboard states); installation, operations and evaluation guides; research paper with experimental results.
- IN PROGRESS: Weekly project diary entries.

## 5.11 Future and stretch ideas (not committed)

RL or learned scoring compared against fixed formula; multi-agent/multi-shard twins on Kubernetes; SIEM integration and automatic incident reports; honeypot redirection and moving-target defence; online learning; IPv6 and encrypted traffic; explainability of why a response won.
