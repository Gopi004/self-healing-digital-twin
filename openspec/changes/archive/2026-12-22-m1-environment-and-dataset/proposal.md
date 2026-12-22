# Proposal: M1 — Environment and dataset ready

## Why

Milestone M1 (8 Jan 2027) requires a working local environment and a prepared CICIDS2017 dataset before any detection or twin code is written. This Ubuntu 22.04/WSL2 host has Mininet, Open vSwitch and `tcpdump`, but is missing `scikit-learn`, `flask`, `scapy`, `hping3`, `hydra` and `nmap`. The team's cleaned, stratified dataset currently lives outside the repo (3 parquet splits + `dataset_summary.json`); no loader, setup script, dependency list or run instructions exist yet.

## What Changes

- Add `requirements.txt` for Python dependencies (pandas, pyarrow, numpy, scikit-learn, Flask, scapy, PyYAML, pytest).
- Add `scripts/setup_env.sh`: non-destructive environment check/install for Ubuntu/WSL2 (OS, Python 3.9+, Mininet, OVS, `tcpdump`, attack tools, Python packages), then run `pytest -m "not mininet"`. No cloud dependencies.
- Add `scripts/download_dataset.py`: takes a local `MachineLearningCSV.zip` or CSV directory from the official CIC download (registration required), performs the documented MUST cleaning steps, and writes the same 76-feature, 15-class, seed-42 stratified parquet splits plus `dataset_summary.json` into gitignored `data/`.
- Copy the team's already-cleaned `train.parquet`, `val.parquet`, `heldout_test.parquet` and `dataset_summary.json` into gitignored `data/` on this machine (never committed).
- Add `src/dataset/loader.py` implementing the `dataset-pipeline` contract over the parquet splits: fixed 76-feature order, `Label` string normalisation, `source_file` exclusion from features, class weights from the training split only, and a guard preventing `heldout_test` from being passed to tuning helpers.
- Add `docs/knowledge/dataset.md` (schema, splits, citation, known label-encoding issue) and replace the placeholder `README.md` with setup/run instructions.
- Add `tests/test_dataset_loader.py` using synthetic parquet fixtures plus real-data presence checks when `data/` is populated.

## Capabilities

### New Capabilities
None.

### Modified Capabilities
None — no requirement changes. This change implements the existing `dataset-pipeline` and `safety-and-isolation` specs and prepares the environment for `detection` and `digital-twin`. `skip_specs: true` is set in `.openspec.yaml`.

## Impact

- Local environment only (Ubuntu 22.04+ / WSL2 or Ubuntu VM); no production or host network changes.
- `data/` stays gitignored; no CICIDS2017 CSV or parquet file is committed.
- No OpenSpec decision is settled or changed — all ten section 11 decisions remain as archived in `2026-12-22-resolve-open-decisions`.
- No detection, twin, attack, scoring, application or dashboard implementation in this change.
