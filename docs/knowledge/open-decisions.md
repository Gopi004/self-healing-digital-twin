# Resolved decisions

Source: `Project Reference Features and Workplan (Self-Healing Digital Twin NIDS).pdf`, section 11, and `AGENTS.md` (Open decisions protocol). Settled by the OpenSpec change `openspec/changes/resolve-open-decisions/` (proposal, design, nine capability specs). Target: 4–8 Jan 2027 (M1). **All ten decisions below are resolved in specs; do not make these choices inside implementation code.**

| # | Decision | Resolved choice | Rationale | Owning spec / location |
|---|---|---|---|---|
| 1 | Live flow-feature extraction | `scapy`/`dpkt` + `tcpdump` with a CICIDS2017-compatible feature builder | No Java/CICFlowMeter install on every machine; deterministic and unit-testable in Python; distribution shift measured explicitly | `detection` |
| 2 | SDN control | Open vSwitch commands (`ovs-ofctl`) plus `iptables`/`tc` inside Mininet namespaces; Ryu deferred to COULD | OVS-only in the SRS stack; fewer moving parts and simpler isolation boundary | `decision-application`, `digital-twin` |
| 3 | Classifier | Random Forest with class weights, no heavy tuning in M2; XGBoost comparison as SHOULD | SRS assumes RF reaches >90% without tuning; protects time for twin and response layers | `detection` |
| 4 | Twin topology form | Second Mininet instance with its own OVS bridge | Strongest isolation guarantee and unambiguous isolation test | `digital-twin`, `safety-and-isolation` |
| 5 | Final demo attacks | Minimum: hping3 SYN flood, Hydra SSH brute force, Nmap port scan; Slowloris and lateral movement as SHOULD | Matches M3 acceptance criteria and section 5.4 MUST items | `attack-generation` |
| 6 | Scoring weights | `w_c = 10`, `w_d = 3` defaults in config; calibrated by weight sweep and trade-off curve | Deterministic and explainable; presents subjectivity as a measured result | `response-scoring` |
| 7 | Containment `C` and disruption `D` definitions | `C` = additional nodes compromised + residual attack traffic ratio; `D` = affected legitimate services/hosts + legitimate traffic loss, each normalised to `[0, 1]`; raw counts logged alongside | Phase I report 5.3, SDD and IEEE paper define counts; Project Reference 5.5 adds traffic loss — combining both keeps scores comparable and honest | `response-scoring` |
| 8 | Dashboard transport | HTTP polling at <= 2 s; WebSockets as future upgrade | Meets 2 s refresh target with fewer dependencies and simple retry on failure | `dashboard-api` |
| 9 | Ownership | A: `dataset-pipeline`, `detection`; B: `digital-twin`, `attack-generation`; C: `response-scoring`, `decision-application`, `dashboard-api`; shared: `evaluation`, `safety-and-isolation` and integration | Maps to three members and parallel dependencies; team to ratify at kickoff, report sections agreed separately | `AGENTS.md` and `workplan.md` (team process, not a system behaviour) |
| 10 | Twin fidelity target | RMSE < 2% of flow statistics before candidate testing | Explicitly specified in SDD section 6 and Phase I report Table 7.1 | `digital-twin` |

## Parameters confirmed in SRS / SDD / Phase I report / IEEE paper

- Twin fidelity RMSE < 2% (SDD section 6; Phase I report Table 7.1).
- Provisional response latency < 1 s (Phase I report NFR and Table 4.2).
- Scoring `S = -(w_c*C + w_d*D)` with initial `w_c = 10`, `w_d = 3` (Project Reference, SDD, Phase I report, IEEE paper).
- Twin testing < 5 s, end-to-end <= 8 s, containment > 85%, legitimate traffic loss < 10%, dashboard refresh <= 2 s, detection accuracy > 90%.

## Protocol for future decisions

1. Draft a change proposal under `openspec/changes/<name>/` stating the chosen option and rationale.
2. Validate with `openspec validate <name>`.
3. Team reviews and approves; apply and archive so the decision lands in `openspec/specs/`.
4. Only then implement according to the spec.
