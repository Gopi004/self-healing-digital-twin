# Literature survey and novelty gap — condensed

Source (authoritative): `report_final (9) (1).pdf` (6 pages, 22 Dec 2026, "AI-Driven Self-Healing Digital Twin for Autonomous Network Intrusion Response: A Study and a Proposed Framework").
Earlier drafts with the same twelve-work review: `IEEE_Paper_Digital_Twin (5).pdf` ("A Survey and a Proposed Framework"), `Literature_Survey_Updated.pdf` (2-page summary table), `abstract.pdf`. LaTeX source also in Downloads: `IEEE_Paper_Digital_Twin.tex`, `IEEE_Paper_Digital_Twin (1).tex`, `IEEE_Paper_Digital_Twin (2).tex`.

## Paper structure (final version)

I Introduction (with Fig. 1: delayed intervention in current incident response vs automated classification); II Scope and Method of the Study (12 works, 2024–2026, four dimensions); III Review of Related Work in five groups A–E plus Table I; IV Observed Research Gaps; V Proposed Approach (architecture Fig. 2, component design, evaluation plan); VI Conclusion; 16 references.

Differences from the earlier `IEEE_Paper_Digital_Twin (5).pdf` draft: title changed from "A Survey" to "A Study", Fig. 1 added, references [14] Jiménez et al. (SDN forensic/IR), [15] Tavallaee et al. (NSL-KDD) and [16] Mnih et al. (DQN) added, and the explicit "no experimental results yet" sentence removed from the evaluation plan (the plan still describes future proxy evaluation). The twelve works, numbers, four gaps, scoring formula and architecture are unchanged.

## Survey scope and method

Twelve works from 2024–2026 examined on four dimensions: methodology, demonstrated strengths, limitations, and relevance to safe autonomous response. Grouped into five capability areas: classical ML detection, deep/hybrid detection, learning-based response, digital twins for security, and simulation environments for response testing.

## The twelve works (key numbers and limits)

| Ref | Work | Result | Limitation relevant to us |
|---|---|---|---|
| [1] Talele et al. 2026 | Feature engineering on NSL-KDD; DT/SVM/KNN/RF | RF 95.6% accuracy, 3.2% FAR, lightweight | No response; weak on phishing/insider misuse |
| [2] Shahid et al. 2025 | RF, DT, GNB, LSTM-CNN, Transformer on CICIDS2017 + home capture | RF/DT ~99.99% on CICIDS2017 | Offline only; custom dataset overfitting |
| [3] Mubeen & Gudla 2026 | DeepShieldIDS: CNN + LSTM + self-attention, SMOTE | ~98% accuracy, ~99% ROC-AUC; implicit feature importance | Conceptual REST/SIEM deployment; no latency or adversarial validation |
| [4] Yigit et al. 2025 | ssAE + CNN-GRU on Mininet, OpenDaylight, Docker twins | 99.72% accuracy, 0.215 ms latency | Twin supports detection only, not response; sync complexity |
| [5] Arun et al. 2026 | 9 ML models on CICIDS2017 web attacks, undersampling | RF best weighted accuracy 88.17% | SQLi recall 33.33%, XSS 18.37% — aggregate accuracy hides blind spots |
| [6] Tiwari & Kaur 2025 | MDP + DQN over allow/block/honeypot/throttle/isolate subnet | 98.6% detection, FPR <3%, 0.35 s, ~98% throughput | Actions applied directly to live traffic; no pre-deployment validation |
| [7] Narayan et al. 2025 | Paired t-test / ANOVA across rule-based, ML, DL incident response | Ransomware response 120 → 25 min; privacy violations 12% → 4% | Evaluative only; assumes direct live action |
| [8] Malikussaid & Sutiyo 2026 | DRL PPO Red Agent vs ensemble Blue Agent in physics-informed twin | F1 0.65 → 0.89; latency 1200 s → 210 s; SHAP | Twin is training environment, not runtime decision sandbox; requires RMSE < 2%; dual-use risk |
| [9] Erceylan et al. 2025 | Twin modes mapped to threat modelling / NIST CSF / ISO 23247 | Clean taxonomy | Purely conceptual; sync latency unresolved |
| [10] Ma et al. 2025 | Attention over logs/PMU + PPO in OpenDSS + NS-3 co-simulation | 40% faster frequency recovery, 60% less load loss | Closest test-before-deploy precedent, but power systems with heavy multi-source sync |
| [11] Sun et al. 2024 | Fuzzy clustering risk threshold for industrial control response | Response cost 27,825 → 325 units | Static, manually tuned rules |
| [12] Finistrella et al. 2025 | MininetGym: Gymnasium RL over Mininet, OpenDaylight, OVS | Modular reusable SDN simulation stack | Oriented to RL training, not discrete candidate scoring; needs root |

## Observed research gaps (our novelty claim)

1. **Detection is decoupled from action** — strongest classifiers terminate at an alert.
2. **Learned responses are not validated before deployment** — per-class blind spots make unvalidated live actions risky.
3. **Digital twins are used for detection support, training or threat modelling, not runtime response scoring** — only [10] tests responses in a replica, in cyber-physical power systems.
4. **Containment and disruption are rarely scored jointly at runtime** — no per-incident comparison an operator can inspect.

Proposed gap fill: a synchronised twin used as a **runtime decision sandbox** that scores candidate responses (isolate node, block source IP, rate-limit) on containment vs disruption before any action reaches production, with a two-tier response (immediate reversible provisional rate-limit, then optimal twin-validated fix).

## Design rationale drawn from the survey

- Random Forest as lightweight in-process detector; 95.6% / 3.2% FAR from [1] as accuracy target; log-transform and per-class metrics from [2] and [5].
- Low-confidence alerts default to cautious reversible action rather than acting uniformly on the predicted label.
- Mininet + OVS twin construction from [4]/[12], but repurposed as a runtime decision sandbox; flow-level sync to stay cheap; RMSE fidelity check in the spirit of [8].
- Candidate action vocabulary from [6]; scoring `S = -(w_c*C + w_d*D)` with `w_c=10, w_d=3` following weighted multi-objective rewards in [8] and [10].
- Evaluation proxies: accuracy and per-class recall on held-out CICIDS2017, end-to-end latency, containment rate, estimated disruption, paired tests against fixed default and threshold-gated baselines from [7] and [11].

**Status:** the paper reports no experimental results; implementation is ongoing.
