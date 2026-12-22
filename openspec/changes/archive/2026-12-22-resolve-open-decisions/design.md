# Design

## Context

Documentation and design are complete (SRS, SDD, Phase I report, twelve-work survey, work plan), while implementation has not started. `docs/knowledge/` now holds condensed versions of those PDFs and `AGENTS.md` defines hard safety and workflow rules. Section 11 of the Project Reference lists ten open decisions that must be settled before any layer is coded. See `proposal.md` for motivation and `docs/knowledge/survey.md` for the literature basis.

## Goals / Non-Goals

**Goals:**
- Fix all ten open decisions in one reviewable spec baseline so implementation never invents behaviour.
- Reconcile conflicts between the Project Reference, SRS, SDD and Phase I report into one coherent set of requirements.
- Keep the scoring engine deterministic, explainable and free of reinforcement learning.

**Non-Goals:**
- Implementing application code, training the final model, or producing measured results (separate future changes).
- Role-based authentication as a MUST: SDD and Phase I FR-5.3 list it, while the Project Reference tags it COULD. Deferred to a later change after M6; dashboard/API endpoints are specified without an auth requirement.
- Continuous per-packet mirroring: specs follow the Project Reference's detection-triggered flow-level sync and note the SRS/SDD "continuously" wording as superseded to keep sync cheap.

## Decisions

### 1. Live feature extraction: `scapy`/`dpkt` + `tcpdump`
Alternatives: CICFlowMeter (Java, feature parity with CICIDS2017). Chosen because a Python feature builder is deterministic, unit-testable without a Java runtime and avoids per-machine CICFlowMeter setup. A CICIDS2017-compatible feature mapping and explicit distribution-shift measurement mitigate parity risk; fine-tuning on twin-generated flows is the fallback if the gap is large.

### 2. Enforcement: Open vSwitch commands only (`ovs-ofctl`), no Ryu in M1–M6
Alternatives: Ryu SDN controller REST calls. The SRS/SDD stack lists OVS and OpenFlow enforcement, but the SDD's Ryu controller is optional. Direct `ovs-ofctl` rules plus `iptables`/`tc` inside Mininet namespaces reduce failure modes and keep isolation easy to verify. Holds both production and twin on separate OVS bridges. Ryu remains a COULD.

### 3. Classifier: Random Forest with class weights, no heavy tuning in M2
Alternatives: XGBoost, hyperparameter search. SRS assumes Random Forest reaches >90% without tuning, and [1] reports 95.6% / 3.2% FAR with a lightweight RF. XGBoost comparison and tuning are SHOULD work after the vertical slice. Log-transform for skewed features and class weights address imbalance; per-class metrics expose weak classes ([5]: SQLi 33%, XSS 18% recall).

### 4. Twin form: second Mininet instance
Alternatives: namespace inside a single Mininet instance. A second instance with its own OVS bridge gives the strongest isolation boundary and makes the isolation test unambiguous. Both instances are built from one topology config (8–15 nodes: user zone, server zone with web/SSH targets, attacker host, OVS).

### 5. Demo attacks: hping3 SYN flood, Hydra SSH brute force, Nmap port scan
Alternatives: Slowloris, SQLi/XSS, botnet/lateral movement. These three match M3 acceptance criteria and cover volumetric, credential and reconnaissance classes with available tools. Slowloris and lateral movement are SHOULD additions later; web attacks are COULD.

### 6. Scoring weights: defaults `w_c = 10`, `w_d = 3`, configurable
Alternatives: learned weights or fixed unweighted sum. Fixed linear weights are deterministic and human-readable, as required by the SRS and novelty claim. Weights live in config; calibration uses a weight sweep and containment/disruption trade-off curve during evaluation rather than hidden tuning.

### 7. C and D definitions: counts plus traffic impact, normalised to [0, 1]
The Phase I report (5.3), SDD and IEEE paper define `C` as additional nodes compromised and `D` as affected legitimate services/dependent hosts (counts), while the Project Reference (5.5) also requires legitimate traffic loss and residual attack volume. Specs combine both so that `C` = additional compromised nodes + residual attack traffic ratio, and `D` = affected legitimate services/hosts + legitimate traffic loss, normalised to [0, 1]. This keeps the linear score comparable across scenarios while honouring both sources. Tie-breaking prefers the more reversible, cheaper action.

### 8. Dashboard transport: HTTP polling at <= 2 s
Alternatives: WebSockets. Polling meets the 2 s refresh target with fewer dependencies and simpler error handling; a poll failure retries without affecting the pipeline. WebSockets remain a future upgrade.

### 9. Ownership
Confirmed as recorded in `AGENTS.md` and `docs/knowledge/workplan.md`: Member A `dataset-pipeline`/`detection`, Member B `digital-twin`/`attack-generation`, Member C `response-scoring`/`decision-application`/`dashboard-api`, shared `evaluation`/`safety-and-isolation` and integration. Team to ratify at kickoff; report sections are a team process item, not a system behaviour.

### 10. Twin fidelity gate: RMSE < 2%
Confirmed in SDD section 6 and Phase I report Table 7.1 (in the spirit of [8]). Provisional latency < 1 s is confirmed in Phase I report NFR/Table 4.2. If RMSE >= 2%, candidate testing is not started and the provisional tier is retained with manual review flag.

### Flow of a detection event
Traffic capture → fixed-window feature extraction → Random Forest classification → (below theta: provisional only + review flag) → provisional rate-limit < 1 s → flow-level sync to twin → fidelity check (RMSE < 2%) → snapshot → apply each candidate on twin over a short propagation window → measure C and D → score `S` → select highest (tie: reversible/cheap) → apply to production and remove provisional → log audit record → dashboard polling reflects all stages within 8 s end to end.

## Risks / Trade-offs

- **Distribution shift (CICIDS2017 vs Mininet traffic)** → measure detection on twin-generated flows early; log-transform and fine-tune on twin flows if accuracy drops; report per-class metrics.
- **Feature parity without CICFlowMeter** → keep feature builder mapping explicit and versioned; add parity tests against CICIDS2017 feature names.
- **Two Mininet instances on one machine** → keep topology at 8–15 nodes, throttle attack intensity, watch CPU; consider separate VMs if saturated.
- **Normalised C and D lose raw counts** → log raw counts alongside normalised values in the Action Evaluation Table for explainability.
- **Polling at 2 s adds latency to UI, not to response** → pipeline is independent of dashboard polling; update failure retries only.
- **Sync on detection rather than continuously** → twin may be stale if state changes between events; fidelity check and >1 s lag reset from SDD guard against it.
- **Auth deferred despite SDD/FR-5.3** → acceptable for a proof-of-concept demo on an isolated host; revisit before any non-demo exposure.

## Rollout / Migration Plan

1. Archive this change so the nine delta specs become `openspec/specs/`.
2. Update `docs/knowledge/open-decisions.md` to mark decisions resolved and keep `AGENTS.md` hard rules unchanged.
3. Implement the thin vertical slice first: one hping3 SYN flood → detection → block-IP candidate on the twin → apply, with isolation test.
4. Extend in milestone order M1–M6 per `docs/knowledge/workplan.md`.

## Open Questions

None that change specs or task breakdown. Exact attack intensity values and theta threshold are calibration parameters to be measured during M2–M3, not design decisions.
