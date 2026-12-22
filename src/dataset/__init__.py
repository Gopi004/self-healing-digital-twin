"""CICIDS2017 dataset loading with a strict, held-out-safe contract."""

from .loader import (
    FEATURE_COLUMNS,
    HELD_OUT_SPLIT,
    LABEL_COLUMN,
    SOURCE_COLUMN,
    SPLIT_FILES,
    assert_split_allowed,
    class_weights,
    load_split,
    normalise_label,
)

__all__ = [
    "FEATURE_COLUMNS",
    "HELD_OUT_SPLIT",
    "LABEL_COLUMN",
    "SOURCE_COLUMN",
    "SPLIT_FILES",
    "assert_split_allowed",
    "class_weights",
    "load_split",
    "normalise_label",
]
