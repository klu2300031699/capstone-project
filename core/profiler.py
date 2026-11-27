"""
Data Profiler — column-level profiling engine.
Generates comprehensive statistics for each column in the dataset.
"""

import pandas as pd
import numpy as np
from scipy import stats as scipy_stats
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config
from utils.text_normalizer import extract_pattern


def profile_column(series: pd.Series, col_name: str, semantic_type: str) -> dict:
    """
    Generate a comprehensive profile for a single column.
    Returns a dict with all profiling metrics.
    """
    total = len(series)
    missing = int(series.isna().sum())
    non_null = series.dropna()
    n_unique = int(series.nunique())

    profile = {
        "column": col_name,
        "semantic_type": semantic_type,
        "pandas_dtype": str(series.dtype),
        "total_count": total,
        "missing_count": missing,
        "missing_pct": round(missing / total * 100, 2) if total > 0 else 0,
        "completeness": round((total - missing) / total, 4) if total > 0 else 0,
        "unique_count": n_unique,
        "unique_pct": round(n_unique / total * 100, 2) if total > 0 else 0,
        "is_unique": n_unique == len(non_null) and len(non_null) > 0,
    }

    # Numeric statistics
    if semantic_type == "numeric" or pd.api.types.is_numeric_dtype(series):
        numeric = pd.to_numeric(non_null, errors="coerce").dropna()
        if len(numeric) > 0:
            profile.update({
                "mean": round(float(numeric.mean()), 4),
                "median": round(float(numeric.median()), 4),
                "std": round(float(numeric.std()), 4),
                "min": float(numeric.min()),
                "max": float(numeric.max()),
                "range": float(numeric.max() - numeric.min()),
                "q1": float(numeric.quantile(0.25)),
                "q3": float(numeric.quantile(0.75)),
                "iqr": float(numeric.quantile(0.75) - numeric.quantile(0.25)),
                "skewness": round(float(numeric.skew()), 4),
                "kurtosis": round(float(numeric.kurtosis()), 4),
                "zeros_count": int((numeric == 0).sum()),
                "negative_count": int((numeric < 0).sum()),
            })

    # Categorical statistics
    if semantic_type in ("categorical", "boolean"):
        value_counts = non_null.value_counts()
        top_n = value_counts.head(config.TOP_N_VALUES)
        profile.update({
            "top_values": top_n.to_dict(),
            "mode": str(value_counts.index[0]) if len(value_counts) > 0 else None,
            "mode_frequency": int(value_counts.iloc[0]) if len(value_counts) > 0 else 0,
            "mode_pct": round(value_counts.iloc[0] / total * 100, 2) if len(value_counts) > 0 and total > 0 else 0,
        })

    # Text / String statistics
    if semantic_type in ("text", "identifier", "categorical") and series.dtype == "object":
        str_lengths = non_null.astype(str).str.len()
        if len(str_lengths) > 0:
            profile.update({
                "avg_length": round(float(str_lengths.mean()), 1),
                "min_length": int(str_lengths.min()),
                "max_length": int(str_lengths.max()),
            })

    # Pattern analysis (sample-based for performance)
    if series.dtype == "object" and len(non_null) > 0:
        sample_size = min(len(non_null), config.SAMPLE_SIZE_FOR_PATTERNS)
        sample = non_null.sample(n=sample_size, random_state=42) if len(non_null) > sample_size else non_null
        patterns = sample.apply(extract_pattern)
        pattern_counts = patterns.value_counts()
        dominant_pattern = pattern_counts.index[0] if len(pattern_counts) > 0 else None
        dominant_pct = round(pattern_counts.iloc[0] / len(sample) * 100, 2) if len(pattern_counts) > 0 else 0

        profile.update({
            "dominant_pattern": dominant_pattern,
            "dominant_pattern_pct": dominant_pct,
            "pattern_count": len(pattern_counts),
            "top_patterns": pattern_counts.head(5).to_dict(),
        })

    return profile


def profile_dataset(df: pd.DataFrame, semantic_types: dict) -> list[dict]:
    """
    Profile all columns in the dataset.
    Returns a list of column profile dicts.
    """
    profiles = []
    for col in df.columns:
        sem_type = semantic_types.get(col, "unknown")
        profile = profile_column(df[col], col, sem_type)
        profiles.append(profile)
    return profiles


def get_dataset_summary(df: pd.DataFrame, profiles: list[dict]) -> dict:
    """Generate a high-level dataset summary."""
    total_cells = df.shape[0] * df.shape[1]
    missing_cells = df.isna().sum().sum()
    complete_rows = int((~df.isna().any(axis=1)).sum())

    return {
        "rows": df.shape[0],
        "columns": df.shape[1],
        "total_cells": total_cells,
        "missing_cells": int(missing_cells),
        "missing_pct": round(missing_cells / total_cells * 100, 2) if total_cells > 0 else 0,
        "complete_rows": complete_rows,
        "complete_rows_pct": round(complete_rows / df.shape[0] * 100, 2) if df.shape[0] > 0 else 0,
        "duplicate_rows": int(df.duplicated().sum()),
        "memory_mb": round(df.memory_usage(deep=True).sum() / (1024 * 1024), 2),
        "numeric_columns": sum(1 for p in profiles if p["semantic_type"] == "numeric"),
        "categorical_columns": sum(1 for p in profiles if p["semantic_type"] == "categorical"),
        "datetime_columns": sum(1 for p in profiles if p["semantic_type"] == "datetime"),
        "text_columns": sum(1 for p in profiles if p["semantic_type"] == "text"),
        "boolean_columns": sum(1 for p in profiles if p["semantic_type"] == "boolean"),
        "identifier_columns": sum(1 for p in profiles if p["semantic_type"] == "identifier"),
    }
