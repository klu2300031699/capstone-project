"""
Records Tab — drill-down into affected records for each issue.
"""

import streamlit as st
import pandas as pd
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config


def render_records_tab(
    df: pd.DataFrame,
    scored_issues: list[dict],
    exact_dup_result: dict,
    near_dup_result: dict,
):
    """Render the affected records drill-down tab."""

    st.markdown("### 🔍 Affected Records Drill-Down")

    if not scored_issues:
        st.success("🎉 No issues — no affected records to show!")
        return

    # ─── Select Issue ───
    issue_options = [
        f"#{i['rank']} — {config.ISSUE_TYPES.get(i['issue_type'], {}).get('label', i['issue_type'])} | "
        f"{i['column']} | Impact: {i['impact_score']:.3f}"
        for i in scored_issues
    ]

    selected_idx = st.selectbox(
        "Select an issue to inspect affected records",
        options=range(len(issue_options)),
        format_func=lambda x: issue_options[x],
        key="records_issue_select",
    )

    selected_issue = scored_issues[selected_idx]

    # ─── Issue Summary Card ───
    priority_color = {"High": "#EF4444", "Medium": "#F59E0B", "Low": "#10B981"}.get(
        selected_issue["priority"], "#94A3B8"
    )

    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #1E293B, #334155);
    padding: 1.25rem; border-radius: 12px; border-left: 4px solid {priority_color};
    margin-bottom: 1rem;">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <div>
                <span style="color: {priority_color}; font-weight: 700; font-size: 1.1rem;">
                {selected_issue['priority']} Priority</span>
                <span style="color: #94A3B8; margin-left: 1rem;">
                {config.ISSUE_TYPES.get(selected_issue['issue_type'], {}).get('label', '')}</span>
            </div>
            <div style="color: #F8FAFC; font-size: 1.3rem; font-weight: 700;">
            Impact: {selected_issue['impact_score']:.4f}</div>
        </div>
        <div style="color: #CBD5E1; margin-top: 0.5rem;">{selected_issue.get('description', '')}</div>
    </div>
    """, unsafe_allow_html=True)

    # ─── Show Affected Records ───
    affected_rows = selected_issue.get("affected_rows", [])

    if selected_issue["issue_type"] == "exact_duplicates" and exact_dup_result:
        st.markdown("#### 📋 Exact Duplicate Groups")
        dup_groups = exact_dup_result.get("duplicate_groups", [])[:20]
        for group_idx, group in enumerate(dup_groups):
            with st.expander(f"Duplicate Group {group_idx + 1} ({len(group)} rows)", expanded=group_idx < 3):
                valid_indices = [idx for idx in group if idx in df.index]
                if valid_indices:
                    st.dataframe(df.loc[valid_indices], use_container_width=True)

    elif selected_issue["issue_type"] == "near_duplicates" and near_dup_result:
        st.markdown("#### 🔄 Near-Duplicate Pairs")
        pairs = near_dup_result.get("near_duplicate_pairs", [])[:20]
        for pair_idx, pair in enumerate(pairs):
            idx1 = pair["row_index_1"]
            idx2 = pair["row_index_2"]
            sim = pair["similarity_score"]

            with st.expander(
                f"Pair {pair_idx + 1}: Rows {idx1} & {idx2} — Similarity: {sim:.3f}",
                expanded=pair_idx < 3,
            ):
                if idx1 in df.index and idx2 in df.index:
                    pair_df = df.loc[[idx1, idx2]]
                    st.dataframe(pair_df, use_container_width=True)

                    # Show field-level similarities
                    field_sims = pair.get("field_similarities", {})
                    if field_sims:
                        st.caption("**Field-level similarities:**")
                        sim_cols = st.columns(min(len(field_sims), 5))
                        for i, (field, sim_val) in enumerate(field_sims.items()):
                            with sim_cols[i % len(sim_cols)]:
                                st.metric(field, f"{sim_val:.3f}")

    else:
        # Generic affected records view
        if affected_rows:
            st.markdown(f"#### Affected Records ({len(affected_rows):,} total, showing up to 100)")
            valid_indices = [idx for idx in affected_rows[:100] if idx in df.index]
            if valid_indices:
                # Highlight the specific column if applicable
                col_name = selected_issue.get("column", "")
                if col_name and col_name in df.columns and col_name != "(all columns)":
                    display_df = df.loc[valid_indices].copy()
                    st.dataframe(
                        display_df,
                        use_container_width=True,
                        height=min(600, len(valid_indices) * 40 + 50),
                        column_config={
                            col_name: st.column_config.Column(
                                col_name,
                                help=f"⚠️ This column has the issue: {selected_issue.get('description', '')}",
                            )
                        },
                    )
                else:
                    st.dataframe(
                        df.loc[valid_indices],
                        use_container_width=True,
                        height=min(600, len(valid_indices) * 40 + 50),
                    )
        else:
            st.info("No specific affected row indices available for this issue.")

    # ─── Download Affected Records ───
    if affected_rows:
        valid_indices = [idx for idx in affected_rows if idx in df.index]
        if valid_indices:
            csv_data = df.loc[valid_indices].to_csv(index=True)
            st.download_button(
                label="📥 Download Affected Records (CSV)",
                data=csv_data,
                file_name=f"affected_records_{selected_issue['issue_type']}_{selected_issue['column']}.csv",
                mime="text/csv",
                key=f"download_affected_{selected_idx}",
            )
