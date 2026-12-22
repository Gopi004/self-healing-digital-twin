# Design: M1 — Environment and dataset ready

## Context

The nine capability specs and all ten section 11 decisions are archived in `openspec/specs/` and `config/project.yaml`. No application code exists. This change is setup only: make the environment reproducible and make the cleaned CICIDS2017 dataset loadable with a strict, tested contract. Existing host: Ubuntu 22.04.5 (WSL2), Python 3.10.12, `mn`, `ovs-ofctl`, `tcpdump` present; `scikit-learn`, `flask`, `scapy`, `hping3`, `hydra`, `nmap` absent.

## Goals / Non-Goals

**Goals:**
- One non-destructive setup script and one requirements file that get a teammate from a fresh Ubuntu/WSL2 machine to a verified baseline.
- A dataset loader that enforces the `dataset-pipeline` and `safety-and-isolation` rules (76 features, multi-class labels, held-out guard).
- Documented dataset provenance and schema for the team.

**Non-Goals:**
- Training a model, launching Mininet, generating attacks, scoring responses or building the dashboard (later milestones).
- Installing or configuring anything on the Windows host or LAN, and any cloud dependency.
- Re-cleaning the team's already-cleaned parquet splits on this machine.

## Decisions

### Dataset form: pre-cleaned parquet splits in gitignored `data/`
The team already produced `train.parquet` (1,429,224 rows), `val.parquet` (357,307) and `heldout_test.parquet` (446,633) with 76 numeric features, `Label`, `source_file`, seed 42 and 15 classes. All numeric columns are free of nulls, NaNs and infinities. The loader reads these directly; `scripts/download_dataset.py` reproduces the same splits from the official CIC CSVs for teammates who do not have the parquet files.

### Label normalisation
Three labels contain `\ufffd` where an en-dash was lost (`Web Attack � Brute Force`, `Web Attack � XSS`, `Web Attack � Sql Injection`). The loader replaces `\ufffd` with `-` so canonical names are `Web Attack - Brute Force`, `Web Attack - XSS`, `Web Attack - Sql Injection`. The same normalisation applies to both dataset labels and live detection alert names.

### Held-out guard
`load_split("heldout_test")` is allowed for final evaluation only. Helper functions that influence tuning (class weights, feature selection, scaling) accept only `train` or `val` and raise `ValueError` on `heldout_test`. This enforces the `dataset-pipeline` tuning boundary in code, not just in prose.

### Setup script safety
`scripts/setup_env.sh` checks prerequisites and reports status; it installs Python packages and (when `--install` is passed) system packages via `apt-get` only for attack tools/Mininet/OVS. It never runs `rm -rf`, never modifies host interfaces, never starts an attack, and ends with `pytest -m "not mininet"`. Teammates on WSL2 with working OVS can run it without `--install`.

### CIC download mechanism
The official UNB/CIC page (`https://www.unb.ca/cic/datasets/ids-2017.html`) links to a registration-gated download (`https://cicresearch.ca/CICDataset/CIC-IDS-2017/`), so there is no anonymous direct CSV URL. `download_dataset.py` therefore takes `--input <MachineLearningCSV.zip or CSV directory>` supplied by the teammate and records the required Sharafaldin et al. (2018) citation.

## Risks / Trade-offs

- **Parquet files are not in git** → every teammate must either receive the cleaned splits or run `download_dataset.py` on the CIC CSVs; `README.md` documents both paths.
- **342 MB local copy** → cheap on disk, but never stage `data/*`; `.gitignore` already covers it and `tests/test_config.py` style checks can assert no tracked data files.
- **System package installs need sudo** → `--install` is explicit and opt-in; default mode is check-only.
- **Distribution shift (CICIDS2017 vs Mininet traffic)** → unchanged from the archived design; addressed in M2/M3, not M1.

## Verification

- `openspec validate --strict --all` passes.
- `python3 -m pytest -m "not mininet"` passes, including synthetic-fixture loader tests.
- `bash scripts/setup_env.sh --check` reports tool/dependency status without changing the system.
- `git status --short` shows no parquet or CSV files tracked or staged.
