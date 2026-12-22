# Tasks

## 1. Record resolved decisions in the knowledge base

- [x] 1.1 Update `docs/knowledge/open-decisions.md` to mark all ten decisions resolved with their chosen option, rationale and the spec capability that owns each; allowed files: `docs/knowledge/open-decisions.md`. Verify every row has a resolution and no option remains marked "open".
- [x] 1.2 Update `docs/knowledge/README.md` to note that section 11 decisions are resolved by this change and point to `openspec/specs/`; allowed files: `docs/knowledge/README.md`. Verify the index matches the files present.

## 2. Encode decision parameters in shared configuration

- [x] 2.1 Create `config/project.yaml` with the resolved parameters: `w_c: 10`, `w_d: 3`, `rmse_threshold: 0.02`, `provisional_latency_s: 1`, `twin_test_latency_s: 5`, `end_to_end_latency_s: 8`, `dashboard_refresh_s: 2`, `confidence_theta`, `topology_node_min: 8`, `topology_node_max: 15`, `demo_attacks: [syn_flood, ssh_brute_force, port_scan]`, `dashboard_transport: polling`, `twin_form: second_mininet_instance`, `sdn_control: ovs_ofctl`; allowed files: `config/project.yaml`. Verify the file parses as YAML and contains every listed key.
- [x] 2.2 Add `tests/test_config.py` asserting default weights, latency budgets, RMSE target and demo attack set match the SRS/SDD/Phase I report, with no hard-coded duplicates in application code; allowed files: `tests/test_config.py`. Verify `pytest -m "not mininet" tests/test_config.py` passes (install pytest via `requirements.txt` if absent).

## 3. Validate specs and safety alignment

- [x] 3.1 Run `openspec validate --all` and fix any spec formatting or scenario issues in `openspec/changes/resolve-open-decisions/specs/**`; allowed files: `openspec/changes/resolve-open-decisions/specs/**/*.md`. Verify `openspec validate --all` reports no errors.
- [x] 3.2 Confirm `AGENTS.md` hard rules and `openspec/config.yaml` context agree with the nine capability specs on isolation, deterministic scoring, flow-level sync, provisional fallback and emulation-only boundaries; allowed files: `openspec/config.yaml`. Verify no conflicting rule remains.

## Workflow follow-up

- Team reviews and ratifies the ten decisions and the ownership assignment before M1 (4–8 Jan 2027).
- Archive the change after review; the nine delta specs become `openspec/specs/`.
- Verify archived specs with `openspec validate --all` and `openspec list --specs`.
- Start the next change with the thin vertical slice: one hping3 SYN flood → detection → block-IP on the twin → apply.
