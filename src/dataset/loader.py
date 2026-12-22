"""Load the cleaned CICIDS2017 parquet splits with a strict feature/label contract.

Source of truth: docs/knowledge/dataset.md and openspec/specs/dataset-pipeline/spec.md.
The held-out test split is protected from tuning helpers by assert_split_allowed().
"""

from pathlib import Path
from typing import Dict, Optional, Tuple

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
LABEL_COLUMN = "Label"
SOURCE_COLUMN = "source_file"
HELD_OUT_SPLIT = "heldout_test"
SPLIT_FILES = {
    "train": "train.parquet",
    "val": "val.parquet",
    HELD_OUT_SPLIT: "heldout_test.parquet",
}

# Exact 76-feature order from data/dataset_summary.json (matches live feature builder).
FEATURE_COLUMNS = (
    'Flow Duration',
    'Total Fwd Packets',
    'Total Backward Packets',
    'Total Length of Fwd Packets',
    'Total Length of Bwd Packets',
    'Fwd Packet Length Max',
    'Fwd Packet Length Min',
    'Fwd Packet Length Mean',
    'Fwd Packet Length Std',
    'Bwd Packet Length Max',
    'Bwd Packet Length Min',
    'Bwd Packet Length Mean',
    'Bwd Packet Length Std',
    'Flow Bytes/s',
    'Flow Packets/s',
    'Flow IAT Mean',
    'Flow IAT Std',
    'Flow IAT Max',
    'Flow IAT Min',
    'Fwd IAT Total',
    'Fwd IAT Mean',
    'Fwd IAT Std',
    'Fwd IAT Max',
    'Fwd IAT Min',
    'Bwd IAT Total',
    'Bwd IAT Mean',
    'Bwd IAT Std',
    'Bwd IAT Max',
    'Bwd IAT Min',
    'Fwd PSH Flags',
    'Bwd PSH Flags',
    'Fwd URG Flags',
    'Bwd URG Flags',
    'Fwd Header Length',
    'Bwd Header Length',
    'Fwd Packets/s',
    'Bwd Packets/s',
    'Min Packet Length',
    'Max Packet Length',
    'Packet Length Mean',
    'Packet Length Std',
    'Packet Length Variance',
    'FIN Flag Count',
    'SYN Flag Count',
    'RST Flag Count',
    'PSH Flag Count',
    'ACK Flag Count',
    'URG Flag Count',
    'CWE Flag Count',
    'ECE Flag Count',
    'Down/Up Ratio',
    'Average Packet Size',
    'Avg Fwd Segment Size',
    'Avg Bwd Segment Size',
    'Fwd Avg Bytes/Bulk',
    'Fwd Avg Packets/Bulk',
    'Fwd Avg Bulk Rate',
    'Bwd Avg Bytes/Bulk',
    'Bwd Avg Packets/Bulk',
    'Bwd Avg Bulk Rate',
    'Subflow Fwd Packets',
    'Subflow Fwd Bytes',
    'Subflow Bwd Packets',
    'Subflow Bwd Bytes',
    'Init_Win_bytes_forward',
    'Init_Win_bytes_backward',
    'act_data_pkt_fwd',
    'min_seg_size_forward',
    'Active Mean',
    'Active Std',
    'Active Max',
    'Active Min',
    'Idle Mean',
    'Idle Std',
    'Idle Max',
    'Idle Min',
)
EXPECTED_COLUMNS = set(FEATURE_COLUMNS) | {LABEL_COLUMN, SOURCE_COLUMN}


def normalise_label(label: str) -> str:
    """Replace the lost en-dash (U+FFFD) in web-attack labels and trim whitespace."""
    return str(label).replace("\ufffd", "-").strip()


def assert_split_allowed(split: str, *, allow_heldout: bool = False) -> None:
    """Reject the held-out test split for any preprocessing or tuning step."""
    if split not in SPLIT_FILES:
        raise ValueError(f"Unknown split {split!r}; expected one of {tuple(SPLIT_FILES)}")
    if split == HELD_OUT_SPLIT and not allow_heldout:
        raise ValueError(
            "heldout_test is reserved for final evaluation and must not be used for tuning"
        )


def load_split(
    split: str,
    data_dir: Optional[Path] = None,
    *,
    allow_heldout: bool = False,
) -> Tuple[pd.DataFrame, pd.Series]:
    """Return (X, y) for one split, with canonical feature order and clean labels.

    `source_file` is kept in the parquet for provenance but excluded from X.
    """
    assert_split_allowed(split, allow_heldout=allow_heldout)
    path = Path(data_dir or DATA_DIR) / SPLIT_FILES[split]
    if not path.is_file():
        raise FileNotFoundError(
            f"Dataset split not found at {path}; copy the cleaned parquet splits "
            "into data/ or run scripts/download_dataset.py"
        )

    df = pd.read_parquet(path)
    columns = set(df.columns)
    missing = EXPECTED_COLUMNS - columns
    extra = columns - EXPECTED_COLUMNS
    if missing or extra:
        raise ValueError(
            f"Unexpected schema in {path.name}: missing={sorted(missing)}, extra={sorted(extra)}"
        )

    X = df[list(FEATURE_COLUMNS)]
    numeric = X.to_numpy(dtype=np.float64, copy=False)
    if not np.isfinite(numeric).all():
        raise ValueError(f"Non-finite feature values found in {path.name}")

    y = df[LABEL_COLUMN].map(normalise_label)
    return X.reset_index(drop=True), y.reset_index(drop=True)


def class_weights(y: pd.Series, *, split: Optional[str] = None) -> Dict[str, float]:
    """Balanced class weights from the given labels only (never from held-out data)."""
    if split is not None:
        assert_split_allowed(split)
    counts = y.value_counts()
    n_samples = int(counts.sum())
    n_classes = len(counts)
    return {label: n_samples / (n_classes * int(count)) for label, count in counts.items()}
