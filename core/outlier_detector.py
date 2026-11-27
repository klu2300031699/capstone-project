"""
Outlier Detector — identifies numerical outliers using IQR and Z-score methods.
Returns per-column and per-row outlier flags with detailed statistics.
"""

import pandas as pd
import numpy as np
from scipy import stats as scipy_stats
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config


def detect_outliers_iqr(series: pd.Series, multiplier: float = None) -> dict:
    """
    Detect outliers using the Interquartile Range (IQR) method.

    IQR = Q3 - Q1
    Lower fence = Q1 - multiplier × IQR
    Upper fence = Q3 + multiplier × IQR
    Outlier if value < lower_fence OR value > upper_fence

    This method is robust and non-parametric — works well for skewed data.
    """
    mult = multiplier or config.IQR_MULTIPLIER
    numeric = pd.to_numeric(series, errors="coerce").dropna()

    if len(numeric) < 4:
        return {"outlier_count": 0, "outlier_indices": [], "method": "IQR"}

    q1 = float(numeric.quantile(0.25))
    q3 = float(numeric.quantile(0.75))
    iqr = q3 - q1

    lower_fence = q1 - (mult * iqr)
    upper_fence = q3 + (mult * iqr)

    outlier_mask = (numeric < lower_fence) | (numeric > upper_fence)
    outlier_values = numeric[outlier_mask]

    return {
        "method": "IQR",
        "q1": round(q1, 4),
        "q3": round(q3, 4),
        "iqr": round(iqr, 4),
        "lower_fence": round(lower_fence, 4),
        "upper_fence": round(upper_fence, 4),
        "multiplier": mult,
        "outlier_count": int(outlier_mask.sum()),
        "outlier_pct": round(outlier_mask.sum() / len(numeric) * 100, 2),
        "outlier_indices": outlier_values.index.tolist()[:200],
        "outlier_values": outlier_values.head(20).tolist(),
        "lower_outlier_count": int((numeric < lower_fence).sum()),
        "upper_outlier_count": int((numeric > upper_fence).sum()),
    }


def detect_outliers_zscore(series: pd.Series, threshold: float = None) -> dict:
    """
    Detect outliers using the Z-score method.

    Z = (X - μ) / σ
    Outlier if |Z| > threshold (default: 3.0)

    This method is parametric — assumes data is approximately normal.
    Sensitive to extreme values in the mean/std calculation.
    """
    thresh = threshold or config.Z_SCORE_THRESHOLD
    numeric = pd.to_numeric(series, errors="coerce").dropna()

    if len(numeric) < 3:
        return {"outlier_count": 0, "outlier_indices": [], "method": "Z-Score"}

    mean = float(numeric.mean())
    std = float(numeric.std())

    if std == 0:
        return {
            "method": "Z-Score",
            "mean": round(mean, 4),
            "std": 0.0,
            "threshold": thresh,
            "outlier_count": 0,
            "outlier_pct": 0.0,
            "outlier_indices": [],
            "outlier_values": [],
        }

    z_scores = np.abs((numeric - mean) / std)
    outlier_mask = z_scores > thresh
    outlier_values = numeric[outlier_mask]

    return {
        "method": "Z-Score",
        "mean": round(mean, 4),
        "std": round(std, 4),
        "threshold": thresh,
        "outlier_count": int(outlier_mask.sum()),
        "outlier_pct": round(outlier_mask.sum() / len(numeric) * 100, 2),
        "outlier_indices": outlier_values.index.tolist()[:200],
        "outlier_values": outlier_values.head(20).tolist(),
        "max_z_score": round(float(z_scores.max()), 4),
        "z_scores_above_2": int((z_scores > 2).sum()),
        "z_scores_above_3": int((z_scores > 3).sum()),
    }


def detect_all_outliers(df: pd.DataFrame, semantic_types: dict) -> dict:
    """
    Run both IQR and Z-score outlier detection on all numeric columns.
    Returns comprehensive outlier analysis per column.
    """
    numeric_cols = [
        col for col, stype in semantic_types.items()
        if stype == "numeric" and col in df.columns
        and pd.api.types.is_numeric_dtype(df[col])
    ]

    # Also include columns that are numeric dtype but typed differently
    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]) and col not in numeric_cols:
            numeric_cols.append(col)

    column_results = {}
    all_iqr_outlier_indices = set()
    all_zscore_outlier_indices = set()

    for col in numeric_cols:
        iqr_result = detect_outliers_iqr(df[col])
        zscore_result = detect_outliers_zscore(df[col])

        all_iqr_outlier_indices.update(iqr_result["outlier_indices"])
        all_zscore_outlier_indices.update(zscore_result["outlier_indices"])

        column_results[col] = {
            "iqr": iqr_result,
            "zscore": zscore_result,
        }

    # Dataset-level summary
    total_iqr_outliers = sum(r["iqr"]["outlier_count"] for r in column_results.values())
    total_zscore_outliers = sum(r["zscore"]["outlier_count"] for r in column_results.values())

    return {
        "column_results": column_results,
        "numeric_columns_analyzed": numeric_cols,
        "summary": {
            "total_iqr_outliers": total_iqr_outliers,
            "total_zscore_outliers": total_zscore_outliers,
            "rows_with_iqr_outliers": len(all_iqr_outlier_indices),
            "rows_with_zscore_outliers": len(all_zscore_outlier_indices),
            "iqr_outlier_row_pct": round(len(all_iqr_outlier_indices) / len(df) * 100, 2) if len(df) > 0 else 0,
            "zscore_outlier_row_pct": round(len(all_zscore_outlier_indices) / len(df) * 100, 2) if len(df) > 0 else 0,
        },
    }


def get_outlier_issues(outlier_results: dict, total_rows: int) -> list[dict]:
    """
    Convert outlier detection results into standardized issue records.
    """
    issues = []

    for col, result in outlier_results["column_results"].items():
        # IQR outliers
        iqr = result["iqr"]
        if iqr["outlier_count"] > 0:
            issues.append({
                "issue_type": "outliers_iqr",
                "column": col,
                "affected_count": iqr["outlier_count"],
                "affected_pct": iqr["outlier_pct"],
                "severity_label": "High" if iqr["outlier_pct"] > 10 else ("Medium" if iqr["outlier_pct"] > 2 else "Low"),
                "description": (
                    f"{iqr['outlier_count']:,} IQR outliers ({iqr['outlier_pct']:.1f}%) — "
                    f"Fences: [{iqr['lower_fence']:.2f}, {iqr['upper_fence']:.2f}]"
                ),
                "affected_rows": iqr["outlier_indices"],
                "details": iqr,
            })

        # Z-Score outliers
        zscore = result["zscore"]
        if zscore["outlier_count"] > 0:
            issues.append({
                "issue_type": "outliers_zscore",
                "column": col,
                "affected_count": zscore["outlier_count"],
                "affected_pct": zscore["outlier_pct"],
                "severity_label": "High" if zscore["outlier_pct"] > 10 else ("Medium" if zscore["outlier_pct"] > 2 else "Low"),
                "description": (
                    f"{zscore['outlier_count']:,} Z-score outliers ({zscore['outlier_pct']:.1f}%) — "
                    f"|Z| > {zscore['threshold']}"
                ),
                "affected_rows": zscore["outlier_indices"],
                "details": zscore,
            })

    return issues
