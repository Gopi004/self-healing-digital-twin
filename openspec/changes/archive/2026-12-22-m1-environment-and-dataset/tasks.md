# Tasks: M1 — Environment and dataset ready

## 1. Environment check and Python dependencies

- [x] 1.1 Create `requirements.txt` with pinned-compatible minimums for pandas, pyarrow, numpy, scikit-learn, Flask, scapy, PyYAML and pytest; allowed files: `requirements.txt`. Verify `python3 -m pip install -r requirements.txt` succeeds.
- [x] 1.2 Create `scripts/setup_env.sh` (checks OS, Python 3.9+, Mininet, Open vSwitch, tcpdump, hping3/hydra/nmap and Python imports; `--install` opts into apt/pip installs; ends with `pytest -m "not mininet"`; no host interface changes and no cloud commands); allowed files: `scripts/setup_env.sh`. Verify `bash scripts/setup_env.sh --check` runs cleanly and reports missing optional tools without failing.

## 2. Cleaned dataset in gitignored data/

- [x] 2.1 Copy `train.parquet`, `val.parquet`, `heldout_test.parquet` and `dataset_summary.json` from `/mnt/c/Users/aksha/Downloads/` into `data/`; allowed files: `data/*` (gitignored, not committed). Verify row counts and 76-feature schema match `dataset_summary.json` and `git status --short` lists no data files.
- [x] 2.2 Create `docs/knowledge/dataset.md` documenting source citation (Sharafaldin et al., ICISSP 2018), file schema (76 features + `Label` + `source_file`), split sizes, class counts, label `\ufffd` normalisation and the held-out tuning boundary; allowed files: `docs/knowledge/dataset.md`. Verify `docs/knowledge/README.md` links to it (allowed file: `docs/knowledge/README.md`).

## 3. Dataset loader with held-out guard

- [x] 3.1 Create `src/dataset/__init__.py` and `src/dataset/loader.py` with: `FEATURE_COLUMNS` (76 names), `load_split(split, data_dir=None)` returning `(X, y)` with `source_file` excluded and `\ufffd` normalised to `-`, `assert_split_allowed(split)` rejecting `heldout_test` for tuning helpers, and `class_weights(y)` computed from the given split only; allowed files: `src/dataset/__init__.py`, `src/dataset/loader.py`. Verify importing the package and loading each split on the real `data/` files succeeds with expected shapes.
- [x] 3.2 Create `tests/test_dataset_loader.py` with synthetic parquet fixtures covering schema order, `source_file` exclusion, label normalisation, class weights from train only and the `heldout_test` guard plus a real-data check that is skipped when `data/` is empty; allowed files: `tests/test_dataset_loader.py`. Verify `pytest -m "not mininet" tests/test_dataset_loader.py` passes.

## 4. Fallback downloader and setup docs

- [x] 4.1 Create `scripts/download_dataset.py` taking `--input` (local `MachineLearningCSV.zip` or CSV directory), performing MUST cleaning (trim headers, drop `Destination Port` and `Fwd Header Length.1`, drop duplicates, handle NaN/inf, keep multi-class labels, seed-42 stratified train/val/heldout split), and writing the three parquet files + `dataset_summary.json` into `data/` with the citation printed; allowed files: `scripts/download_dataset.py`. Verify `--help` works and unit-level cleaning/splitting logic is exercised by a synthetic CSV test in `tests/test_dataset_loader.py`.
- [x] 4.2 Replace placeholder `README.md` with short setup/run instructions (clone, `openspec init --tools opencode`, `scripts/setup_env.sh`, dataset options, test commands including sudo Mininet tests); allowed files: `README.md`. Verify instructions match `AGENTS.md`.

## Gate

- `python3 -m pytest -m "not mininet"` passes.
- `openspec validate --all` passes.
- `git status --short` shows no CICIDS2017 CSV/parquet file staged or tracked.
