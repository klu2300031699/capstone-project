"""
==========================================================================
 DataScope Pro — Automated Data Profiling & Analytical-Impact
 Prioritization Dashboard

 Capstone Project — Batch 46
 Data Science & Big Data Analytics
==========================================================================

 This Streamlit application accepts CSV/Excel files and performs:
   1. Automated data profiling (schema, types, statistics)
   2. Data quality issue detection (missing, duplicates, format, type, outliers)
   3. Near-duplicate detection via normalized similarity scoring
   4. Analytical-impact scoring based on column importance & deviation severity
   5. Priority classification (High / Medium / Low)
   6. Interactive visualizations and affected-record drill-down
==========================================================================
"""

import streamlit as st
import pandas as pd
import time
import os
import sys

# Ensure project root is importable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config
from utils.data_loader import validate_file, load_dataframe, get_schema_summary, infer_semantic_types
from utils.performance_tracker import PerformanceTracker, TrackOperation
from core.profiler import profile_dataset, get_dataset_summary
from core.missing_analyzer import analyze_missing_values, get_missing_issues
from core.duplicate_detector import detect_exact_duplicates, detect_near_duplicates, get_duplicate_issues
from core.format_checker import detect_format_inconsistencies, get_format_issues
from core.type_checker import detect_type_incompatibilities, get_type_issues
from core.outlier_detector import detect_all_outliers, get_outlier_issues
from core.impact_scorer import assign_column_roles, score_all_issues, get_priority_summary
from ui.sidebar import render_sidebar, render_column_roles
from ui.overview_tab import render_overview_tab
from ui.issues_tab import render_issues_tab
from ui.visualizations_tab import render_visualizations_tab
from ui.records_tab import render_records_tab
from ui.priority_tab import render_priority_tab

