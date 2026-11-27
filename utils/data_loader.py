"""
Data Loader — handles CSV/Excel file ingestion with validation.
Validates file size, extension, and schema before returning a DataFrame.
"""

import pandas as pd
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config


def validate_file(uploaded_file) -> tuple[bool, str]:
    """Validate uploaded file extension and size."""
    filename = uploaded_file.name
    ext = os.path.splitext(filename)[1].lower()

    if ext not in config.SUPPORTED_EXTENSIONS:
        return False, f"Unsupported file type '{ext}'. Supported: {', '.join(config.SUPPORTED_EXTENSIONS)}"

    # Check file size (Streamlit UploadedFile has .size attribute)
    size_mb = uploaded_file.size / (1024 * 1024)
    if size_mb > config.MAX_FILE_SIZE_MB:
        return False, f"File too large ({size_mb:.1f} MB). Maximum: {config.MAX_FILE_SIZE_MB} MB"

    return True, "File is valid"


def load_dataframe(uploaded_file) -> tuple[pd.DataFrame | None, str]:
    """
    Load an uploaded file into a pandas DataFrame.
    Returns (DataFrame, status_message).
    """
    filename = uploaded_file.name
    ext = os.path.splitext(filename)[1].lower()

    try:
        if ext == ".csv":
            # Try multiple encodings
            for encoding in ["utf-8", "latin-1", "cp1252", "iso-8859-1"]:
                try:
                    uploaded_file.seek(0)
                    df = pd.read_csv(uploaded_file, encoding=encoding, low_memory=False)
                    return df, f"Successfully loaded CSV ({len(df):,} rows × {len(df.columns)} columns)"
                except UnicodeDecodeError:
                    continue
            return None, "Could not decode file with any supported encoding"

        elif ext in [".xlsx", ".xls"]:
            uploaded_file.seek(0)
            engine = "openpyxl" if ext == ".xlsx" else "xlrd"
            df = pd.read_excel(uploaded_file, engine=engine)
            return df, f"Successfully loaded Excel ({len(df):,} rows × {len(df.columns)} columns)"

        else:
            return None, f"Unsupported file extension: {ext}"

    except Exception as e:
        return None, f"Error loading file: {str(e)}"


def get_schema_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Generate a schema summary DataFrame with column info."""
    schema = pd.DataFrame({
        "Column": df.columns,
        "Pandas Type": df.dtypes.astype(str).values,
        "Non-Null Count": df.count().values,
        "Null Count": df.isnull().sum().values,
        "Null %": (df.isnull().sum() / len(df) * 100).round(2).values,
        "Unique Count": df.nunique().values,
        "Unique %": (df.nunique() / len(df) * 100).round(2).values,
        "Sample Value": [df[col].dropna().iloc[0] if df[col].dropna().shape[0] > 0 else "N/A" for col in df.columns],
    })
    return schema


def infer_semantic_types(df: pd.DataFrame) -> dict:
    """
    Infer semantic types for each column.
    Returns dict: {column_name: semantic_type}
    Semantic types: numeric, categorical, datetime, boolean, text, identifier
    """
    type_map = {}

    for col in df.columns:
        series = df[col].dropna()
        if len(series) == 0:
            type_map[col] = "unknown"
            continue

        pandas_type = str(df[col].dtype)

        # Check boolean
        if pandas_type == "bool" or set(series.unique()).issubset({True, False, 0, 1, "True", "False", "true", "false", "yes", "no", "Yes", "No"}):
            type_map[col] = "boolean"
            continue

        # Check datetime
        if "datetime" in pandas_type:
            type_map[col] = "datetime"
            continue

        # Try to parse as datetime
        if pandas_type == "object":
            try:
                sample = series.head(100)
                parsed = pd.to_datetime(sample, infer_datetime_format=True, errors="coerce")
                if parsed.notna().mean() > 0.8:
                    type_map[col] = "datetime"
                    continue
            except Exception:
                pass

        # Check numeric
        if pd.api.types.is_numeric_dtype(series):
            n_unique = series.nunique()
            if n_unique <= config.CATEGORICAL_THRESHOLD and n_unique / len(series) < 0.05:
                type_map[col] = "categorical"
            else:
                type_map[col] = "numeric"
            continue

        # Check if it's an identifier (high uniqueness)
        if pandas_type == "object":
            uniqueness_ratio = series.nunique() / len(series)
            if uniqueness_ratio > 0.95:
                type_map[col] = "identifier"
                continue

        # Check categorical vs text
        if pandas_type == "object":
            n_unique = series.nunique()
            avg_length = series.astype(str).str.len().mean()

            if n_unique <= config.CATEGORICAL_THRESHOLD:
                type_map[col] = "categorical"
            elif avg_length > 50:
                type_map[col] = "text"
            else:
                type_map[col] = "categorical"
            continue

        type_map[col] = "unknown"

    return type_map
