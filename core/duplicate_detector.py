"""
Duplicate Detector — identifies exact and near-duplicate records.
Near-duplicates use blocking, field-level normalization, and weighted
multi-field similarity scoring.
"""

import pandas as pd
import numpy as np
from itertools import combinations
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config
from utils.text_normalizer import (
    normalize_text,
    compute_numeric_similarity,
    compute_date_similarity,
)

try:
    from rapidfuzz import fuzz
    RAPIDFUZZ_AVAILABLE = True
except ImportError:
    RAPIDFUZZ_AVAILABLE = False


def detect_exact_duplicates(df: pd.DataFrame) -> dict:
    """
    Detect exact duplicate rows.
    Returns summary and affected row indices.
    """
    dup_mask = df.duplicated(keep=False)
    dup_rows = df[dup_mask]
    n_duplicates = int(df.duplicated(keep="first").sum())

    # Group duplicates
    if n_duplicates > 0:
        dup_groups = dup_rows.groupby(list(df.columns)).apply(
            lambda x: x.index.tolist()
        ).reset_index(drop=True)

        # Limit groups for display
        sample_groups = dup_groups.head(50).tolist()
    else:
        sample_groups = []

    return {
        "total_duplicate_rows": n_duplicates,
        "total_rows_involved": int(dup_mask.sum()),
        "duplicate_pct": round(n_duplicates / len(df) * 100, 2) if len(df) > 0 else 0,
        "duplicate_groups": sample_groups,
        "affected_indices": dup_rows.index.tolist()[:500],
    }


