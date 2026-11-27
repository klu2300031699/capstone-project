"""
Format Checker — detects format inconsistencies within columns.
Identifies the dominant pattern and flags deviating values.
"""

import pandas as pd
import numpy as np
import re
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config
from utils.text_normalizer import extract_pattern


def detect_format_inconsistencies(df: pd.DataFrame, semantic_types: dict) -> list[dict]:
    """
    Detect format inconsistencies across all string/object columns.
    For each column, identifies the dominant format pattern and flags
    values that deviate from it.
    """
    results = []

    for col in df.columns:
        if df[col].dtype != "object":
            continue

        non_null = df[col].dropna()
        if len(non_null) == 0:
            continue

        sem_type = semantic_types.get(col, "unknown")

        # Check against known format patterns
        known_format_result = _check_known_formats(non_null, col)
        if known_format_result:
            results.append(known_format_result)
            continue

        # Pattern-based analysis
        sample_size = min(len(non_null), config.SAMPLE_SIZE_FOR_PATTERNS)
        sample = non_null.sample(n=sample_size, random_state=42) if len(non_null) > sample_size else non_null

        patterns = sample.apply(extract_pattern)
        pattern_counts = patterns.value_counts()

        if len(pattern_counts) <= 1:
            continue  # Uniform pattern, no inconsistency

        # Identify dominant pattern
        dominant_pattern = pattern_counts.index[0]
        dominant_count = pattern_counts.iloc[0]
        dominant_pct = dominant_count / len(sample)

        if dominant_pct < config.DOMINANT_PATTERN_THRESHOLD:
            # No clear dominant pattern — mixed formats
            results.append({
                "column": col,
                "issue_subtype": "mixed_formats",
                "dominant_pattern": dominant_pattern,
                "dominant_pct": round(dominant_pct * 100, 2),
                "pattern_count": len(pattern_counts),
                "top_patterns": {str(k): int(v) for k, v in pattern_counts.head(5).items()},
                "inconsistent_count": int(len(sample) - dominant_count),
                "inconsistent_pct": round((1 - dominant_pct) * 100, 2),
                "sample_inconsistent_values": _get_inconsistent_values(
                    non_null, patterns, dominant_pattern, max_samples=10
                ),
            })
        elif dominant_pct < 1.0:
            # Clear dominant pattern with some deviations
            inconsistent_mask = patterns != dominant_pattern
            inconsistent_count = int(inconsistent_mask.sum())
            inconsistent_pct = round(inconsistent_count / len(sample) * 100, 2)

            if inconsistent_count > 0:
                results.append({
                    "column": col,
                    "issue_subtype": "format_deviation",
                    "dominant_pattern": dominant_pattern,
                    "dominant_pct": round(dominant_pct * 100, 2),
                    "pattern_count": len(pattern_counts),
                    "top_patterns": {str(k): int(v) for k, v in pattern_counts.head(5).items()},
                    "inconsistent_count": inconsistent_count,
                    "inconsistent_pct": inconsistent_pct,
                    "sample_inconsistent_values": _get_inconsistent_values(
                        non_null, patterns, dominant_pattern, max_samples=10
                    ),
                })

    return results


def _check_known_formats(series: pd.Series, col_name: str) -> dict | None:
    """
    Check if the column matches a known format pattern (email, phone, date, etc.)
    and flag values that deviate.
    """
    col_lower = col_name.lower()

    # Heuristic: guess which format to check based on column name
    format_to_check = None
    if any(kw in col_lower for kw in ["email", "e-mail", "e_mail"]):
        format_to_check = "email"
    elif any(kw in col_lower for kw in ["phone", "tel", "mobile", "cell"]):
        format_to_check = "phone_us"
    elif any(kw in col_lower for kw in ["url", "website", "link"]):
        format_to_check = "url"
    elif any(kw in col_lower for kw in ["zip", "postal"]):
        format_to_check = "zip_us"
    elif any(kw in col_lower for kw in ["ip", "ip_address"]):
        format_to_check = "ip_address"

    if format_to_check is None:
        return None

    pattern = config.FORMAT_PATTERNS.get(format_to_check)
    if pattern is None:
        return None

    matches = series.apply(lambda x: bool(re.match(pattern, str(x).strip())))
    match_count = int(matches.sum())
    non_match_count = len(series) - match_count
    non_match_pct = round(non_match_count / len(series) * 100, 2)

    if non_match_count == 0:
        return None  # All values match

    non_match_values = series[~matches].head(10).tolist()

    return {
        "column": col_name,
        "issue_subtype": "known_format_violation",
        "expected_format": format_to_check,
        "format_pattern": pattern,
        "matching_count": match_count,
        "matching_pct": round(match_count / len(series) * 100, 2),
        "inconsistent_count": non_match_count,
        "inconsistent_pct": non_match_pct,
        "sample_inconsistent_values": non_match_values,
        "dominant_pattern": format_to_check,
        "dominant_pct": round(match_count / len(series) * 100, 2),
    }


def _get_inconsistent_values(
    series: pd.Series,
    patterns: pd.Series,
    dominant_pattern: str,
    max_samples: int = 10,
) -> list:
    """Get sample values that deviate from the dominant pattern."""
    try:
        inconsistent_idx = patterns[patterns != dominant_pattern].index
        return series.loc[inconsistent_idx].head(max_samples).tolist()
    except Exception:
        return []


def get_format_issues(format_results: list[dict], total_rows: int) -> list[dict]:
    """
    Convert format inconsistency results into standardized issue records.
    """
    issues = []
    for result in format_results:
        affected_pct = result.get("inconsistent_pct", 0)
        issues.append({
            "issue_type": "format_inconsistency",
            "column": result["column"],
            "affected_count": result.get("inconsistent_count", 0),
            "affected_pct": affected_pct,
            "severity_label": "High" if affected_pct > 20 else ("Medium" if affected_pct > 5 else "Low"),
            "description": (
                f"{result.get('inconsistent_count', 0):,} values deviate from dominant format "
                f"'{result.get('dominant_pattern', 'N/A')}' ({result.get('dominant_pct', 0):.1f}% dominant)"
            ),
            "affected_rows": [],
            "details": result,
        })
    return issues
