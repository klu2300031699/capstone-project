"""
Sidebar UI — file upload, configuration, and column role assignment.
"""

import streamlit as st
import pandas as pd
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config


def render_sidebar():
    """Render the sidebar with file upload and configuration options."""
    with st.sidebar:
        st.markdown("""
        <div style="text-align: center; padding: 1rem 0;">
            <h1 style="font-size: 1.5rem; background: linear-gradient(135deg, #6366F1, #8B5CF6, #A78BFA);
            -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 0.25rem;">
            🔍 DataScope Pro</h1>
            <p style="color: #94A3B8; font-size: 0.8rem; margin-top: 0;">
            Automated Data Profiling & Impact Prioritization</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")

        # File Upload
        st.markdown("### 📂 Upload Dataset")
        uploaded_file = st.file_uploader(
            "Choose a CSV or Excel file",
            type=["csv", "xlsx", "xls"],
            help="Upload your dataset for automated profiling and quality analysis.",
            key="file_uploader",
        )

        st.markdown("---")

        # Configuration
        st.markdown("### ⚙️ Detection Settings")

        with st.expander("Outlier Detection", expanded=False):
            iqr_mult = st.slider(
                "IQR Multiplier",
                min_value=1.0,
                max_value=3.0,
                value=config.IQR_MULTIPLIER,
                step=0.1,
                help="Values beyond Q1 - k×IQR or Q3 + k×IQR are flagged",
            )
            z_thresh = st.slider(
                "Z-Score Threshold",
                min_value=2.0,
                max_value=5.0,
                value=config.Z_SCORE_THRESHOLD,
                step=0.1,
                help="Values with |Z| > threshold are flagged",
            )

        with st.expander("Near-Duplicate Detection", expanded=False):
            sim_threshold = st.slider(
                "Similarity Threshold",
                min_value=0.5,
                max_value=1.0,
                value=config.SIMILARITY_THRESHOLD,
                step=0.05,
                help="Records with overall similarity above this threshold are flagged",
            )

        with st.expander("Impact Scoring Weights", expanded=False):
            w1 = st.slider(
                "Affected Proportion Weight",
                min_value=0.0,
                max_value=1.0,
                value=config.IMPACT_WEIGHT_AFFECTED_PROPORTION,
                step=0.05,
            )
            w2 = st.slider(
                "Column Importance Weight",
                min_value=0.0,
                max_value=1.0,
                value=config.IMPACT_WEIGHT_COLUMN_IMPORTANCE,
                step=0.05,
            )
            w3 = st.slider(
                "Deviation Severity Weight",
                min_value=0.0,
                max_value=1.0,
                value=config.IMPACT_WEIGHT_DEVIATION_SEVERITY,
                step=0.05,
            )
            total_w = w1 + w2 + w3
            if total_w > 0:
                st.caption(f"Normalized: {w1/total_w:.2f}, {w2/total_w:.2f}, {w3/total_w:.2f}")

        settings = {
            "iqr_multiplier": iqr_mult,
            "z_score_threshold": z_thresh,
            "similarity_threshold": sim_threshold,
            "weight_affected": w1,
            "weight_importance": w2,
            "weight_deviation": w3,
        }

        st.markdown("---")
        st.markdown(
            """<div style="text-align: center; color: #64748B; font-size: 0.75rem;">
            <p>Capstone Project — Batch 46</p>
            <p>Data Science & Big Data Analytics</p>
            </div>""",
            unsafe_allow_html=True,
        )

        return uploaded_file, settings


def render_column_roles(df: pd.DataFrame, auto_roles: dict) -> dict:
    """Render column role assignment UI and return user-confirmed roles."""
    st.markdown("### 🏷️ Column Role Assignment")
    st.caption("Roles determine column importance in impact scoring. Auto-assigned roles can be overridden.")

    role_options = list(config.COLUMN_ROLE_WEIGHTS.keys())
    user_roles = {}

    cols_per_row = 3
    columns = list(df.columns)

    for i in range(0, len(columns), cols_per_row):
        row_cols = st.columns(cols_per_row)
        for j, col_ui in enumerate(row_cols):
            idx = i + j
            if idx >= len(columns):
                break
            col_name = columns[idx]
            auto_role = auto_roles.get(col_name, "unknown")
            default_idx = role_options.index(auto_role) if auto_role in role_options else role_options.index("unknown")

            with col_ui:
                selected = st.selectbox(
                    col_name,
                    options=role_options,
                    index=default_idx,
                    key=f"role_{col_name}",
                )
                user_roles[col_name] = selected

    return user_roles
