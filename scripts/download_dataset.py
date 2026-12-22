#!/usr/bin/env python3
"""Prepare CICIDS2017 parquet splits for teammates without the shared cleaned copy.

The official UNB/CIC download requires registration:
  https://www.unb.ca/cic/datasets/ids-2017.html  (links to cicresearch.ca form)
Download MachineLearningCSV.zip there, then run:
  python3 scripts/download_dataset.py --input /path/to/MachineLearningCSV.zip

Citation (required): Iman Sharafaldin, Arash Habibi Lashkari, Ali A. Ghorbani,
"Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic
Characterization", 4th International Conference on Information Systems Security
and Privacy (ICISSP), Portugal, January 2018.
"""

import argparse
import json
import sys
import zipfile
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.dataset.loader import FEATURE_COLUMNS, LABEL_COLUMN, SOURCE_COLUMN, SPLIT_FILES

DROPPED_COLUMNS = ["Destination Port", "Fwd Header Length.1"]
CITATION = (
    "Iman Sharafaldin, Arash Habibi Lashkari, and Ali A. Ghorbani, "
    '"Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic '
    'Characterization", ICISSP, Portugal, January 2018.'
)


def clean_frame(df: pd.DataFrame, source_name: str) -> pd.DataFrame:
    """Trim headers, drop unused columns, handle NaN/inf, deduplicate, tag provenance."""
    df = df.copy()
    df.columns = [str(col).strip() for col in df.columns]
    df = df.drop(columns=[c for c in [*DROPPED_COLUMNS, SOURCE_COLUMN] if c in df.columns])
    if LABEL_COLUMN not in df.columns:
        raise ValueError(f"Missing {LABEL_COLUMN} column in {source_name}")
    df[LABEL_COLUMN] = df[LABEL_COLUMN].astype(str).str.strip()

    features = [c for c in df.columns if c != LABEL_COLUMN]
    numeric = df[features].apply(pd.to_numeric, errors="coerce")
    numeric = numeric.replace([np.inf, -np.inf], np.nan)
    valid = numeric.notna().all(axis=1)
    df = pd.concat([numeric.loc[valid], df.loc[valid, [LABEL_COLUMN]]], axis=1)
    df = df.drop_duplicates()
    df[SOURCE_COLUMN] = source_name
    return df


def read_input(path: Path) -> List[pd.DataFrame]:
    """Read the 8 MachineLearningCSV files from a zip archive or CSV directory."""
    if path.is_dir():
        csv_paths = sorted(path.rglob("*.csv"))
    elif path.suffix.lower() == ".zip" and zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as zf:
            names = [n for n in zf.namelist() if n.lower().endswith(".csv")]
            return [
                clean_frame(pd.read_csv(zf.open(n), encoding="utf-8", errors="replace"), Path(n).name)
                for n in sorted(names)
            ]
    else:
        raise ValueError(f"Expected a MachineLearningCSV.zip or CSV directory, got {path}")

    if not csv_paths:
        raise ValueError(f"No CSV files found under {path}")
    return [clean_frame(pd.read_csv(p, encoding="utf-8", errors="replace"), p.name) for p in csv_paths]


def clean_and_split(
    frames: Sequence[pd.DataFrame],
    seed: int = 42,
) -> Tuple[Dict[str, pd.DataFrame], dict]:
    """Merge cleaned frames and create stratified 64/16/20 train/val/heldout splits."""
    merged = pd.concat(frames, ignore_index=True)
    expected = set(FEATURE_COLUMNS) | {LABEL_COLUMN, SOURCE_COLUMN}
    if set(merged.columns) != expected:
        raise ValueError(f"Unexpected columns: missing={sorted(expected - set(merged.columns))}, "
                         f"extra={sorted(set(merged.columns) - expected)}")

    # 80% dev (train+val) / 20% held-out, then 80% train / 20% val, both stratified.
    dev, heldout = train_test_split(
        merged, test_size=0.20, random_state=seed, stratify=merged[LABEL_COLUMN]
    )
    train, val = train_test_split(
        dev, test_size=0.20, random_state=seed, stratify=dev[LABEL_COLUMN]
    )
    splits = {"train": train, "val": val, "heldout_test": heldout}
    summary = {
        "seed": seed,
        "source_files": sorted(merged[SOURCE_COLUMN].unique().tolist()),
        "dropped_columns": DROPPED_COLUMNS,
        "feature_count": len(FEATURE_COLUMNS),
        "feature_columns": list(FEATURE_COLUMNS),
        "splits": {f"{name}_rows": len(df) for name, df in splits.items()},
        "label_counts_cleaned": {
            k: int(v) for k, v in merged[LABEL_COLUMN].value_counts().items()
        },
    }
    return splits, summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path,
                        help="Path to MachineLearningCSV.zip or a directory of CICIDS2017 CSVs")
    parser.add_argument("--output", default=Path("data"), type=Path,
                        help="Gitignored output directory (default: data/)")
    parser.add_argument("--seed", default=42, type=int, help="Split seed (default: 42)")
    args = parser.parse_args()

    print(f"Citation: {CITATION}")
    frames = read_input(args.input)
    splits, summary = clean_and_split(frames, seed=args.seed)

    args.output.mkdir(parents=True, exist_ok=True)
    for split_name, df in splits.items():
        target = args.output / SPLIT_FILES[split_name]
        df.to_parquet(target, index=False)
        print(f"Wrote {target} ({len(df)} rows)")
    (args.output / "dataset_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    print("Wrote data/dataset_summary.json. data/ is gitignored — never commit these files.")


if __name__ == "__main__":
    main()
