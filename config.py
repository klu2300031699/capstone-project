"""
Configuration constants and thresholds for the
Automated Data Profiling & Analytical-Impact Prioritization Dashboard.
"""

# ─────────────────────────────────────────────
# File Upload Settings
# ─────────────────────────────────────────────
MAX_FILE_SIZE_MB = 500
SUPPORTED_EXTENSIONS = [".csv", ".xlsx", ".xls"]

# ─────────────────────────────────────────────
# Profiling Settings
# ─────────────────────────────────────────────
TOP_N_VALUES = 10  # Number of top frequent values to display
SAMPLE_SIZE_FOR_PATTERNS = 10000  # Max rows to sample for pattern analysis
CATEGORICAL_THRESHOLD = 50  # Max unique values to treat column as categorical

# ─────────────────────────────────────────────
# Outlier Detection Thresholds
# ─────────────────────────────────────────────
IQR_MULTIPLIER = 1.5          # Standard IQR fence multiplier
Z_SCORE_THRESHOLD = 3.0       # Z-score cutoff for outlier classification

# ─────────────────────────────────────────────
# Near-Duplicate Detection Settings
# ─────────────────────────────────────────────
SIMILARITY_THRESHOLD = 0.85   # Overall similarity threshold for near-duplicates
BLOCKING_KEY_LENGTH = 3       # Number of leading characters for blocking
MAX_PAIRS_TO_EVALUATE = 500000  # Safety cap on candidate pairs
NEAR_DUP_SAMPLE_SIZE = 10000   # Sample size for large datasets

# Similarity method per field type
STRING_SIMILARITY_METHOD = "token_sort_ratio"  # Options: ratio, partial_ratio, token_sort_ratio, token_set_ratio
NUMERIC_SIMILARITY_RANGE = 0.1  # 10% of range = max tolerable deviation

# ─────────────────────────────────────────────
# Format Inconsistency Detection
# ─────────────────────────────────────────────
DOMINANT_PATTERN_THRESHOLD = 0.6  # Minimum proportion to be considered "dominant"

# Common format patterns
FORMAT_PATTERNS = {
    "email": r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$",
    "phone_us": r"^\+?1?[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}$",
    "phone_intl": r"^\+?\d{1,4}[-.\s]?\(?\d{1,4}\)?[-.\s]?\d{3,10}$",
    "date_iso": r"^\d{4}-\d{2}-\d{2}$",
    "date_us": r"^\d{1,2}/\d{1,2}/\d{2,4}$",
    "date_eu": r"^\d{1,2}-\d{1,2}-\d{2,4}$",
    "zip_us": r"^\d{5}(-\d{4})?$",
    "url": r"^https?://[^\s]+$",
    "ip_address": r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$",
    "currency": r"^\$?\d+\.?\d{0,2}$",
    "percentage": r"^\d+\.?\d*%$",
}

# ─────────────────────────────────────────────
# Analytical Impact Scoring Weights
# ─────────────────────────────────────────────
IMPACT_WEIGHT_AFFECTED_PROPORTION = 0.35
IMPACT_WEIGHT_COLUMN_IMPORTANCE = 0.40
IMPACT_WEIGHT_DEVIATION_SEVERITY = 0.25

# Column role importance weights
COLUMN_ROLE_WEIGHTS = {
    "target": 1.0,              # Target/response variable
    "key_identifier": 0.9,      # Primary key, unique ID
    "business_critical": 0.8,   # Revenue, cost, critical metrics
    "feature": 0.6,             # Predictor / feature column
    "demographic": 0.5,         # Age, gender, location
    "metadata": 0.3,            # Timestamps, log info
    "auxiliary": 0.2,           # Notes, comments, descriptions
    "unknown": 0.5,             # Default for unclassified columns
}

# Priority classification thresholds
PRIORITY_HIGH_THRESHOLD = 0.7
PRIORITY_MEDIUM_THRESHOLD = 0.4
# Below PRIORITY_MEDIUM_THRESHOLD → LOW

# ─────────────────────────────────────────────
# Issue Type Definitions
# ─────────────────────────────────────────────
ISSUE_TYPES = {
    "missing_values": {
        "label": "Missing Values",
        "icon": "🔴",
        "description": "Null, NaN, or empty values in the dataset",
    },
    "exact_duplicates": {
        "label": "Exact Duplicates",
        "icon": "📋",
        "description": "Identical rows appearing multiple times",
    },
    "near_duplicates": {
        "label": "Near-Duplicates",
        "icon": "🔄",
        "description": "Records with high similarity that may represent the same entity",
    },
    "format_inconsistency": {
        "label": "Format Inconsistencies",
        "icon": "📝",
        "description": "Values that deviate from the dominant format pattern in their column",
    },
    "type_incompatibility": {
        "label": "Type Incompatibilities",
        "icon": "⚠️",
        "description": "Values that don't match the expected/inferred data type",
    },
    "outliers_iqr": {
        "label": "Outliers (IQR)",
        "icon": "📊",
        "description": "Values outside 1.5×IQR fences (robust, non-parametric method)",
    },
    "outliers_zscore": {
        "label": "Outliers (Z-Score)",
        "icon": "📈",
        "description": "Values with |Z| > 3.0 (parametric, assumes normality)",
    },
}

# ─────────────────────────────────────────────
# Dashboard Theme Colors
# ─────────────────────────────────────────────
COLORS = {
    "primary": "#6366F1",       # Indigo
    "secondary": "#8B5CF6",     # Violet
    "success": "#10B981",       # Emerald
    "warning": "#F59E0B",       # Amber
    "danger": "#EF4444",        # Red
    "info": "#3B82F6",          # Blue
    "high": "#EF4444",          # Red for high priority
    "medium": "#F59E0B",        # Amber for medium priority
    "low": "#10B981",           # Green for low priority
    "bg_dark": "#0F172A",       # Slate 900
    "bg_card": "#1E293B",       # Slate 800
    "text_primary": "#F8FAFC",  # Slate 50
    "text_secondary": "#94A3B8", # Slate 400
}
