"""
Impact Scorer — the core innovation of this capstone project.
Assigns analytical-impact scores based on:
  1. Proportion of affected records
  2. Column importance (role-based weights)
  3. Deviation severity from expected values

Issues are categorized as High, Medium, or Low priority
based on their potential analytical impact.
"""

import pandas as pd
import numpy as np
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config


def assign_column_roles(df: pd.DataFrame, semantic_types: dict, user_roles: dict = None) -> dict:
    """
    Assign analytical roles to columns.
    Uses user-provided roles if available, otherwise infers from column names and types.

    Returns: {column_name: role_string}
    """
    roles = {}

    for col in df.columns:
        # User-provided role takes priority
        if user_roles and col in user_roles:
            roles[col] = user_roles[col]
            continue

        col_lower = col.lower()
        sem_type = semantic_types.get(col, "unknown")

        # Heuristic role assignment based on column name patterns
        if any(kw in col_lower for kw in ["id", "key", "code", "index", "pk"]):
            roles[col] = "key_identifier"
        elif any(kw in col_lower for kw in ["target", "label", "outcome", "result", "response", "dependent"]):
            roles[col] = "target"
        elif any(kw in col_lower for kw in [
            "revenue", "sales", "price", "cost", "amount", "total", "profit",
            "income", "salary", "payment", "balance", "budget"
        ]):
            roles[col] = "business_critical"
        elif any(kw in col_lower for kw in [
            "age", "gender", "sex", "race", "ethnicity", "country", "state",
            "city", "region", "education", "occupation"
        ]):
            roles[col] = "demographic"
        elif any(kw in col_lower for kw in [
            "timestamp", "created", "updated", "date_added", "log", "modified"
        ]):
            roles[col] = "metadata"
        elif any(kw in col_lower for kw in [
            "note", "comment", "description", "remark", "text", "memo"
        ]):
            roles[col] = "auxiliary"
        elif sem_type == "identifier":
            roles[col] = "key_identifier"
        elif sem_type == "numeric":
            roles[col] = "feature"
        elif sem_type == "categorical":
            roles[col] = "feature"
        else:
            roles[col] = "unknown"

    return roles


def get_column_importance(role: str) -> float:
    """Get the importance weight for a given column role."""
    return config.COLUMN_ROLE_WEIGHTS.get(role, config.COLUMN_ROLE_WEIGHTS["unknown"])


def compute_deviation_severity(issue: dict, df: pd.DataFrame = None) -> float:
    """
    Compute deviation severity: how far the issue deviates from expected values.
    Returns a value between 0 and 1.

    Factors considered:
    - For missing values: missingness percentage
    - For outliers: how extreme the outlier values are
    - For format issues: proportion of non-conforming values
    - For type issues: proportion of incompatible values
    - For duplicates: proportion of duplicated records
    """
    issue_type = issue.get("issue_type", "")
    affected_pct = issue.get("affected_pct", 0)

    if issue_type == "missing_values":
        # Higher missingness = higher severity (scaled 0-1)
        return min(1.0, affected_pct / 100.0)

    elif issue_type in ("outliers_iqr", "outliers_zscore"):
        details = issue.get("details", {})
        if issue_type == "outliers_zscore":
            max_z = details.get("max_z_score", 3.0)
            # Normalize: Z=3 → 0.3, Z=10 → 1.0
            return min(1.0, max_z / 10.0)
        else:
            # IQR: use outlier percentage as severity proxy
            return min(1.0, affected_pct / 50.0)

    elif issue_type == "format_inconsistency":
        return min(1.0, affected_pct / 100.0)

    elif issue_type == "type_incompatibility":
        return min(1.0, affected_pct / 50.0)

    elif issue_type in ("exact_duplicates", "near_duplicates"):
        return min(1.0, affected_pct / 30.0)

    else:
        return min(1.0, affected_pct / 100.0)


