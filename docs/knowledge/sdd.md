# SDD — condensed

Source: `C:\Users\aksha\Downloads\SDD new.pdf` (October 2026, 15 pages). `SDD.pdf` in the same folder is a 0-byte file; ignore it.

## Five-layer closed-loop architecture

1. Production network layer: Mininet/OVS-emulated topology carrying live traffic.
2. Detection layer: lightweight Random Forest classifier on incoming flows, outputs attack class and confidence.
3. Digital twin sandbox layer: isolated mirror in a dedicated Linux network namespace, continuously synchronised at flow level.
4. Response testing & scoring engine: executes candidate mitigations (isolate node, block source IP, rate-limit) on the twin, measuring attack containment vs service disruption.
5. Visualisation & control dashboard: Flask web interface with side-by-side topology views, alerts, candidate scores, applied actions, historical logs.

## Functional description

Role-based access (SOC Analyst, Network Operator, Researcher/Evaluator); real-time traffic monitoring and classification (DoS, PortScan, Brute Force); flow-level sync of active connections, link bandwidths and node statuses; provisional containment via rate-limiting; candidate response simulation in the twin; multi-objective scoring; autonomous deployment of the optimal fix; live dashboard rendering and historical action logs.

## Detailed design — detection and sync

1. Collect live connection data from production traffic.
2. Clean and scale raw numerical values so extremes do not distort the model.
3. Classify as benign or specific attack type with a certainty score.
4. Trigger the two-tier defence workflow on high-confidence detection.
5. Mirror active connection, device and traffic-flow status into the twin.

## Detailed design — response testing and scoring

1. Apply immediate lightweight safety rule (rate-limit) on the targeted live device.
2. For each candidate: create a temporary copy of the twin network, apply the candidate action, simulate attack propagation over a short test period, measure newly infected devices (containment loss) and normal traffic slowed/blocked (disruption).
3. Compute a weighted balance score prioritising containment while penalising unnecessary blocking.
4. Select the highest-scoring action.
5. Deploy the winning fix to production, replacing the provisional rule.
6. Log all evaluation scores, chosen actions and timestamps to the event store for analysts.

## Data structures

- **Flow Record:** source, destination, ports, packet counts, total bytes, exact timing.
- **Network Map:** devices and links, health/infection status, link bandwidth and speed.
- **Alert Record:** unique ID, timestamp, attack type, certainty level, affected devices.
- **Action Evaluation Table:** tested option, containment success, user impact, total score, evaluation timestamp.

## Error handling

- **Sync delays:** if the mirror falls out of sync with production by more than 1 s, reset the twin and re-fetch latest state before testing.
- **Uncertain detection:** low certainty → apply low-risk temporary restriction and notify a human analyst.
- **Simulation delays:** if a candidate takes longer than 5 s in the twin, drop it and rely on the safest standard fix.
- **Rule application errors:** log failure, safely undo the change, attempt an alternative rule update path.

## Performance metrics and validation

Detection accuracy and per-class recall; end-to-end pipeline latency; Attack Containment Rate (ACR, proportion of intrusions confined to initially targeted node); Service Disruption Penalty (SDP, legitimate throughput loss / QoS degradation).

Validation protocols: offline classifier evaluation (confusion matrix, precision, recall, ROC-AUC on held-out CICIDS2017); twin fidelity verification via flow-statistics RMSE < 2%; synthetic intrusion injection (DoS, PortScan, brute force); comparative baseline with paired t-test against fixed rule-based defences and unvalidated direct deployment.

## UML diagrams (figures in the PDF)

Architecture, use case (roles: SOC Analyst, Network Operator, System Evaluator; view topologies, receive alerts, inspect scores, override actions, configure weights), DFD levels 0/1/2 (feature extraction, ML detection, state mirroring, candidate testing, response enforcement, packet scaling, Random Forest scoring, isolated namespace mirroring, multi-objective score calculation, OpenFlow rule enforcement), activity diagram (ingestion → extraction → classification → provisional response → twin cloning → candidate simulation → score computation → optimal fix), state diagram (Monitoring, Attack Detected, Provisional Isolation, Twin Simulation, Response Deployment, System Restored).

## Notes on conflicts with the Project Reference

- SDD functional description includes role-based authentication; the Project Reference lists dashboard/API authentication as COULD.
- SDD says sync is continuous and resets on >1 s lag; the Project Reference says flow-level sync triggered at detection. Reconcile in specs.
- SDD describes "OpenFlow rule enforcement" (DFD level 2); the open decision on Ryu vs OVS commands remains open.
