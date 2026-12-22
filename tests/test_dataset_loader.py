"""Tests for the CICIDS2017 loader and fallback downloader cleaning/splitting."""

import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.dataset import (
    FEATURE_COLUMNS,
    LABEL_COLUMN,
    SOURCE_COLUMN,
    SPLIT_FILES,
    assert_split_allowed,
    class_weights,
    load_split,
    normalise_label,
)

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
LABELS = ["BENIGN", "DoS Hulk", "Web Attack \ufffd XSS"]


def _frame(n_per_class=10, *, include_source=True, columns=None):
    """Build a small parquet-shaped frame with the canonical 78 columns."""
    labels = [label for label in LABELS for _ in range(n_per_class)]
    n = len(labels)
    data = {col: np.arange(n, dtype=np.float64) + i for i, col in enumerate(FEATURE_COLUMNS)}
    data[LABEL_COLUMN] = labels
    if include_source:
        data[SOURCE_COLUMN] = ["sample.csv"] * n
    df = pd.DataFrame(data)
    return df if columns is None else df[columns]


def _write_splits(tmp_path):
    for split, filename in SPLIT_FILES.items():
        _frame().to_parquet(tmp_path / filename, index=False)


@pytest.fixture
def split_dir(tmp_path):
    _write_splits(tmp_path)
    return tmp_path


def test_normalise_label():
    assert normalise_label("Web Attack \ufffd XSS") == "Web Attack - XSS"
    assert normalise_label("  BENIGN ") == "BENIGN"


def test_load_split_returns_ordered_features_and_clean_labels(split_dir):
    X, y = load_split("train", data_dir=split_dir)
    assert list(X.columns) == list(FEATURE_COLUMNS)
    assert SOURCE_COLUMN not in X.columns
    assert LABEL_COLUMN not in X.columns
    assert len(X) == len(y) == 30
    assert "Web Attack - XSS" in set(y)
    assert "\ufffd" not in " ".join(y)


def test_schema_and_finite_validation(tmp_path):
    _frame(columns=list(FEATURE_COLUMNS) + [LABEL_COLUMN]).to_parquet(
        tmp_path / SPLIT_FILES["train"], index=False
    )
    with pytest.raises(ValueError, match="Unexpected schema"):
        load_split("train", data_dir=tmp_path)

    bad = _frame()
    bad.iloc[0, 0] = np.inf
    bad.to_parquet(tmp_path / SPLIT_FILES["train"], index=False)
    with pytest.raises(ValueError, match="Non-finite"):
        load_split("train", data_dir=tmp_path)


def test_heldout_guard(split_dir):
    with pytest.raises(ValueError, match="heldout_test"):
        assert_split_allowed("heldout_test")
    with pytest.raises(ValueError, match="heldout_test"):
        load_split("heldout_test", data_dir=split_dir)
    _, y = load_split("heldout_test", data_dir=split_dir, allow_heldout=True)
    with pytest.raises(ValueError, match="heldout_test"):
        class_weights(y, split="heldout_test")
    with pytest.raises(ValueError, match="Unknown split"):
        assert_split_allowed("test")


def test_class_weights_balanced_from_given_split_only(tmp_path):
    imbalanced = pd.concat(
        [
            _frame(n_per_class=20).query("Label == 'BENIGN'"),
            _frame(n_per_class=5).query("Label != 'BENIGN'"),
        ],
        ignore_index=True,
    )
    imbalanced.to_parquet(tmp_path / SPLIT_FILES["train"], index=False)
    _, y = load_split("train", data_dir=tmp_path)
    weights = class_weights(y, split="train")
    assert len(weights) == 3
    assert weights["BENIGN"] == pytest.approx(0.5)
    assert weights["Web Attack - XSS"] == pytest.approx(2.0)
    assert weights["BENIGN"] < weights["Web Attack - XSS"]


def test_real_dataset_matches_summary_when_present():
    summary_path = DATA_DIR / "dataset_summary.json"
    if not summary_path.is_file():
        pytest.skip("Cleaned dataset not present in data/")
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    assert len(FEATURE_COLUMNS) == summary["feature_count"] == 76
    for split, filename in SPLIT_FILES.items():
        if not (DATA_DIR / filename).is_file():
            pytest.skip(f"{filename} not present in data/")
        X, y = load_split(split, allow_heldout=True)
        assert len(X) == summary["splits"][f"{split}_rows"]
        assert y.nunique() == 15
        assert "Web Attack - Brute Force" in set(y)


def _load_downloader():
    spec = importlib.util.spec_from_file_location(
        "download_dataset", ROOT / "scripts" / "download_dataset.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_downloader_cleaning_and_stratified_split(tmp_path):
    dl = _load_downloader()
    raw = _frame(n_per_class=30)
    # Reintroduce the two dropped columns and dirty values.
    raw["Destination Port"] = 80
    raw["Fwd Header Length.1"] = 0
    raw[FEATURE_COLUMNS[0]] = raw[FEATURE_COLUMNS[0]].astype(object)
    raw.loc[0, FEATURE_COLUMNS[0]] = np.inf
    raw.loc[1, FEATURE_COLUMNS[1]] = np.nan
    raw = pd.concat([raw, raw.iloc[[2]]], ignore_index=True)  # duplicate row

    cleaned = dl.clean_frame(raw, "synthetic.csv")
    assert SOURCE_COLUMN in cleaned.columns
    assert len(cleaned) == 88  # 90 + 1 duplicate - inf row - nan row - 1 duplicate
    splits, summary = dl.clean_and_split([cleaned], seed=42)
    assert set(splits) == set(SPLIT_FILES)
    assert sum(summary["splits"].values()) == len(cleaned)
    assert summary["feature_count"] == 76
    assert all(set(df[LABEL_COLUMN]) == set(LABELS) for df in splits.values())
