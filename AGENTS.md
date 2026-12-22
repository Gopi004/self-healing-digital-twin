# AGENTS.md — AI-Driven Self-Healing Digital Twin for Autonomous Network Intrusion Response

## Project identity

- B.Tech CSE capstone (CSD 416, Phase II), team of three. Module owners are listed
  under Ownership.
- Proof of concept only: no production deployment, no real enterprise network,
  no cloud dependency, attack volumes scaled to the emulated network.
- ML is used **only for detection**. Response selection is simulation + a fixed,
  explainable scoring function. There is no reinforcement learning.

## Read these first, in this order

1. `openspec/config.yaml` — durable project context and constraints.
2. `openspec/specs/<capability>/spec.md` for every capability you touch.
3. `config/project.yaml` — resolved weights, thresholds and latency budgets.
4. The active change under `openspec/changes/<name>/`: `proposal.md`, `specs/`,
   `design.md` (if present), `tasks.md`.
5. `docs/knowledge/` — condensed SRS, SDD, feature catalogue and workplan.
6. Only then, the code you are about to change.

Read specs before planning; plan before executing. Never invent behaviour that is
absent from the specs. If a decision is missing, stop and ask — settle it in a short
OpenSpec change proposal, never inside implementation code.

## Hard rules (non-negotiable)

### Architecture

1. **Twin isolation.** The digital twin runs as a second Mininet instance with its own
   OVS bridge, isolated from production (see `digital-twin` and
   `safety-and-isolation` specs). A test action on the twin MUST NOT be able to affect
   production. Verify isolation with a test, not an assumption.
2. **Deterministic scoring.** `S = -(w_c * C + w_d * D)`, default `w_c = 10`,
   `w_d = 3`, both in `config/project.yaml`. Highest score wins; ties go to the more
   reversible, cheaper action. No learned policy, no RL, no hidden heuristics. As
   defined in `response-scoring`, `C` = additional nodes compromised plus residual
   attack traffic ratio and `D` = affected legitimate services/hosts plus legitimate
   traffic loss, each normalised to [0, 1]; log raw counts alongside.
3. **Flow-level sync.** Mirror node status, active connections and traffic volume at
   flow level, triggered at detection. Run a fidelity check (RMSE of flow statistics)
   before testing candidates; proceed only when RMSE < 2% (SDD section 6, Phase I
   report Table 7.1).
4. **Provisional response.** Apply a reversible rate-limit immediately at detection
   (target under 1 s, Phase I report NFR). It must be safe, reversible and
   auto-expiring. The twin-validated optimal action replaces it; never leave both
   rules active.
5. **Low confidence.** Detections below threshold θ get the provisional action only
   and are flagged for human review. Do not start twin evaluation.
6. **Fallback.** If sync fails, keep the provisional action, log the reason and flag
   for manual review. Twin testing of all candidates must finish within 5 s in total;
   drop any candidate that has not finished. If no candidate is acceptable, keep the
   provisional action and alert.
7. **Audit trail.** Log detection event, candidates, C, D, scores, chosen action,
   timestamps and any override to the evaluation/event store.

### Safety (the agent runs with sudo, so these matter)

8. **Attack tools only against the emulation.** hping3, Hydra and Nmap run only from
   the attacker host inside Mininet, against Mininet host IPs. Never against the WSL
   host, the Windows host, the LAN or the internet. The scenario runner must refuse any
   target outside the topology's subnet.
9. **Rules stay inside the emulation.** Apply iptables, tc and OVS rules only inside
   Mininet node namespaces or the emulated switch, never on the host's own
   interfaces. Use `sudo` only for Mininet, Open vSwitch and `ip netns` commands, and
   for the Mininet tests. No destructive commands (for example `rm -rf`) outside the
   repo.
10. **Secrets.** Credentials and keys never go into chat, git or spec files.
11. **Dataset.** Never commit CICIDS2017 CSVs. Use the download script and `.gitignore`.

### Data and claims

12. **Honest evaluation.** Keep a held-out test set that is never used for tuning.
    Report per-class precision, recall, F1 and a confusion matrix, not accuracy alone.
13. **No unmeasured claims.** Do not state a result as measured until a script
    produces it. Research paper and reports are separate deliverables.
14. **Priority order.** Do MUST items before SHOULD, and SHOULD before COULD. Do not
    start a COULD item without team approval.

## Build order

Build a thin vertical slice first: one DoS attack (hping3 SYN flood) → detection →
block-IP response on the twin → apply. Then extend with more attack types and
candidate actions.

