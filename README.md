# 🔍 DataScope Pro — Automated Data Profiling & Analytical-Impact Prioritization Dashboard

**Capstone Project — Batch 46**
*Data Science & Big Data Analytics*

---

## 📋 Project Overview

DataScope Pro is an automated data profiling system that accepts CSV and Excel files and performs comprehensive quality analysis. It identifies data issues, scores their analytical impact, and prioritizes them to help analysts focus on problems that matter most.

### Key Features

| Feature | Description |
|---------|-------------|
| **Automated Profiling** | Schema, data types, completeness, uniqueness, statistical characteristics |
| **Missing Value Analysis** | Column-level, row-level, and cross-column correlation patterns |
| **Duplicate Detection** | Exact duplicates and near-duplicate records via fuzzy matching |
| **Format Inconsistency** | Pattern-based detection of format deviations |
| **Type Incompatibility** | Mixed-type columns and coercion failures |
| **Outlier Detection** | IQR (robust) and Z-score (parametric) methods |
| **Impact Scoring** | Weighted composite formula: affected proportion × column importance × deviation severity |
| **Priority Classification** | High / Medium / Low based on analytical impact |
| **Interactive Dashboard** | Streamlit-powered with Plotly visualizations |

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- pip

### Installation

```bash
# Clone or navigate to project directory
cd cp

# Install dependencies
pip install -r requirements.txt
```

### Generate Test Datasets

```bash
python data/generate_datasets.py
```

This generates three evaluation datasets:
- `sales_dataset.csv` (~120K records)
- `survey_dataset.csv` (~50K records)
- `sensor_dataset.csv` (~150K records)

### Run the Dashboard

```bash
streamlit run app.py
```

Open your browser at `http://localhost:8501`

---

## 🏗️ Architecture

```
Input (CSV/Excel)
    ↓
Schema Validation & Type Inference
    ↓
┌──────────────────────────────────┐
│  Data Profiling Engine           │
│  ├─ Column-level statistics      │
│  ├─ Missing value analysis       │
│  ├─ Duplicate detection          │
│  ├─ Near-duplicate detection     │
│  ├─ Format inconsistency check   │
│  ├─ Type incompatibility check   │
│  └─ Outlier detection (IQR/Z)   │
└──────────────────────────────────┘
    ↓
┌──────────────────────────────────┐
│  Impact Scoring Engine           │
│  ├─ Column importance weights    │
│  ├─ Affected record proportion   │
│  ├─ Deviation severity scoring   │
│  └─ Priority classification      │
└──────────────────────────────────┘
    ↓
Streamlit Dashboard (5 tabs)
```

---

## 🧮 Algorithms

### Impact Scoring Formula

```
Impact Score = w1 × AffectedProportion + w2 × ColumnImportance + w3 × DeviationSeverity
```

- **w1 (Affected Proportion)**: 0.35 — ratio of affected records to total
- **w2 (Column Importance)**: 0.40 — role-based weight (target=1.0, key=0.9, business=0.8, etc.)
- **w3 (Deviation Severity)**: 0.25 — how far issue deviates from expected values

### Near-Duplicate Detection

1. **Normalize** comparable fields (lowercase, strip, clean)
2. **Block** by shared attribute prefix (reduces O(N²))
3. **Compute** field-level similarity (Jaro-Winkler, Token Sort Ratio)
4. **Aggregate** weighted overall similarity score
5. **Classify** if score > threshold (default: 0.85)

### Outlier Detection

- **IQR Method**: Fences at Q1 - 1.5×IQR and Q3 + 1.5×IQR (robust, non-parametric)
- **Z-Score Method**: Flag if |Z| > 3.0 (parametric, assumes normality)

---

## 📁 Project Structure

```
cp/
├── app.py                          # Main Streamlit entry point
├── requirements.txt                # Dependencies
├── config.py                       # Configuration & thresholds
├── README.md                       # This file
├── core/                           # Core analysis engines
│   ├── profiler.py                 # Column-level profiling
│   ├── missing_analyzer.py         # Missing value detection
│   ├── duplicate_detector.py       # Exact & near-duplicate detection
│   ├── format_checker.py           # Format inconsistency detection
│   ├── type_checker.py             # Type incompatibility detection
│   ├── outlier_detector.py         # IQR & Z-score outlier detection
│   └── impact_scorer.py            # Analytical impact scoring
├── utils/                          # Utilities
│   ├── data_loader.py              # File loading & validation
│   ├── text_normalizer.py          # Text cleaning & normalization
│   └── performance_tracker.py      # Timing & resource tracking
├── ui/                             # Dashboard UI components
│   ├── sidebar.py                  # File upload & settings
│   ├── overview_tab.py             # Dataset overview
│   ├── issues_tab.py               # Issue explorer
│   ├── visualizations_tab.py       # Charts & visualizations
│   ├── records_tab.py              # Affected records drill-down
│   └── priority_tab.py             # Priority rankings
└── data/                           # Evaluation datasets
    └── generate_datasets.py        # Dataset generator script
```

---

## 📊 Evaluation

The system is evaluated using three datasets with both naturally occurring and synthetically introduced quality problems:

1. **Sales Dataset** (~120K records): Transactions with missing prices, duplicate orders, format-inconsistent dates, outlier amounts
2. **Survey Dataset** (~50K records): Responses with missing fields, near-duplicate respondents, inconsistent scales
3. **Sensor Dataset** (~150K records): IoT readings with missing timestamps, duplicate readings, outlier measurements

### Metrics Tracked
- Processing time per operation
- Memory usage
- Detection effectiveness (issues found)
- Scalability across dataset sizes

---

## 🛠️ Technology Stack

| Component | Technology |
|-----------|-----------|
| Dashboard | Streamlit |
| Data Processing | Pandas, NumPy |
| Visualizations | Plotly |
| Fuzzy Matching | rapidfuzz |
| Statistics | SciPy |
| Performance | psutil |

---

*Capstone Project — Batch 46 — Data Science & Big Data Analytics*
