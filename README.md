# AI-Driven Self-Healing Digital Twin for Autonomous Network Intrusion Response

B.Tech CSE capstone (CSD 416, Phase II) — proof of concept on an emulated Mininet
network. ML is used for detection only; response selection is deterministic scoring
on an isolated digital twin. No production deployment, no cloud dependency.

## Setup (Ubuntu 22.04+ / WSL2 / Ubuntu VM)

```bash
git clone git@github.com:Gopi004/self-healing-digital-twin.git
cd self-healing-digital-twin
openspec init --tools opencode          # installs OpenSpec skills to ~/.agents/skills/
python3 -m pip install -r requirements.txt
bash scripts/setup_env.sh --check        # report missing tools/packages
bash scripts/setup_env.sh --install      # optional: install missing apt/pip deps
```

Mininet, Open vSwitch and `tcpdump` are required to run emulated attacks. GitHub
Actions can run unit tests only; run Mininet tests locally with `sudo`.

## Dataset (CICIDS2017 — never commit)

`data/` is gitignored. Do not stage or commit CICIDS2017 CSV or parquet files.

- **Shared cleaned splits (fastest):** copy `train.parquet`, `val.parquet`,
  `heldout_test.parquet` and `dataset_summary.json` into `data/`.
- **From the original CSVs:** download `MachineLearningCSV.zip` after registering at
  `https://www.unb.ca/cic/datasets/ids-2017.html`, then run
  `python3 scripts/download_dataset.py --input /path/to/MachineLearningCSV.zip`.

The loader (`src/dataset/loader.py`) enforces the 76-feature order, normalises
web-attack labels, excludes `source_file` from features and protects
`heldout_test.parquet` from tuning. See `docs/knowledge/dataset.md`.

## Tests

```bash
python3 -m pytest -m "not mininet"                  # unit tests, run anywhere
sudo $(which python) -m pytest -m mininet           # Mininet/OVS tests, local only
openspec validate --all                             # spec gate
```

Both `pytest` and `openspec validate --all` must pass before a PR.

## Where to read

- `AGENTS.md` — hard rules, capability map, per-task loop
- `openspec/specs/` — nine durable capability specs (57 requirements)
- `openspec/changes/` — active and archived changes
- `docs/knowledge/` — condensed SRS, SDD, Phase I report, IEEE paper, feature catalogue, workplan and dataset notes
- `config/project.yaml` — resolved weights, thresholds and latency budgets

Dataset citation: Sharafaldin, Lashkari & Ghorbani, "Toward Generating a New
Intrusion Detection Dataset and Intrusion Traffic Characterization", ICISSP 2018.
