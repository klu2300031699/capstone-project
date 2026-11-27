"""
Visualizations Tab — charts, heatmaps, and interactive data quality plots.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config


def render_visualizations_tab(
    df: pd.DataFrame,
    scored_issues: list[dict],
    missing_analysis: dict,
    outlier_results: dict,
    profiles: list[dict],
    priority_summary: dict,
):
    """Render the visualizations tab with comprehensive charts."""

    st.markdown("### 📊 Data Quality Visualizations")

    # ─── Priority Distribution ───
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 🎯 Issue Priority Distribution")
        if scored_issues:
            priority_data = pd.DataFrame({
                "Priority": ["High", "Medium", "Low"],
                "Count": [
                    priority_summary["high_count"],
                    priority_summary["medium_count"],
                    priority_summary["low_count"],
                ],
            })
            priority_data = priority_data[priority_data["Count"] > 0]

            fig = px.bar(
                priority_data,
                x="Priority",
                y="Count",
                color="Priority",
                color_discrete_map={
                    "High": "#EF4444",
                    "Medium": "#F59E0B",
                    "Low": "#10B981",
                },
            )
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#F8FAFC",
                showlegend=False,
                height=350,
                xaxis=dict(gridcolor="#334155"),
                yaxis=dict(gridcolor="#334155", title="Number of Issues"),
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No issues to display")

    with col2:
        st.markdown("#### 📈 Issues by Type")
        if scored_issues:
            type_counts = priority_summary.get("issues_by_type", {})
            type_labels = {k: v["label"] for k, v in config.ISSUE_TYPES.items()}

            type_data = pd.DataFrame([
                {"Type": type_labels.get(k, k), "Count": v}
                for k, v in type_counts.items()
            ]).sort_values("Count", ascending=True)

            fig = go.Figure(go.Bar(
                x=type_data["Count"],
                y=type_data["Type"],
                orientation="h",
                marker_color="#6366F1",
                text=type_data["Count"],
                textposition="auto",
            ))
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#F8FAFC",
                height=350,
                margin=dict(l=10, r=10, t=10, b=10),
                xaxis=dict(gridcolor="#334155", title="Count"),
                yaxis=dict(gridcolor="#334155"),
            )
            st.plotly_chart(fig, use_container_width=True)

    # ─── Impact Score Distribution ───
    if scored_issues:
        st.markdown("#### 🌡️ Impact Score Distribution")
        scores = [i["impact_score"] for i in scored_issues]
        priorities = [i["priority"] for i in scored_issues]

        fig = px.histogram(
            x=scores,
            color=priorities,
            nbins=20,
            color_discrete_map={
                "High": "#EF4444",
                "Medium": "#F59E0B",
                "Low": "#10B981",
            },
            labels={"x": "Impact Score", "color": "Priority"},
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#F8FAFC",
            height=300,
            xaxis=dict(gridcolor="#334155"),
            yaxis=dict(gridcolor="#334155", title="Count"),
            bargap=0.1,
        )
        st.plotly_chart(fig, use_container_width=True)

    # ─── Missing Value Heatmap ───
    missing_corr = missing_analysis.get("missing_correlation_matrix")
    if missing_corr is not None and len(missing_corr) > 1:
        st.markdown("#### 🔥 Missing Value Correlation Heatmap")
        st.caption("Shows which columns tend to have missing values together (correlated missingness)")

        fig = px.imshow(
            missing_corr,
            text_auto=".2f",
            color_continuous_scale="RdYlBu_r",
            aspect="auto",
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#F8FAFC",
            height=400,
        )
        st.plotly_chart(fig, use_container_width=True)

    # ─── Outlier Box Plots ───
    if outlier_results and outlier_results.get("column_results"):
        st.markdown("#### 📦 Outlier Analysis — Box Plots")

        numeric_cols = list(outlier_results["column_results"].keys())
        if numeric_cols:
            selected_cols = st.multiselect(
                "Select columns to visualize",
                options=numeric_cols,
                default=numeric_cols[:min(4, len(numeric_cols))],
                key="outlier_boxplot_select",
            )

            if selected_cols:
                fig = go.Figure()
                colors = ["#6366F1", "#8B5CF6", "#A78BFA", "#3B82F6", "#10B981", "#F59E0B", "#EF4444"]

                for idx, col in enumerate(selected_cols):
                    col_data = pd.to_numeric(df[col], errors="coerce").dropna()
                    fig.add_trace(go.Box(
                        y=col_data,
                        name=col,
                        marker_color=colors[idx % len(colors)],
                        boxpoints="outliers",
                    ))

                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font_color="#F8FAFC",
                    height=400,
                    yaxis=dict(gridcolor="#334155"),
                    showlegend=True,
                )
                st.plotly_chart(fig, use_container_width=True)

    # ─── Issues per Column ───
    if scored_issues:
        st.markdown("#### 🏗️ Issue Count per Column")
        col_issues = priority_summary.get("issues_by_column", {})
        if col_issues:
            col_df = pd.DataFrame([
                {"Column": k, "Issues": v}
                for k, v in list(col_issues.items())[:20]
            ]).sort_values("Issues", ascending=True)

            fig = go.Figure(go.Bar(
                x=col_df["Issues"],
                y=col_df["Column"],
                orientation="h",
                marker=dict(
                    color=col_df["Issues"],
                    colorscale=[[0, "#10B981"], [0.5, "#F59E0B"], [1, "#EF4444"]],
                ),
                text=col_df["Issues"],
                textposition="auto",
            ))
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#F8FAFC",
                height=max(300, len(col_df) * 30),
                margin=dict(l=10, r=10, t=10, b=10),
                xaxis=dict(gridcolor="#334155", title="Number of Issues"),
                yaxis=dict(gridcolor="#334155"),
            )
            st.plotly_chart(fig, use_container_width=True)

    # ─── Impact Score Scatter: Column Importance vs. Affected % ───
    if scored_issues:
        st.markdown("#### 🎯 Impact Analysis: Column Importance vs. Affected %")
        scatter_data = pd.DataFrame([
            {
                "Column": i["column"],
                "Issue Type": config.ISSUE_TYPES.get(i["issue_type"], {}).get("label", i["issue_type"]),
                "Affected %": i["affected_pct"],
                "Column Importance": i["column_importance"],
                "Impact Score": i["impact_score"],
                "Priority": i["priority"],
            }
            for i in scored_issues
        ])

        fig = px.scatter(
            scatter_data,
            x="Column Importance",
            y="Affected %",
            size="Impact Score",
            color="Priority",
            hover_data=["Column", "Issue Type", "Impact Score"],
            color_discrete_map={
                "High": "#EF4444",
                "Medium": "#F59E0B",
                "Low": "#10B981",
            },
            size_max=25,
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#F8FAFC",
            height=400,
            xaxis=dict(gridcolor="#334155", title="Column Importance Weight"),
            yaxis=dict(gridcolor="#334155", title="Affected Records %"),
        )
        st.plotly_chart(fig, use_container_width=True)
