"""
Issues Tab — interactive explorer for all detected data quality issues.
"""

import streamlit as st
import pandas as pd
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config


def render_issues_tab(scored_issues: list[dict], df: pd.DataFrame):
    """Render the issue explorer tab with filters and detailed views."""

    st.markdown("### 🔎 Issue Explorer")

    if not scored_issues:
        st.success("🎉 No data quality issues detected!")
        return

    # ─── Filter Controls ───
    filter_cols = st.columns(4)

    with filter_cols[0]:
        issue_types = list(set(i["issue_type"] for i in scored_issues))
        type_labels = {k: v["label"] for k, v in config.ISSUE_TYPES.items()}
        selected_types = st.multiselect(
            "Issue Type",
            options=issue_types,
            default=issue_types,
            format_func=lambda x: type_labels.get(x, x),
            key="issue_type_filter",
        )

    with filter_cols[1]:
        selected_priorities = st.multiselect(
            "Priority",
            options=["High", "Medium", "Low"],
            default=["High", "Medium", "Low"],
            key="priority_filter",
        )

    with filter_cols[2]:
        columns = list(set(i["column"] for i in scored_issues))
        selected_columns = st.multiselect(
            "Column",
            options=sorted(columns),
            default=sorted(columns),
            key="column_filter",
        )

    with filter_cols[3]:
        min_score = st.slider(
            "Min Impact Score",
            min_value=0.0,
            max_value=1.0,
            value=0.0,
            step=0.05,
            key="min_score_filter",
        )

    # ─── Apply Filters ───
    filtered = [
        i for i in scored_issues
        if i["issue_type"] in selected_types
        and i["priority"] in selected_priorities
        and i["column"] in selected_columns
        and i["impact_score"] >= min_score
    ]

    st.markdown(f"**Showing {len(filtered)} of {len(scored_issues)} issues**")

    # ─── Issue Cards ───
    for issue in filtered:
        priority_color = {
            "High": "#EF4444",
            "Medium": "#F59E0B",
            "Low": "#10B981",
        }.get(issue["priority"], "#94A3B8")

        issue_info = config.ISSUE_TYPES.get(issue["issue_type"], {})
        icon = issue_info.get("icon", "❓")

        with st.expander(
            f"{icon} **{issue.get('rank', '-')}.** {issue_info.get('label', issue['issue_type'])} — "
            f"Column: `{issue['column']}` | "
            f"Impact: **{issue['impact_score']:.3f}** | "
            f"Priority: **{issue['priority']}**",
            expanded=issue["priority"] == "High",
        ):
            # Issue details in columns
            detail_cols = st.columns(4)
            with detail_cols[0]:
                st.metric("Impact Score", f"{issue['impact_score']:.4f}")
            with detail_cols[1]:
                st.metric("Affected Records", f"{issue['affected_count']:,}")
            with detail_cols[2]:
                st.metric("Affected %", f"{issue['affected_pct']:.1f}%")
            with detail_cols[3]:
                st.markdown(f"""
                <div style="background: {priority_color}22; border: 1px solid {priority_color};
                border-radius: 8px; padding: 0.75rem; text-align: center;">
                    <div style="color: {priority_color}; font-weight: 700; font-size: 1.2rem;">
                    {issue['priority']}</div>
                    <div style="color: #94A3B8; font-size: 0.75rem;">Priority</div>
                </div>
                """, unsafe_allow_html=True)

            # Scoring breakdown
            st.markdown("**Scoring Breakdown:**")
            score_cols = st.columns(3)
            with score_cols[0]:
                st.caption(f"Column Role: `{issue.get('column_role', 'N/A')}`")
                st.caption(f"Column Importance: `{issue.get('column_importance', 0):.2f}`")
            with score_cols[1]:
                st.caption(f"Affected Proportion: `{issue.get('affected_proportion', 0):.4f}`")
            with score_cols[2]:
                st.caption(f"Deviation Severity: `{issue.get('deviation_severity', 0):.4f}`")

            # Description
            st.info(issue.get("description", "No description available"))

            # Sample affected rows
            affected_rows = issue.get("affected_rows", [])
            if affected_rows:
                st.markdown("**Sample Affected Rows:**")
                sample_indices = affected_rows[:10]
                valid_indices = [idx for idx in sample_indices if idx in df.index]
                if valid_indices:
                    st.dataframe(
                        df.loc[valid_indices],
                        use_container_width=True,
                        height=min(300, len(valid_indices) * 40 + 50),
                    )

            # Additional details
            details = issue.get("details", {})
            if details:
                with st.expander("🔧 Technical Details", expanded=False):
                    # Show sample values if available
                    sample_vals = details.get("sample_inconsistent_values") or details.get("outlier_values")
                    if sample_vals:
                        st.markdown("**Sample Values:**")
                        st.code(str(sample_vals[:10]))

                    # Show all detail fields
                    for key, val in details.items():
                        if key not in ("outlier_indices", "sample_inconsistent_values", "outlier_values"):
                            st.caption(f"`{key}`: {val}")
