# Proposal

## Why

Section 11 of the Project Reference lists ten unresolved decisions that block implementation: until tool, topology, scoring and transport choices are fixed in specs, teammates and agents would make them implicitly inside code. M1 (8 Jan 2027) requires these decisions settled together, and `AGENTS.md` forbids settling them in implementation code.

## What Changes

- Establishes baseline capability specs for the nine capabilities in `AGENTS.md`, derived from the MUST items of `docs/knowledge/feature-catalogue.md` with testable scenarios.
- Resolves all ten open decisions with concrete, auditable choices:
  1. Live flow-feature extraction: `scapy`/`dpkt` + `tcpdump` with a CICIDS2017-compatible feature builder.
  2. SDN control: Open vSwitch commands (`ovs-ofctl`) only; Ryu deferred to COULD.
  3. Classifier: Random Forest with class weights and no heavy tuning in M2; XGBoost comparison as SHOULD.
  4. Twin form: second Mininet instance in an isolated namespace / OVS bridge.
  5. Demo attacks: hping3 SYN flood, Hydra SSH brute force, Nmap port scan (minimum).
  6. Weights: `w_c = 10`, `w_d = 3` defaults, configurable, calibrated by weight sweep and trade-off curve.
  7. Containment `C` and disruption `D`: both node/compromise counts and normalised traffic impact, each in `[0, 1]`.
  8. Dashboard transport: HTTP polling at <= 2 s.
  9. Ownership: as recorded in `AGENTS.md` and `docs/knowledge/workplan.md` (team to confirm).
  10. Twin fidelity gate: RMSE of flow statistics < 2% before candidate testing (confirm against SRS).
- Defines the thin vertical slice as the first implementation target: one DoS attack → detection → block-IP response.

**Scope boundaries:** proof of concept on emulated Mininet networks only; no production deployment, no real enterprise network, no cloud dependency, no reinforcement learning, no changes to the SRS performance targets.

## Capabilities

### New Capabilities
- `dataset-pipeline`: CICIDS2017 acquisition, cleaning, multi-class labels and stratified splits.
- `detection`: live flow-feature extraction and Random Forest classification with confidence and per-class metrics.
- `digital-twin`: isolated Mininet topology, Python state model, flow-level sync, fidelity check and snapshot/reset.
- `attack-generation`: hping3, Hydra and Nmap attacks, intensity calibration, scenario runner and ground-truth logs.
- `response-scoring`: candidate actions on the twin, containment/disruption measurement and deterministic scoring.
- `decision-application`: provisional tier, optimal replacement, OVS application and fallback.
- `dashboard-api`: Flask REST endpoints, side-by-side topology view, alerts, comparison table and metrics.
- `evaluation`: detection/response/disruption/latency metrics, baselines, ablations and failure injection.
- `safety-and-isolation`: twin isolation proof, emulation-only attack/rule boundaries, error handling and audit trail.

### Modified Capabilities
- None (no existing specs).

## Impact

- `openspec/specs/` gains nine baseline capability specs after this change is archived.
- `docs/knowledge/open-decisions.md` moves from "open" to "resolved" once approved.
- Implementation of `src/` modules and `scripts/` starts only after these specs are accepted; no application code is changed by this proposal.
- Ownership decision is a team confirmation item recorded in `AGENTS.md` and `docs/knowledge/workplan.md`, not a system behaviour.