| Milestone | Date | Goal |
|---|---|---|
| M1 | 8 Jan 2027 | Environment and dataset ready |
| M2 | 22 Jan | Detection layer |
| M3 | 29 Jan | Twin and attack generation |
| M4 | 12 Feb | Response scoring engine |
| M5 | 19 Feb | Two-tier response and integration |
| M6 | 26 Feb | Dashboard and evaluation |

## Capability map

| Capability | Covers |
|---|---|
| `dataset-pipeline` | CICIDS2017 download, cleaning, splitting, class handling |
| `detection` | Flow features, Random Forest, per-class metrics, confidence |
| `digital-twin` | Topology, state model, sync, snapshot/reset, fidelity |
| `attack-generation` | hping3, Hydra, Nmap, scenario runner, ground-truth logs |
| `response-scoring` | Candidate actions, C and D measurement, scoring formula |
| `decision-application` | Provisional tier, replacement, iptables/tc/OVS, rollback |
| `dashboard-api` | Flask, `/detect`, `/twin_state`, topology views, metrics |
| `evaluation` | Metrics, baselines, paired tests, ablations |
| `safety-and-isolation` | Namespace isolation, error handling, fallback, audit |

Capabilities are durable behaviours, not task names. Reuse an existing capability
path instead of inventing a near-duplicate.

## Repository layout

```text
openspec/            specs and in-flight changes (source of truth)
config/              resolved decision parameters (weights, thresholds, budgets)
(not in repo)        OpenSpec skills install to ~/.agents/skills/ on each machine;
                     every teammate runs `openspec init --tools opencode` after cloning
docs/knowledge/      condensed project memory
src/                 one module per layer: detection, twin, response, dashboard
scripts/             attack runners, dataset download, demo scenario
tests/               pytest unit tests; Mininet integration tests marked `mininet`
data/                gitignored dataset and generated artifacts
AGENTS.md            this file
README.md            setup and run instructions
```

## Per-task loop

1. Read the relevant specs and the active change. State which files you will edit.
2. Plan before executing. Use `/openspec-explore` if the approach is unclear.
3. If the change needs design decisions, use `/openspec-propose` and `design.md`;
   record the decision and its rationale.
4. Validate the change with `openspec validate` before implementing.
5. Apply the change with the OpenSpec apply command. Implement only the files listed
   for the task. Each task in `tasks.md` lists the files it may edit; if a task has
   no file list, ask before editing.
6. Run the tests, then open a PR. **PR gate:** `pytest` AND `openspec validate --all`
   must both pass.
7. After the change is verified, `/openspec-archive-change` merges the delta into
   `openspec/specs/`.

If a task requires editing a file outside its stated boundary, stop and ask. Do not
silently widen the scope. Command names must match what OpenCode shows when you type
`/`.

## Ownership (resolved in `docs/knowledge/open-decisions.md`; ratify at kickoff)

- Member A: `dataset-pipeline`, `detection`.
- Member B: `digital-twin`, `attack-generation`.
- Member C: `response-scoring`, `decision-application`, `dashboard-api`.
- Shared: `evaluation`, `safety-and-isolation`, integration.

## Verification gates

- Unit tests (run anywhere, including GitHub Actions): `pytest -m "not mininet"`.
- Mininet and OVS integration tests (Ubuntu only, need sudo, cannot run in GitHub
  Actions): `sudo $(which python) -m pytest -m mininet`. Run locally and paste the
  output into the PR.
- Targets from the SRS: detection accuracy above 90% with per-class metrics; twin
  testing under 5 s; end-to-end (detection → provisional → sync → test → apply)
  within 8 s; containment above 85%; legitimate traffic loss below 10%; dashboard
  refresh at least every 2 s.

## Decision protocol

All ten section 11 decisions are resolved by the archived change
`openspec/changes/archive/2026-12-22-resolve-open-decisions/`, recorded in
`docs/knowledge/open-decisions.md`, encoded in `config/project.yaml`, and enforced by
the nine specs in `openspec/specs/`. Do not revisit them inside implementation code.

Any future design decision MUST be settled in a short OpenSpec change proposal,
validated and approved before implementation.

## Style

Python 3.9+, scikit-learn, pandas, numpy, Mininet, Open vSwitch, Flask. Keep functions
small, comment non-obvious logic, document API endpoints, and keep scoring weights in
config rather than hard-coded constants.
