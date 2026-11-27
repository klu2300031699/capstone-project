"""
Overview Tab — dataset summary, profiling statistics, and high-level metrics.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config


def render_overview_tab(df: pd.DataFrame, dataset_summary: dict, profiles: list[dict], semantic_types: dict):
    """Render the overview/summary tab."""

    # ─── KPI Cards ───
    st.markdown("### 📊 Dataset Overview")
    kpi_cols = st.columns(6)

    kpis = [
        ("Rows", f"{dataset_summary['rows']:,}", "📋"),
        ("Columns", f"{dataset_summary['columns']}", "📐"),
        ("Missing Cells", f"{dataset_summary['missing_pct']}%", "🔴"),
        ("Complete Rows", f"{dataset_summary['complete_rows_pct']}%", "✅"),
        ("Duplicates", f"{dataset_summary['duplicate_rows']:,}", "📋"),
        ("Memory", f"{dataset_summary['memory_mb']:.1f} MB", "💾"),
    ]

    for i, (label, value, icon) in enumerate(kpis):
        with kpi_cols[i]:
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #1E293B, #334155);
            padding: 1rem; border-radius: 12px; text-align: center;
            border: 1px solid #475569;">
                <div style="font-size: 1.5rem;">{icon}</div>
                <div style="font-size: 1.4rem; font-weight: 700; color: #F8FAFC;">{value}</div>
                <div style="font-size: 0.75rem; color: #94A3B8; margin-top: 0.25rem;">{label}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ─── Column Type Distribution ───
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 🎯 Column Type Distribution")
        type_data = {
            "Type": ["Numeric", "Categorical", "DateTime", "Text", "Boolean", "Identifier"],
            "Count": [
                dataset_summary["numeric_columns"],
                dataset_summary["categorical_columns"],
                dataset_summary["datetime_columns"],
                dataset_summary["text_columns"],
                dataset_summary["boolean_columns"],
                dataset_summary["identifier_columns"],
            ],
        }
        type_df = pd.DataFrame(type_data)
        type_df = type_df[type_df["Count"] > 0]

        if len(type_df) > 0:
            fig = px.pie(
                type_df,
                values="Count",
                names="Type",
                color_discrete_sequence=["#6366F1", "#8B5CF6", "#A78BFA", "#3B82F6", "#10B981", "#F59E0B"],
                hole=0.4,
            )
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#F8FAFC",
                margin=dict(t=10, b=10, l=10, r=10),
                height=300,
                legend=dict(font=dict(size=11)),
            )
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("#### 📈 Completeness by Column")
        completeness_data = pd.DataFrame([
            {"Column": p["column"], "Completeness": p["completeness"] * 100}
            for p in profiles
        ]).sort_values("Completeness")

        # Show bottom 15 columns (least complete)
        show_df = completeness_data.head(15) if len(completeness_data) > 15 else completeness_data

        fig = go.Figure(go.Bar(
            x=show_df["Completeness"],
            y=show_df["Column"],
            orientation="h",
            marker=dict(
                color=show_df["Completeness"],
                colorscale=[[0, "#EF4444"], [0.5, "#F59E0B"], [1, "#10B981"]],
                cmin=0,
                cmax=100,
            ),
            text=[f"{v:.1f}%" for v in show_df["Completeness"]],
            textposition="auto",
        ))
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#F8FAFC",
            margin=dict(t=10, b=10, l=10, r=10),
            height=300,
            xaxis=dict(range=[0, 105], title="Completeness %", gridcolor="#334155"),
            yaxis=dict(gridcolor="#334155"),
        )
        st.plotly_chart(fig, use_container_width=True)

    # ─── Detailed Column Profiles Table ───
    st.markdown("#### 📋 Column Profiles")
    profile_table = pd.DataFrame([
        {
            "Column": p["column"],
            "Type": p["semantic_type"].title(),
            "Completeness": f"{p['completeness'] * 100:.1f}%",
            "Unique": f"{p['unique_pct']:.1f}%",
            "Missing": f"{p['missing_count']:,}",
            "Mean": f"{p.get('mean', '-')}" if 'mean' in p else "-",
            "Std": f"{p.get('std', '-')}" if 'std' in p else "-",
            "Skewness": f"{p.get('skewness', '-')}" if 'skewness' in p else "-",
        }
        for p in profiles
    ])
    st.dataframe(profile_table, use_container_width=True, height=400)

    # ─── Numeric Distributions ───
    numeric_profiles = [p for p in profiles if p["semantic_type"] == "numeric" and "mean" in p]
    if numeric_profiles:
        st.markdown("#### 📊 Numeric Column Distributions")
        selected_numeric = st.selectbox(
            "Select column to visualize",
            options=[p["column"] for p in numeric_profiles],
            key="overview_numeric_select",
        )
        if selected_numeric:
            col_data = df[selected_numeric].dropna()
            fig = px.histogram(
                col_data,
                nbins=50,
                title=f"Distribution of '{selected_numeric}'",
                color_discrete_sequence=["#6366F1"],
            )
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#F8FAFC",
                xaxis=dict(gridcolor="#334155"),
                yaxis=dict(gridcolor="#334155"),
                height=350,
            )
            st.plotly_chart(fig, use_container_width=True)
