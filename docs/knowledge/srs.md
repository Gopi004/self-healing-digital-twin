# SRS — condensed

Source: `C:\Users\aksha\Downloads\SRS.pdf` (7 Sep 2026, 9 pages). An earlier draft `SRS_Digital_Twin_Project.pdf` (26 Jul 2026, 11 pages) also exists; the September version is treated as authoritative.

## Purpose and scope

Formal blueprint for an integrated system combining ML-based detection with a digital twin sandbox for safe, autonomous response testing and deployment. Scope: Random Forest on CICIDS2017 (>90% accuracy, literature benchmark 95.6%), Mininet digital twin (8–15 nodes), containment-vs-disruption scoring engine, two-tier response (provisional + optimal), live dashboard, full integration, performance evaluation, live demo with triggered attacks. Proof of concept, no production deployment.

## Five integrated layers

1. **Detection:** ML classifier trained on CICIDS2017 identifies attack type and confidence from live traffic.
2. **Digital twin:** Mininet replica synchronised with production state for safe hypothesis testing.
3. **Response testing engine:** evaluates candidate responses using multi-objective scoring (containment vs disruption).
4. **Two-tier response:** instant lightweight provisional action, then optimal response after twin evaluation.
5. **Output & visualisation:** live dashboard with production and twin side by side, detections, response comparisons, applied fix, metrics.

## Functional requirements / product functions

- Real-time attack detection: output attack type, confidence score, source/target nodes.
- Network state synchronisation: mirror node status, traffic levels, active connections.
- Response candidate testing: simulate each candidate on the twin, measure infection spread and service disruption, return scored results.
- Provisional response: immediate lightweight, low-risk action (e.g. rate-limit) to contain spread.
- Optimal response deployment: highest-scoring response applied to production after twin evaluation.
- Dashboard visualisation and metrics: topology, detections, response decisions, accuracy/latency/containment logs.
- User interaction: live web dashboard, optional CLI to trigger synthetic attacks and query logs, REST endpoints `/detect` and `/twin_state`.

## User classes

SOC analysts / security teams (monitor alerts, validate responses, override/tune logic), network operators (stability, minimal legitimate impact), evaluators / researchers (detailed metrics, reproducibility). Expertise: expert, intermediate, system developers (configure candidates, weights, topology).

## Performance targets

| Metric | Target |
|---|---|
| Detection accuracy on CICIDS2017 test set | > 90% (benchmark 95.6%) |
| Response testing latency | < 5 s |
| Attack containment rate | > 85% (confined to initially compromised nodes) |
| Service disruption | < 10% legitimate traffic loss (measured during twin testing) |
| End-to-end pipeline (detect → sync → test → apply) | <= 8 s |
| Dashboard live updates | at least every 2 s |

## Operating environment

Ubuntu 20.04 LTS+ recommended, WSL2 with Ubuntu, or VirtualBox/VMware Linux images. Minimum 4 CPU cores, 8 GB RAM, 50 GB disk; recommended 8 cores, 16 GB RAM, 100 GB SSD. Python 3.9+, Mininet, Open vSwitch, scikit-learn, pandas, numpy, Flask, tcpdump/tshark, modern browser, CICIDS2017 downloaded separately. Standalone application on a single machine or small server; no cloud/SaaS dependency.

## Design and implementation constraints

Real-time 8 s limit; twin fidelity to production topology and traffic; lightweight in-process ML model (no external inference server); isolated twin network namespace; deterministic and explainable scoring (no complex RL); dashboard updates >= every 2 s; team of 3 with parallelisable stages; no production deployment.

## Assumptions and dependencies

CICIDS2017 representative and downloadable without authentication; Mininet installs without kernel modifications; evaluators know basic network concepts; attack propagation in the twin is deterministic and reproducible; Random Forest reaches >90% without hyperparameter optimisation; provisional rate-limit is always safe with no cascading failures. Dependencies: Python stack, dataset availability, Mininet/OVS stability, Flask, browser supporting real-time updates.

## Notes on conflicts with the Project Reference

- SRS section 2 says "targeting 95%+ accuracy (from literature)" while section 4.3 and the Project Reference set the requirement at >90%.
- SRS section 4.1 and SDD say the twin "continuously" mirrors production; the Project Reference specifies flow-level sync triggered at detection. Specs should follow the Project Reference and reconcile explicitly.