# ─────────────────────────────────────────────
# Page Configuration
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="DataScope Pro — Data Profiling Dashboard",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# Custom CSS for Premium Dark Theme
# ─────────────────────────────────────────────
st.markdown("""
<style>
    /* Import Google Font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* Global Styles */
    .stApp {
        font-family: 'Inter', sans-serif;
    }

    /* Hide default Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0F172A, #1E293B) !important;
        border-right: 1px solid #334155;
    }

    /* Main content area */
    .main .block-container {
        padding-top: 2rem;
        max-width: 95%;
    }

    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
        background: #1E293B;
        border-radius: 10px;
        padding: 4px;
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 10px 20px;
        font-weight: 500;
        color: #94A3B8;
    }

    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #6366F1, #8B5CF6) !important;
        color: white !important;
    }

    /* Card styles */
    div[data-testid="stExpander"] {
        background: #1E293B;
        border: 1px solid #334155;
        border-radius: 10px;
    }

    /* Metrics */
    [data-testid="stMetricValue"] {
        font-size: 1.4rem !important;
        font-weight: 700 !important;
    }

    /* DataFrames */
    [data-testid="stDataFrame"] {
        border: 1px solid #334155;
        border-radius: 8px;
    }

    /* Buttons */
    .stDownloadButton > button {
        background: linear-gradient(135deg, #6366F1, #8B5CF6) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
    }

    .stDownloadButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 4px 15px rgba(99, 102, 241, 0.4) !important;
    }

    /* Progress bar */
    .stProgress > div > div {
        background: linear-gradient(135deg, #6366F1, #8B5CF6) !important;
    }

    /* Selectbox */
    [data-testid="stSelectbox"] label {
        font-weight: 500;
    }

    /* Multiselect */
    .stMultiSelect [data-baseweb="tag"] {
        background: #6366F1 !important;
    }

    /* Gradient text helper */
    .gradient-text {
        background: linear-gradient(135deg, #6366F1, #8B5CF6, #A78BFA);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
    }

    /* Hero section */
    .hero-section {
        text-align: center;
        padding: 3rem 1rem;
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 50%, #0F172A 100%);
        border-radius: 16px;
        border: 1px solid #334155;
        margin-bottom: 2rem;
    }

    /* Animated glow */
    @keyframes glow {
        0%, 100% { box-shadow: 0 0 5px rgba(99, 102, 241, 0.3); }
        50% { box-shadow: 0 0 20px rgba(99, 102, 241, 0.6); }
    }

    .glow-card {
        animation: glow 3s ease-in-out infinite;
    }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────
uploaded_file, settings = render_sidebar()


# ─────────────────────────────────────────────
# Main Content
# ─────────────────────────────────────────────
if uploaded_file is None:
    # Landing page
    st.markdown("""
    <div class="hero-section">
        <h1 style="font-size: 2.8rem; margin-bottom: 0.5rem;">
            <span class="gradient-text">🔍 DataScope Pro</span>
        </h1>
        <p style="font-size: 1.2rem; color: #94A3B8; max-width: 700px; margin: 0 auto 1.5rem;">
            Automated Data Profiling with Findings Prioritized by Analytical Impact
        </p>
        <div style="display: flex; justify-content: center; gap: 2rem; flex-wrap: wrap; margin-top: 2rem;">
            <div style="text-align: center; padding: 1rem;">
                <div style="font-size: 2rem;">📊</div>
                <div style="color: #F8FAFC; font-weight: 600; margin-top: 0.5rem;">Deep Profiling</div>
                <div style="color: #64748B; font-size: 0.85rem;">Schema, types, statistics, patterns</div>
            </div>
            <div style="text-align: center; padding: 1rem;">
                <div style="font-size: 2rem;">🔎</div>
                <div style="color: #F8FAFC; font-weight: 600; margin-top: 0.5rem;">Issue Detection</div>
                <div style="color: #64748B; font-size: 0.85rem;">Missing, duplicates, outliers, formats</div>
            </div>
            <div style="text-align: center; padding: 1rem;">
                <div style="font-size: 2rem;">🎯</div>
                <div style="color: #F8FAFC; font-weight: 600; margin-top: 0.5rem;">Impact Scoring</div>
                <div style="color: #64748B; font-size: 0.85rem;">Prioritize by analytical impact</div>
            </div>
            <div style="text-align: center; padding: 1rem;">
                <div style="font-size: 2rem;">📈</div>
                <div style="color: #F8FAFC; font-weight: 600; margin-top: 0.5rem;">Visualizations</div>
                <div style="color: #64748B; font-size: 0.85rem;">Charts, heatmaps, drill-downs</div>
            </div>
        </div>
        <p style="color: #475569; font-size: 0.85rem; margin-top: 2rem;">
            Upload a CSV or Excel file in the sidebar to begin ➜
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Feature details
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        <div style="background: #1E293B; padding: 1.5rem; border-radius: 12px; border: 1px solid #334155; height: 100%;">
            <h4 style="color: #6366F1;">🔬 Data Quality Checks</h4>
            <ul style="color: #94A3B8; font-size: 0.9rem;">
                <li>Missing value analysis & patterns</li>
                <li>Exact duplicate detection</li>
                <li>Near-duplicate identification (fuzzy)</li>
                <li>Format inconsistency detection</li>
                <li>Data type incompatibility checks</li>
                <li>Outlier detection (IQR & Z-score)</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div style="background: #1E293B; padding: 1.5rem; border-radius: 12px; border: 1px solid #334155; height: 100%;">
            <h4 style="color: #8B5CF6;">🧮 Impact Scoring Algorithm</h4>
            <ul style="color: #94A3B8; font-size: 0.9rem;">
                <li>Weighted composite impact formula</li>
                <li>Column role-based importance</li>
                <li>Affected record proportion</li>
                <li>Deviation severity scoring</li>
                <li>High / Medium / Low classification</li>
                <li>Ranked priority recommendations</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div style="background: #1E293B; padding: 1.5rem; border-radius: 12px; border: 1px solid #334155; height: 100%;">
            <h4 style="color: #A78BFA;">📊 Interactive Dashboard</h4>
            <ul style="color: #94A3B8; font-size: 0.9rem;">
                <li>Profiling statistics overview</li>
                <li>Interactive Plotly visualizations</li>
                <li>Missing value correlation heatmap</li>
                <li>Outlier box plots & distributions</li>
                <li>Affected record drill-down</li>
                <li>CSV/JSON report export</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

else:
    # ─── File Validation ───
    is_valid, validation_msg = validate_file(uploaded_file)
    if not is_valid:
        st.error(f"❌ {validation_msg}")
        st.stop()

    # ─── Load Data ───
    @st.cache_data(show_spinner=False)
    def process_dataset(file_content, file_name, file_size, _settings):
        """Run the complete profiling pipeline. Cached for performance."""
        tracker = PerformanceTracker()

        # 1. Load
        with TrackOperation(tracker, "Data Loading"):
            uploaded_file.seek(0)
            df, load_msg = load_dataframe(uploaded_file)

        if df is None:
            return None, load_msg, None

        # 2. Type Inference
        with TrackOperation(tracker, "Type Inference"):
            semantic_types = infer_semantic_types(df)

        # 3. Column Profiling
        with TrackOperation(tracker, "Column Profiling"):
            profiles = profile_dataset(df, semantic_types)
            dataset_summary = get_dataset_summary(df, profiles)

        # 4. Missing Value Analysis
        with TrackOperation(tracker, "Missing Value Analysis"):
            missing_analysis = analyze_missing_values(df)
            missing_issues = get_missing_issues(missing_analysis)

        # 5. Exact Duplicate Detection
        with TrackOperation(tracker, "Exact Duplicate Detection"):
            exact_dup_result = detect_exact_duplicates(df)

        # 6. Near-Duplicate Detection
        with TrackOperation(tracker, "Near-Duplicate Detection"):
            near_dup_result = detect_near_duplicates(
                df, semantic_types,
                similarity_threshold=_settings["similarity_threshold"],
            )
            duplicate_issues = get_duplicate_issues(exact_dup_result, near_dup_result, len(df))

        # 7. Format Inconsistency Detection
        with TrackOperation(tracker, "Format Inconsistency Detection"):
            format_results = detect_format_inconsistencies(df, semantic_types)
            format_issues = get_format_issues(format_results, len(df))

        # 8. Type Incompatibility Detection
        with TrackOperation(tracker, "Type Incompatibility Detection"):
            type_results = detect_type_incompatibilities(df, semantic_types)
            type_issues = get_type_issues(type_results, len(df))

        # 9. Outlier Detection
        with TrackOperation(tracker, "Outlier Detection"):
            outlier_results = detect_all_outliers(df, semantic_types)
            outlier_issues = get_outlier_issues(outlier_results, len(df))

        # 10. Aggregate all issues
        all_issues = missing_issues + duplicate_issues + format_issues + type_issues + outlier_issues

        # 11. Column Role Assignment (auto)
        with TrackOperation(tracker, "Column Role Assignment"):
            auto_roles = assign_column_roles(df, semantic_types)

        # 12. Impact Scoring
        with TrackOperation(tracker, "Impact Scoring & Prioritization"):
            scored_issues = score_all_issues(all_issues, auto_roles, df, len(df))
            priority_summary = get_priority_summary(scored_issues)

        results = {
            "df": df,
            "semantic_types": semantic_types,
            "profiles": profiles,
            "dataset_summary": dataset_summary,
            "missing_analysis": missing_analysis,
            "exact_dup_result": exact_dup_result,
            "near_dup_result": near_dup_result,
            "outlier_results": outlier_results,
            "scored_issues": scored_issues,
            "priority_summary": priority_summary,
            "auto_roles": auto_roles,
            "performance": tracker.get_summary(),
        }

        return results, "Success", None

    # Run profiling pipeline
    with st.spinner("🔍 Running automated data profiling... This may take a moment for large datasets."):
        results, status, error = process_dataset(
            uploaded_file.getvalue(),
            uploaded_file.name,
            uploaded_file.size,
            settings,
        )

    if results is None:
        st.error(f"❌ Failed to process dataset: {status}")
        st.stop()

    df = results["df"]
    scored_issues = results["scored_issues"]
    priority_summary = results["priority_summary"]

    # ─── Header ───
    st.markdown(f"""
    <div style="display: flex; align-items: center; justify-content: space-between;
    padding: 1rem 1.5rem; background: linear-gradient(135deg, #1E293B, #334155);
    border-radius: 12px; border: 1px solid #475569; margin-bottom: 1.5rem;">
        <div>
            <h2 style="margin: 0; color: #F8FAFC;">📄 {uploaded_file.name}</h2>
            <p style="margin: 0.25rem 0 0; color: #94A3B8; font-size: 0.9rem;">
            {len(df):,} rows × {len(df.columns)} columns |
            {priority_summary['total_issues']} issues detected |
            🔴 {priority_summary['high_count']} High |
            🟡 {priority_summary['medium_count']} Medium |
            🟢 {priority_summary['low_count']} Low
            </p>
        </div>
        <div style="text-align: right;">
            <div style="font-size: 2rem; font-weight: 800; color: {'#EF4444' if priority_summary['high_count'] > 0 else '#10B981'};">
            {priority_summary['total_issues']}</div>
            <div style="color: #94A3B8; font-size: 0.75rem;">Total Issues</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ─── Column Role Override ───
    with st.expander("🏷️ Override Column Roles (affects impact scoring)", expanded=False):
        user_roles = render_column_roles(df, results["auto_roles"])

        if st.button("🔄 Re-score with Updated Roles", key="rescore_btn"):
            # Re-run scoring with user-overridden roles
            all_issues_raw = []
            for issue in scored_issues:
                raw_issue = {k: v for k, v in issue.items()
                             if k not in ("column_role", "column_importance",
                                          "affected_proportion", "deviation_severity",
                                          "impact_score", "priority", "rank")}
                all_issues_raw.append(raw_issue)

            scored_issues = score_all_issues(all_issues_raw, user_roles, df, len(df))
            priority_summary = get_priority_summary(scored_issues)
            st.success("✅ Issues re-scored with updated column roles!")
            st.rerun()

    # ─── Tabs ───
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Overview",
        "🔎 Issue Explorer",
        "📈 Visualizations",
        "🔍 Affected Records",
        "🏆 Priority Rankings",
    ])

    with tab1:
        render_overview_tab(
            df,
            results["dataset_summary"],
            results["profiles"],
            results["semantic_types"],
        )

    with tab2:
        render_issues_tab(scored_issues, df)

    with tab3:
        render_visualizations_tab(
            df,
            scored_issues,
            results["missing_analysis"],
            results["outlier_results"],
            results["profiles"],
            priority_summary,
        )

    with tab4:
        render_records_tab(
            df,
            scored_issues,
            results["exact_dup_result"],
            results["near_dup_result"],
        )

    with tab5:
        render_priority_tab(
            scored_issues,
            priority_summary,
            results["performance"],
            results.get("auto_roles", {}),
        )
