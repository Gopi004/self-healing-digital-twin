# Project overview

Source: `Project Reference Features and Workplan (Self-Healing Digital Twin NIDS).pdf` (sections 2, 4, 7–10, 13) and `workplan.pdf`.

## Identity

AI-Driven Self-Healing Digital Twin for Autonomous Network Intrusion Response.
B.Tech CSE capstone (CSD 416, Phase II), team of three: Akshay Anil (23CSA07), Amithesh K (23CSA09), Gopikrishna P (23CSA25), Government Model Engineering College, Thrikkakara.

## Problem and idea

Intrusion detection is well studied, but response is still decided by humans (slow, so attacks spread) or applied untested to the live network (risky, so legitimate services can be disrupted).

Detect attacks with an ML classifier, test candidate defensive responses on a synchronised digital twin (a Mininet replica), score each on containment versus disruption, then apply the best one to the production network.

Two-tier response: a lightweight provisional action (rate-limit) is applied the instant an attack is detected; the twin-validated optimal action replaces it a few seconds later.

## Novelty claim

Existing work either detects without responding, learns response policies that act directly on live traffic, or uses twins for detection support or threat modelling. A twin used as a runtime decision sandbox that scores candidate actions is the gap we fill.

## Scope boundaries (non-goals)

- Proof of concept only; no production deployment; no real enterprise network.
- Attack volumes scaled to the emulated network and our machine.
- No cloud dependency.
- No complex RL for scoring; scoring must stay deterministic and explainable.

## Architecture in brief

1. **Production network (Mininet):** carries live traffic; the attacker host targets it.
2. **Detection layer:** extracts flow features from live traffic, classifies attack type with a confidence score.
3. **Digital twin sandbox:** isolated Mininet replica kept in sync with production state (node status, active connections, traffic volume at flow level).
4. **Response testing and scoring engine:** applies each candidate action on the twin for a short window, measures containment `C` and disruption `D`, scores `S = -(w_c*C + w_d*D)` with initial weights `w_c = 10`, `w_d = 3`.
5. **Decision and application layer:** provisional action instantly, then the highest-scoring action replaces it on production.
6. **Dashboard and API:** live view of production and twin side by side, detections, response comparison, applied fix and metrics.

## Targets (SRS)

| Metric | Target |
|---|---|
| Detection accuracy on CICIDS2017 | > 90% (literature benchmark 95.6%) |
| Twin testing latency | < 5 s |
| End-to-end detection → application | <= 8 s |
| Attack containment rate | > 85% |
| Legitimate traffic loss | < 10% |
| Dashboard refresh | at least every 2 s |
| Host requirements | 4 cores / 8 GB RAM min; 8 cores / 16 GB recommended |

Also required: per-class precision, recall, F1 and confusion matrix (not accuracy alone), baselines comparison (no response, block-everything, fixed default, threshold-gated static, twin-evaluated), and twin namespace isolation verified by test.

## Technology stack

- Detection: Python 3.9+, scikit-learn (Random Forest), pandas, numpy; optional XGBoost and imbalanced-learn.
- Twin and network: Mininet, Open vSwitch; optional Ryu controller.
- Traffic capture: tcpdump or tshark, scapy or dpkt; optional CICFlowMeter.
- Attack tools: hping3, Slowloris, Hydra, Nmap.
- Response actions: iptables, tc, OVS flow rules.
- Backend and frontend: Flask, threading/subprocess, HTML/CSS/JS, vis-network.js or cytoscape.js.
- Platform: Ubuntu 20.04+, WSL2 or VM image; Chrome, Firefox or Safari.

## Assumptions and constraints

CICIDS2017 is representative and downloadable without authentication; Mininet installs without kernel changes; attack propagation in the twin is deterministic and reproducible; Random Forest reaches >90% without heavy tuning; the provisional rate-limit never causes cascading failures; team of 3 with parallel stages.

## Key risks

Distribution shift (CICIDS2017 vs Mininet traffic) — measure early, fine-tune if large. Twin fidelity/sync latency — small topology, flow-level sync, fidelity check, fall back to provisional. Machine saturation by attacks — throttle rates, watch CPU, consider separate machines/VMs. Weak classes (SQL injection, XSS recall) — report per-class metrics, route low-confidence alerts to cautious actions. Subjective scoring — present weight sweep and trade-off curve. Integration slipping — thin vertical slice first. Demo risk — pre-built VM and scripted scenario with expected outputs.

## References

I. Sharafaldin et al., CICIDS2017, ICISSP 2018; Z. K. Maseer et al., IEEE Access 2021; Y. Yigit et al., IEEE WCNC 2025; Dalgıç et al., arXiv 2509.20068, IEEE GLOBECOM Workshops 2025; Homaei et al., arXiv 2603.18613, 2026; G. Erceylan et al., Int. J. Information Security 2025; S. Finistrella et al., MininetGym 2025; B. Tiwari, N. Kaur, ICAFT 2025. Full list of twelve surveyed works is in the IEEE paper draft.
