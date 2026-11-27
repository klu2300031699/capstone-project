"""
Priority Tab — ranked priority table with impact scores and performance metrics.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config


def render_priority_tab(
    scored_issues: list[dict],
    priority_summary: dict,
    performance_records: list[dict],
    column_roles: dict,
):
    """Render the priority rankings tab with sortable table and performance metrics."""

    st.markdown("### 🏆 Priority Rankings")

    if not scored_issues:
        st.success("🎉 No issues detected — your dataset is clean!")
        return

    # ─── Priority Summary Cards ───
    summary_cols = st.columns(5)

    cards = [
        ("Total Issues", priority_summary["total_issues"], "#6366F1"),
        ("🔴 High Priority", priority_summary["high_count"], "#EF4444"),
        ("🟡 Medium Priority", priority_summary["medium_count"], "#F59E0B"),
        ("🟢 Low Priority", priority_summary["low_count"], "#10B981"),
        ("Avg Impact", f"{priority_summary['average_impact_score']:.3f}", "#8B5CF6"),
    ]

    for i, (label, value, color) in enumerate(cards):
        with summary_cols[i]:
            st.markdown(f"""
            <div style="background: {color}15; border: 1px solid {color}50;
            padding: 1rem; border-radius: 10px; text-align: center;">
                <div style="font-size: 1.5rem; font-weight: 700; color: {color};">{value}</div>
                <div style="font-size: 0.75rem; color: #94A3B8; margin-top: 0.25rem;">{label}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ─── Ranked Issues Table ───
    st.markdown("#### 📋 Complete Issue Rankings")

    rankings_data = []
    for issue in scored_issues:
        issue_label = config.ISSUE_TYPES.get(issue["issue_type"], {}).get("label", issue["issue_type"])
        rankings_data.append({
            "Rank": issue["rank"],
            "Priority": issue["priority"],
            "Issue Type": issue_label,
            "Column": issue["column"],
            "Column Role": issue.get("column_role", "N/A"),
            "Affected Count": f"{issue['affected_count']:,}",
            "Affected %": f"{issue['affected_pct']:.1f}%",
            "Col. Importance": f"{issue.get('column_importance', 0):.2f}",
            "Deviation": f"{issue.get('deviation_severity', 0):.3f}",
            "Impact Score": f"{issue['impact_score']:.4f}",
        })

    rankings_df = pd.DataFrame(rankings_data)
    st.dataframe(
        rankings_df,
        use_container_width=True,
        height=min(600, len(rankings_df) * 40 + 50),
        column_config={
            "Rank": st.column_config.NumberColumn("Rank", width="small"),
            "Priority": st.column_config.TextColumn("Priority", width="small"),
            "Impact Score": st.column_config.TextColumn("Impact Score", width="medium"),
        },
    )

    # ─── Top Issues Action Plan ───
    st.markdown("#### 🎯 Recommended Action Plan")
    top_issues = scored_issues[:min(5, len(scored_issues))]

    for issue in top_issues:
        priority_color = {"High": "#EF4444", "Medium": "#F59E0B", "Low": "#10B981"}.get(
            issue["priority"], "#94A3B8"
        )
        icon = config.ISSUE_TYPES.get(issue["issue_type"], {}).get("icon", "❓")
        label = config.ISSUE_TYPES.get(issue["issue_type"], {}).get("label", issue["issue_type"])

        action = _suggest_action(issue)

        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #1E293B, #334155);
        padding: 1rem; border-radius: 10px; border-left: 3px solid {priority_color};
        margin-bottom: 0.75rem;">
            <div style="color: #F8FAFC; font-weight: 600;">
            {icon} #{issue['rank']} — {label} in <code>{issue['column']}</code>
            <span style="float: right; color: {priority_color};">Score: {issue['impact_score']:.3f}</span>
            </div>
            <div style="color: #94A3B8; font-size: 0.85rem; margin-top: 0.5rem;">
            💡 <em>{action}</em></div>
        </div>
        """, unsafe_allow_html=True)

    # ─── Column Roles Summary ───
    if column_roles:
        st.markdown("#### 🏷️ Column Role Assignments & Importance Weights")
        role_data = pd.DataFrame([
            {
                "Column": col,
                "Role": role,
                "Importance Weight": config.COLUMN_ROLE_WEIGHTS.get(role, 0.5),
            }
            for col, role in column_roles.items()
        ]).sort_values("Importance Weight", ascending=False)

        fig = go.Figure(go.Bar(
            x=role_data["Importance Weight"],
            y=role_data["Column"],
            orientation="h",
            marker=dict(
                color=role_data["Importance Weight"],
                colorscale=[[0, "#10B981"], [0.5, "#F59E0B"], [1, "#EF4444"]],
                cmin=0,
                cmax=1,
            ),
            text=[f"{w:.1f} ({r})" for w, r in zip(role_data["Importance Weight"], role_data["Role"])],
            textposition="auto",
        ))
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#F8FAFC",
            height=max(300, len(role_data) * 25),
            margin=dict(l=10, r=10, t=10, b=10),
            xaxis=dict(gridcolor="#334155", title="Importance Weight", range=[0, 1.1]),
            yaxis=dict(gridcolor="#334155"),
        )
        st.plotly_chart(fig, use_container_width=True)

    # ─── Performance Metrics ───
    if performance_records:
        st.markdown("#### ⚡ Performance Metrics")
        perf_df = pd.DataFrame(performance_records)
        st.dataframe(perf_df, use_container_width=True)

        total_time = sum(r.get("Duration (s)", 0) or 0 for r in performance_records)
        st.caption(f"**Total processing time:** {total_time:.2f} seconds")

    # ─── Export Full Report ───
    st.markdown("#### 📥 Export Report")
    export_cols = st.columns(2)

    with export_cols[0]:
        csv_data = rankings_df.to_csv(index=False)
        st.download_button(
            label="📊 Download Rankings (CSV)",
            data=csv_data,
            file_name="issue_rankings.csv",
            mime="text/csv",
            key="download_rankings",
        )

    with export_cols[1]:
        # JSON export
        import json
        report_json = json.dumps({
            "priority_summary": priority_summary,
            "issues": [
                {k: v for k, v in issue.items() if k != "affected_rows"}
                for issue in scored_issues
            ],
        }, indent=2, default=str)
        st.download_button(
            label="📄 Download Full Report (JSON)",
            data=report_json,
            file_name="profiling_report.json",
            mime="application/json",
            key="download_report_json",
        )


def _suggest_action(issue: dict) -> str:
    """Generate a suggested action for addressing an issue."""
    issue_type = issue.get("issue_type", "")
    col = issue.get("column", "unknown")
    pct = issue.get("affected_pct", 0)

    actions = {
        "missing_values": (
            f"Investigate missingness pattern in '{col}'. "
            f"{'Consider imputation (mean/median/mode) or domain-specific fill.' if pct < 30 else 'High missingness — evaluate if column should be dropped or if data collection needs improvement.'}"
        ),
        "exact_duplicates": (
            f"Remove exact duplicate rows. Investigate root cause in data pipeline (e.g., double inserts, ETL bugs)."
        ),
        "near_duplicates": (
            f"Review flagged near-duplicate pairs for '{col}'. "
            f"Merge records if they represent the same entity, or add distinguishing attributes."
        ),
        "format_inconsistency": (
            f"Standardize format in '{col}'. Apply regex-based cleaning or type-specific parsers."
        ),
        "type_incompatibility": (
            f"Clean type mismatches in '{col}'. Convert incompatible values or separate into new columns."
        ),
        "outliers_iqr": (
            f"Review IQR outliers in '{col}'. "
            f"{'Likely data errors — investigate and correct.' if pct > 5 else 'May be valid extreme values — verify with domain knowledge.'}"
        ),
        "outliers_zscore": (
            f"Review Z-score outliers in '{col}'. "
            f"Assess if they represent measurement errors, data entry mistakes, or genuine extreme observations."
        ),
    }
    return actions.get(issue_type, f"Review and address the detected issue in '{col}'.")