def detect_near_duplicates(
    df: pd.DataFrame,
    semantic_types: dict,
    similarity_threshold: float = None,
    sample_size: int = None,
) -> dict:
    """
    Detect near-duplicate records using blocking and weighted
    multi-field similarity scoring.

    Algorithm:
    1. Normalize comparable fields
    2. Block records by shared attribute to reduce comparisons
    3. Compute field-level similarity for each candidate pair
    4. Aggregate into overall similarity score
    5. Classify as near-duplicate if score > threshold
    """
    if not RAPIDFUZZ_AVAILABLE:
        return {
            "error": "rapidfuzz library not installed. Install with: pip install rapidfuzz",
            "near_duplicate_pairs": [],
            "total_near_duplicates": 0,
        }

    threshold = similarity_threshold or config.SIMILARITY_THRESHOLD
    max_sample = sample_size or config.NEAR_DUP_SAMPLE_SIZE

    # Sample large datasets for performance
    if len(df) > max_sample:
        working_df = df.sample(n=max_sample, random_state=42).copy()
        sampled = True
    else:
        working_df = df.copy()
        sampled = False

    # Select comparable columns (exclude pure text/long text columns)
    comparable_cols = [
        col for col, stype in semantic_types.items()
        if stype in ("categorical", "identifier", "numeric", "datetime")
        and col in working_df.columns
    ]

    if len(comparable_cols) == 0:
        return {
            "near_duplicate_pairs": [],
            "total_near_duplicates": 0,
            "message": "No comparable columns found for near-duplicate detection",
        }

    # Step 1: Normalize text fields
    normalized_df = working_df.copy()
    string_cols = [c for c in comparable_cols if working_df[c].dtype == "object"]
    for col in string_cols:
        normalized_df[f"_norm_{col}"] = normalized_df[col].apply(normalize_text)

    # Step 2: Blocking — group by first few chars of a string column
    blocking_col = None
    for col in string_cols:
        if normalized_df[f"_norm_{col}"].notna().mean() > 0.8:
            blocking_col = col
            break

    if blocking_col:
        normalized_df["_block_key"] = normalized_df[f"_norm_{blocking_col}"].str[:config.BLOCKING_KEY_LENGTH]
        blocks = normalized_df.groupby("_block_key").groups
    else:
        # No blocking possible — use full pairwise (capped)
        blocks = {"all": normalized_df.index.tolist()}

    # Step 3 & 4: Compute similarities within each block
    near_dup_pairs = []
    total_comparisons = 0

    # Precompute numeric ranges for similarity
    numeric_cols = [c for c in comparable_cols if pd.api.types.is_numeric_dtype(working_df[c])]
    numeric_ranges = {}
    for col in numeric_cols:
        col_range = working_df[col].max() - working_df[col].min()
        numeric_ranges[col] = col_range if col_range > 0 else 1.0

    for block_key, indices in blocks.items():
        indices = list(indices)
        if len(indices) < 2:
            continue
        if len(indices) > 200:
            indices = indices[:200]  # Safety cap per block

        for i, j in combinations(range(len(indices)), 2):
            if total_comparisons >= config.MAX_PAIRS_TO_EVALUATE:
                break

            idx_i = indices[i]
            idx_j = indices[j]
            row_i = normalized_df.loc[idx_i]
            row_j = normalized_df.loc[idx_j]

            # Compute field-level similarities
            similarities = []
            weights = []

            for col in comparable_cols:
                stype = semantic_types.get(col, "unknown")

                if stype in ("categorical", "identifier") and col in string_cols:
                    val_i = row_i.get(f"_norm_{col}", "")
                    val_j = row_j.get(f"_norm_{col}", "")
                    if val_i and val_j:
                        sim = fuzz.token_sort_ratio(str(val_i), str(val_j)) / 100.0
                    else:
                        sim = 0.0
                    weight = 1.0

                elif stype == "numeric" and col in numeric_cols:
                    sim = compute_numeric_similarity(
                        row_i[col], row_j[col], numeric_ranges[col]
                    )
                    weight = 0.8

                elif stype == "datetime":
                    sim = compute_date_similarity(str(row_i[col]), str(row_j[col]))
                    weight = 0.6

                else:
                    continue

                similarities.append(sim * weight)
                weights.append(weight)

            if sum(weights) > 0:
                overall_sim = sum(similarities) / sum(weights)
            else:
                overall_sim = 0.0

            total_comparisons += 1

            # Step 5: Classify
            if overall_sim >= threshold:
                # Map back to original indices
                orig_idx_i = working_df.index.get_loc(idx_i) if idx_i in working_df.index else idx_i
                orig_idx_j = working_df.index.get_loc(idx_j) if idx_j in working_df.index else idx_j

                near_dup_pairs.append({
                    "row_index_1": int(idx_i),
                    "row_index_2": int(idx_j),
                    "similarity_score": round(overall_sim, 4),
                    "field_similarities": {
                        col: round(sim, 3)
                        for col, sim in zip(comparable_cols, similarities)
                    } if len(comparable_cols) == len(similarities) else {},
                })

        if total_comparisons >= config.MAX_PAIRS_TO_EVALUATE:
            break

    # Sort by similarity descending
    near_dup_pairs.sort(key=lambda x: x["similarity_score"], reverse=True)

    return {
        "near_duplicate_pairs": near_dup_pairs[:200],  # Cap results
        "total_near_duplicates": len(near_dup_pairs),
        "total_comparisons": total_comparisons,
        "sampled": sampled,
        "sample_size": len(working_df),
        "comparable_columns": comparable_cols,
        "blocking_column": blocking_col,
        "threshold_used": threshold,
    }


def get_duplicate_issues(exact_result: dict, near_dup_result: dict, total_rows: int) -> list[dict]:
    """
    Convert duplicate detection results into standardized issue records.
    """
    issues = []

    if exact_result["total_duplicate_rows"] > 0:
        issues.append({
            "issue_type": "exact_duplicates",
            "column": "(all columns)",
            "affected_count": exact_result["total_duplicate_rows"],
            "affected_pct": exact_result["duplicate_pct"],
            "severity_label": "High" if exact_result["duplicate_pct"] > 5 else "Medium",
            "description": f"{exact_result['total_duplicate_rows']:,} exact duplicate rows ({exact_result['duplicate_pct']:.1f}%)",
            "affected_rows": exact_result["affected_indices"],
        })

    if near_dup_result.get("total_near_duplicates", 0) > 0:
        n_near = near_dup_result["total_near_duplicates"]
        pct = round(n_near * 2 / total_rows * 100, 2)  # Each pair involves 2 rows
        issues.append({
            "issue_type": "near_duplicates",
            "column": ", ".join(near_dup_result.get("comparable_columns", [])),
            "affected_count": n_near,
            "affected_pct": pct,
            "severity_label": "Medium",
            "description": f"{n_near:,} near-duplicate pairs detected (threshold: {near_dup_result.get('threshold_used', 0.85)})",
            "affected_rows": [p["row_index_1"] for p in near_dup_result["near_duplicate_pairs"][:100]],
        })

    return issues
