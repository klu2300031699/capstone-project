"""
Type Checker — detects data type incompatibilities.
Identifies mixed-type columns and values that fail type coercion.
"""

import pandas as pd
import numpy as np
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config


def detect_type_incompatibilities(df: pd.DataFrame, semantic_types: dict) -> list[dict]:
    """
    Detect data type incompatibilities across columns.
    Checks for:
    - Mixed-type values in object columns (e.g., numbers mixed with strings)
    - Columns that should be numeric but contain non-numeric values
    - Columns that should be datetime but contain unparseable values
    """
    results = []

    for col in df.columns:
        sem_type = semantic_types.get(col, "unknown")
        series = df[col].dropna()

        if len(series) == 0:
            continue

        # Check for mixed types in object columns
        if df[col].dtype == "object":
            mixed_result = _detect_mixed_types(series, col, sem_type)
            if mixed_result:
                results.append(mixed_result)

        # Check numeric columns that might have been read as object
        if sem_type == "numeric" and df[col].dtype == "object":
            coercion_result = _detect_numeric_coercion_failures(series, col)
            if coercion_result:
                results.append(coercion_result)

        # Check datetime columns
        if sem_type == "datetime" and df[col].dtype == "object":
            datetime_result = _detect_datetime_parse_failures(series, col)
            if datetime_result:
                results.append(datetime_result)

    return results


def _detect_mixed_types(series: pd.Series, col_name: str, semantic_type: str) -> dict | None:
    """
    Detect mixed types within an object column.
    E.g., a column containing both numbers and strings.
    """
    type_counts = {}
    sample = series.head(min(len(series), 5000))

    for val in sample:
        val_str = str(val).strip()

        if val_str == "":
            val_type = "empty"
        elif _is_numeric_string(val_str):
            val_type = "numeric"
        elif _is_boolean_string(val_str):
            val_type = "boolean"
        elif _is_date_string(val_str):
            val_type = "datetime"
        else:
            val_type = "string"

        type_counts[val_type] = type_counts.get(val_type, 0) + 1

    # Filter out empty
    type_counts.pop("empty", None)

    if len(type_counts) <= 1:
        return None  # Uniform type

    # Determine dominant type
    dominant_type = max(type_counts, key=type_counts.get)
    dominant_count = type_counts[dominant_type]
    total = sum(type_counts.values())
    incompatible_count = total - dominant_count
    incompatible_pct = round(incompatible_count / total * 100, 2)

    # Get sample incompatible values
    sample_values = []
    for val in sample:
        val_str = str(val).strip()
        if val_str == "":
            continue
        inferred = _infer_type_of_value(val_str)
        if inferred != dominant_type:
            sample_values.append(val)
            if len(sample_values) >= 10:
                break

    return {
        "column": col_name,
        "issue_subtype": "mixed_types",
        "dominant_type": dominant_type,
        "type_distribution": type_counts,
        "incompatible_count": incompatible_count,
        "incompatible_pct": incompatible_pct,
        "sample_incompatible_values": sample_values,
    }


def _detect_numeric_coercion_failures(series: pd.Series, col_name: str) -> dict | None:
    """Detect values in a supposedly numeric column that can't be converted."""
    numeric = pd.to_numeric(series, errors="coerce")
    failed_mask = numeric.isna() & series.notna()
    failed_count = int(failed_mask.sum())

    if failed_count == 0:
        return None

    failed_values = series[failed_mask].head(10).tolist()

    return {
        "column": col_name,
        "issue_subtype": "numeric_coercion_failure",
        "dominant_type": "numeric",
        "incompatible_count": failed_count,
        "incompatible_pct": round(failed_count / len(series) * 100, 2),
        "sample_incompatible_values": failed_values,
        "type_distribution": {
            "numeric": int(len(series) - failed_count),
            "non_numeric": failed_count,
        },
    }


def _detect_datetime_parse_failures(series: pd.Series, col_name: str) -> dict | None:
    """Detect values in a datetime column that can't be parsed."""
    parsed = pd.to_datetime(series, errors="coerce", infer_datetime_format=True)
    failed_mask = parsed.isna() & series.notna()
    failed_count = int(failed_mask.sum())

    if failed_count == 0:
        return None

    failed_values = series[failed_mask].head(10).tolist()

    return {
        "column": col_name,
        "issue_subtype": "datetime_parse_failure",
        "dominant_type": "datetime",
        "incompatible_count": failed_count,
        "incompatible_pct": round(failed_count / len(series) * 100, 2),
        "sample_incompatible_values": failed_values,
        "type_distribution": {
            "datetime": int(len(series) - failed_count),
            "non_datetime": failed_count,
        },
    }


def _is_numeric_string(s: str) -> bool:
    """Check if a string represents a numeric value."""
    try:
        float(s.replace(",", "").replace("$", "").replace("€", "").replace("£", ""))
        return True
    except (ValueError, AttributeError):
        return False


def _is_boolean_string(s: str) -> bool:
    """Check if a string represents a boolean value."""
    return s.lower() in ("true", "false", "yes", "no", "y", "n", "1", "0")


def _is_date_string(s: str) -> bool:
    """Heuristic check if a string looks like a date."""
    try:
        pd.to_datetime(s)
        return True
    except Exception:
        return False


def _infer_type_of_value(val_str: str) -> str:
    """Infer the type of a single string value."""
    if _is_numeric_string(val_str):
        return "numeric"
    if _is_boolean_string(val_str):
        return "boolean"
    return "string"


def get_type_issues(type_results: list[dict], total_rows: int) -> list[dict]:
    """
    Convert type incompatibility results into standardized issue records.
    """
    issues = []
    for result in type_results:
        affected_pct = result.get("incompatible_pct", 0)
        issues.append({
            "issue_type": "type_incompatibility",
            "column": result["column"],
            "affected_count": result.get("incompatible_count", 0),
            "affected_pct": affected_pct,
            "severity_label": "High" if affected_pct > 10 else ("Medium" if affected_pct > 2 else "Low"),
            "description": (
                f"{result.get('incompatible_count', 0):,} values incompatible with "
                f"dominant type '{result.get('dominant_type', 'N/A')}' ({affected_pct:.1f}%)"
            ),
            "affected_rows": [],
            "details": result,
        })
    return issues
