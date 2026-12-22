# Workplan and ownership

Source: `Project Reference Features and Workplan (Self-Healing Digital Twin NIDS).pdf` (section 6) and `workplan.pdf`.

## Milestones

| ID | Date | Goal | Acceptance criteria |
|---|---|---|---|
| M1 | 8 Jan 2027 | Environment and dataset ready | Mininet, OVS, Python stack on all three machines; CICIDS2017 downloaded, cleaned and split; each member can start a Mininet topology and load the dataset |
| M2 | 22 Jan 2027 | Detection layer | Random Forest >90% with per-class metrics; live flow-feature extraction; hand-launched hping3 flood classified correctly with confidence score |
| M3 | 29 Jan 2027 | Digital twin and attack generation | 8–15 node topology, isolated twin, state sync, scripted hping3 / Hydra / Nmap; scenario runner reproduces same attack twice with logged ground truth |
| M4 | 12 Feb 2027 | Response scoring engine | Candidate actions tested on twin and scored; latency <5 s; engine ranks isolate, block, rate-limit for a DoS and picks a sensible winner |
| M5 | 19 Feb 2027 | Two-tier response and integration | Provisional action at detection, optimal action after evaluation, full pipeline <=8 s; one command runs detection → sync → test → apply end to end |
| M6 | 26 Feb 2027 | Dashboard and evaluation | Side-by-side networks, 2 s refresh, REST endpoints, containment >85%, disruption <10%; full live demo from a clean start |
| M7 | Mar 2027 | Final delivery and research paper | Integration fixes, benchmarking write-up, release package and docs, final demo, paper manuscript |

## Week-by-week

- 4–8 Jan: install/verify environment on every machine; download and clean CICIDS2017; agree repo layout and config format; resolve section 11 decisions. Ends at M1.
- 11–15 Jan: baseline Random Forest and per-class evaluation; start Mininet topology and benign traffic generators; draft twin state model.
- 18–22 Jan: imbalance handling, feature importance, threshold theta; live flow-feature extraction. Ends at M2.
- 25–29 Jan: attack scripts and scenario runner, intensity calibration, ground-truth logging; twin sync and snapshot/reset. Ends at M3.
- 1–5 Feb: candidate actions as callable functions (iptables, tc, OVS or Ryu); containment/disruption measurement on twin; dashboard skeleton and API.
- 8–12 Feb: scoring formula, weight configuration, candidate-set logic, latency tuning. Ends at M4.
- 15–19 Feb: provisional tier, replacement logic, fallback and error handling, audit log; integrate all layers. Ends at M5.
- 22–26 Feb: dashboard views, controls and metrics; full evaluation against baselines; fix defects. Ends at M6.
- 27–28 Feb: buffer, demo rehearsal, update Phase II report and paper experiment section.

## Ownership (confirm as a team)

- Member A (Akshay Anil): `dataset-pipeline`, `detection` — dataset, model, live feature extraction, classifier evaluation.
- Member B (Amithesh K): `digital-twin`, `attack-generation` — Mininet topology, twin sync, traffic and attack scripts, fidelity check.
- Member C (Gopikrishna P): `response-scoring`, `decision-application`, `dashboard-api` — candidate actions, scoring engine, two-tier logic, Flask dashboard and API.
- Shared: `evaluation`, `safety-and-isolation`, integration, testing, report writing. A+B pair mid-January (bridging detection to live twin traffic); B+C pair early February (response engine acting on twin).

## Dependencies

Environment setup → detection layer and twin (parallel). Detection + twin → response scoring engine → two-tier integration. Integration → dashboard completion and evaluation. Evaluation results → research paper.

**Build a thin vertical slice first:** one DoS attack → detection → block-IP response, before adding more attack types.

## Suggested task board fields

Milestone (M1–M6), Priority (MUST / SHOULD / COULD), Owner, Estimate, Iteration (week-by-week plan). Roughly 30–40 issues, one per feature group, not per bullet.