def compute_impact_score(
    affected_proportion: float,
    column_importance: float,
    deviation_severity: float,
    w1: float = None,
    w2: float = None,
    w3: float = None,
) -> float:
    """
    Compute the composite analytical impact score.

    Formula:
        Impact = w1 × AffectedProportion + w2 × ColumnImportance + w3 × DeviationSeverity

    All inputs should be in [0, 1] range.
    Returns a score in [0, 1] range.
    """
    weight_1 = w1 if w1 is not None else config.IMPACT_WEIGHT_AFFECTED_PROPORTION
    weight_2 = w2 if w2 is not None else config.IMPACT_WEIGHT_COLUMN_IMPORTANCE
    weight_3 = w3 if w3 is not None else config.IMPACT_WEIGHT_DEVIATION_SEVERITY

    score = (
        weight_1 * affected_proportion +
        weight_2 * column_importance +
        weight_3 * deviation_severity
    )

    return round(min(1.0, max(0.0, score)), 4)


def classify_priority(impact_score: float) -> str:
    """
    Classify an issue into priority categories based on impact score.
    """
    if impact_score >= config.PRIORITY_HIGH_THRESHOLD:
        return "High"
    elif impact_score >= config.PRIORITY_MEDIUM_THRESHOLD:
        return "Medium"
    else:
        return "Low"


def score_all_issues(
    all_issues: list[dict],
    column_roles: dict,
    df: pd.DataFrame = None,
    total_rows: int = 0,
) -> list[dict]:
    """
    Score and prioritize all detected issues.
    Returns issues augmented with impact scores and priority classifications,
    sorted by impact score descending.
    """
    scored_issues = []

    for issue in all_issues:
        col = issue.get("column", "")
        role = column_roles.get(col, "unknown")
        if col == "(all columns)":
            # For dataset-level issues, use the max importance
            col_importance = max(
                get_column_importance(r) for r in column_roles.values()
            ) if column_roles else 0.5
        else:
            col_importance = get_column_importance(role)

        affected_proportion = min(1.0, issue.get("affected_pct", 0) / 100.0)
        deviation = compute_deviation_severity(issue, df)

        impact_score = compute_impact_score(
            affected_proportion=affected_proportion,
            column_importance=col_importance,
            deviation_severity=deviation,
        )

        priority = classify_priority(impact_score)

        scored_issue = {
            **issue,
            "column_role": role,
            "column_importance": col_importance,
            "affected_proportion": round(affected_proportion, 4),
            "deviation_severity": round(deviation, 4),
            "impact_score": impact_score,
            "priority": priority,
        }
        scored_issues.append(scored_issue)

    # Sort by impact score descending
    scored_issues.sort(key=lambda x: x["impact_score"], reverse=True)

    # Add rank
    for i, issue in enumerate(scored_issues, 1):
        issue["rank"] = i

    return scored_issues


def get_priority_summary(scored_issues: list[dict]) -> dict:
    """Generate a summary of issues by priority level."""
    high = [i for i in scored_issues if i["priority"] == "High"]
    medium = [i for i in scored_issues if i["priority"] == "Medium"]
    low = [i for i in scored_issues if i["priority"] == "Low"]

    return {
        "total_issues": len(scored_issues),
        "high_count": len(high),
        "medium_count": len(medium),
        "low_count": len(low),
        "highest_impact_score": scored_issues[0]["impact_score"] if scored_issues else 0,
        "average_impact_score": round(
            np.mean([i["impact_score"] for i in scored_issues]), 4
        ) if scored_issues else 0,
        "issues_by_type": _count_by_type(scored_issues),
        "issues_by_column": _count_by_column(scored_issues),
    }


def _count_by_type(issues: list[dict]) -> dict:
    """Count issues grouped by type."""
    counts = {}
    for issue in issues:
        itype = issue.get("issue_type", "unknown")
        counts[itype] = counts.get(itype, 0) + 1
    return counts


def _count_by_column(issues: list[dict]) -> dict:
    """Count issues grouped by column."""
    counts = {}
    for issue in issues:
        col = issue.get("column", "unknown")
        counts[col] = counts.get(col, 0) + 1
    return dict(sorted(counts.items(), key=lambda x: x[1], reverse=True))
