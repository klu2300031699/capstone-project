"""
Missing Value Analyzer — detects and characterizes missing data patterns.
Analyzes missingness at column, row, and cross-column levels.
"""

import pandas as pd
import numpy as np


def analyze_missing_values(df: pd.DataFrame) -> dict:
    """
    Comprehensive missing value analysis.
    Returns a dict with column-level and row-level missingness details.
    """
    total_rows = len(df)
    total_cols = len(df.columns)
    total_cells = total_rows * total_cols

    # Column-level analysis
    col_missing = df.isnull().sum()
    col_missing_pct = (col_missing / total_rows * 100).round(2)
    columns_with_missing = col_missing[col_missing > 0]

    column_details = []
    for col in columns_with_missing.index:
        missing_count = int(columns_with_missing[col])
        missing_pct = float(col_missing_pct[col])

        # Get indices of missing rows
        missing_indices = df[df[col].isnull()].index.tolist()

        column_details.append({
            "column": col,
            "missing_count": missing_count,
            "missing_pct": missing_pct,
            "affected_rows": missing_indices[:100],  # Cap at 100 for display
            "severity": _classify_missing_severity(missing_pct),
        })

    # Row-level analysis
    row_missing = df.isnull().sum(axis=1)
    rows_with_any_missing = int((row_missing > 0).sum())
    rows_all_missing = int((row_missing == total_cols).sum())

    # Row missingness distribution
    row_missing_dist = row_missing.value_counts().sort_index().to_dict()

    # Cross-column missingness correlation
    if len(columns_with_missing) >= 2:
        missing_matrix = df[columns_with_missing.index].isnull().astype(int)
        missing_corr = missing_matrix.corr().round(3)
        # Find highly correlated pairs
        correlated_pairs = []
        for i, c1 in enumerate(missing_corr.columns):
            for j, c2 in enumerate(missing_corr.columns):
                if i < j and abs(missing_corr.loc[c1, c2]) > 0.5:
                    correlated_pairs.append({
                        "column_1": c1,
                        "column_2": c2,
                        "correlation": float(missing_corr.loc[c1, c2]),
                    })
    else:
        missing_corr = None
        correlated_pairs = []

    return {
        "summary": {
            "total_missing_cells": int(df.isnull().sum().sum()),
            "total_cells": total_cells,
            "overall_missing_pct": round(df.isnull().sum().sum() / total_cells * 100, 2) if total_cells > 0 else 0,
            "columns_with_missing": len(columns_with_missing),
            "columns_complete": total_cols - len(columns_with_missing),
            "rows_with_any_missing": rows_with_any_missing,
            "rows_all_complete": total_rows - rows_with_any_missing,
            "rows_all_missing": rows_all_missing,
        },
        "column_details": sorted(column_details, key=lambda x: x["missing_pct"], reverse=True),
        "row_missing_distribution": row_missing_dist,
        "correlated_pairs": correlated_pairs,
        "missing_correlation_matrix": missing_corr,
    }


def _classify_missing_severity(pct: float) -> str:
    """Classify missingness severity based on percentage."""
    if pct >= 50:
        return "Critical"
    elif pct >= 20:
        return "High"
    elif pct >= 5:
        return "Moderate"
    elif pct > 0:
        return "Low"
    return "None"


def get_missing_issues(missing_analysis: dict) -> list[dict]:
    """
    Convert missing value analysis into standardized issue records
    for the impact scoring pipeline.
    """
    issues = []
    for col_detail in missing_analysis["column_details"]:
        issues.append({
            "issue_type": "missing_values",
            "column": col_detail["column"],
            "affected_count": col_detail["missing_count"],
            "affected_pct": col_detail["missing_pct"],
            "severity_label": col_detail["severity"],
            "description": f"{col_detail['missing_count']:,} missing values ({col_detail['missing_pct']:.1f}%)",
            "affected_rows": col_detail["affected_rows"],
        })
    return issues
