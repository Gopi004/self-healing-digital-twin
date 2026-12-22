# CICIDS2017 dataset — schema and handling

Source: team-cleaned split of CICIDS2017, recorded in `data/dataset_summary.json` (seed 42). Original dataset: Iman Sharafaldin, Arash Habibi Lashkari, Ali A. Ghorbani, "Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization", ICISSP 2018. Official page: `https://www.unb.ca/cic/datasets/ids-2017.html` (download requires registration at `https://cicresearch.ca/CICDataset/CIC-IDS-2017/`).

`data/` is gitignored. Never commit CICIDS2017 CSV or parquet files; teammates either receive the cleaned splits or run `python3 scripts/download_dataset.py --input <MachineLearningCSV.zip or CSV directory>`.

## Files and splits

| File | Rows | Role |
|---|---|---|
| `data/train.parquet` | 1,429,224 | Training; only split used to derive class weights |
| `data/val.parquet` | 357,307 | Validation / tuning |
| `data/heldout_test.parquet` | 446,633 | **Held-out**: never used for tuning, feature selection, scaling or class weights; final evaluation only |
| `data/dataset_summary.json` | — | Seed, dropped columns, feature list, split sizes, label counts |

Splits are stratified: all 15 classes appear in the same proportions in each split.

## Schema (78 columns, identical in all three files)

- **76 numeric features** (`int64` or `double`), listed in `feature_columns` in `dataset_summary.json`. Dropped from the original CSVs: `Destination Port`, `Fwd Header Length.1`.
- `Label` (`string`): 15 multi-class labels, preserved rather than collapsed to benign vs attack.
- `source_file` (`string`): provenance of each row (one of the eight original `MachineLearningCSV` files). Excluded from model features.

No nulls, NaNs or infinities exist in any numeric column in the three files (MUST cleaning items complete).

## Label counts (cleaned, all splits combined)

`BENIGN` 1,896,672 · `DoS Hulk` 172,846 · `DDoS` 128,014 · `DoS GoldenEye` 10,286 · `FTP-Patator` 5,931 · `DoS slowloris` 5,385 · `DoS Slowhttptest` 5,228 · `SSH-Patator` 3,219 · `PortScan` 1,956 · `Web Attack Brute Force` 1,470 · `Bot` 1,437 · `Web Attack XSS` 652 · `Infiltration` 36 · `Web Attack Sql Injection` 21 · `Heartbleed` 11.

## Known issues and loader rules

- **Encoding:** three labels contain U+FFFD (`\ufffd`) where an en-dash was lost (`Web Attack � Brute Force`, `Web Attack � XSS`, `Web Attack � Sql Injection`). `src/dataset/loader.py` replaces `\ufffd` with `-` consistently for dataset labels and live alerts.
- **Priority status:** §5.1 MUST items are done. SHOULD items (log-transform for skewed features, scaling/feature selection, class weights, dataset-limits documentation) follow after MUST work; class weights are implemented in the loader as required by the `dataset-pipeline` and `detection` specs.
- **Tuning boundary:** `assert_split_allowed()` rejects `heldout_test` for any tuning helper.
