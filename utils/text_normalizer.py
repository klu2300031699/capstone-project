"""
Text Normalizer — utility functions for text cleaning and normalization.
Used primarily by the near-duplicate detection module.
"""

import re
import pandas as pd
import numpy as np


def normalize_text(text: str) -> str:
    """
    Normalize a text string for comparison:
    - Convert to lowercase
    - Remove leading/trailing whitespace
    - Collapse multiple spaces
    - Remove punctuation
    """
    if pd.isna(text) or text is None:
        return ""
    text = str(text).lower().strip()
    text = re.sub(r"[^\w\s]", "", text)       # Remove punctuation
    text = re.sub(r"\s+", " ", text).strip()   # Collapse whitespace
    return text


def normalize_phone(phone: str) -> str:
    """Normalize phone number to digits only."""
    if pd.isna(phone) or phone is None:
        return ""
    return re.sub(r"[^\d]", "", str(phone))


def normalize_email(email: str) -> str:
    """Normalize email: lowercase, strip spaces."""
    if pd.isna(email) or email is None:
        return ""
    return str(email).lower().strip()


def normalize_date(date_str: str) -> str:
    """Attempt to parse and normalize a date string to ISO format."""
    if pd.isna(date_str) or date_str is None:
        return ""
    try:
        parsed = pd.to_datetime(str(date_str), infer_datetime_format=True)
        return parsed.strftime("%Y-%m-%d")
    except Exception:
        return str(date_str).strip()


def extract_pattern(value: str) -> str:
    """
    Extract an abstract pattern from a string value.
    E.g., "2024-01-15" → "DDDD-DD-DD"
         "john@email.com" → "LLLL@LLLLL.LLL"
         "(555) 123-4567" → "(DDD) DDD-DDDD"
    """
    if pd.isna(value) or value is None:
        return ""
    value = str(value)
    pattern = ""
    for char in value:
        if char.isdigit():
            pattern += "D"
        elif char.isalpha():
            pattern += "L"
        elif char == " ":
            pattern += " "
        else:
            pattern += char
    # Collapse repeated patterns
    pattern = re.sub(r"D+", lambda m: f"D{{{len(m.group())}}}", pattern)
    pattern = re.sub(r"L+", lambda m: f"L{{{len(m.group())}}}", pattern)
    return pattern


def normalize_series(series: pd.Series) -> pd.Series:
    """Apply text normalization to an entire pandas Series."""
    return series.apply(normalize_text)


def compute_numeric_similarity(val1: float, val2: float, value_range: float) -> float:
    """
    Compute similarity between two numeric values.
    Returns a value between 0 and 1.
    """
    if pd.isna(val1) or pd.isna(val2) or value_range == 0:
        return 0.0
    diff = abs(val1 - val2)
    similarity = max(0.0, 1.0 - (diff / value_range))
    return similarity


def compute_date_similarity(date1: str, date2: str, max_days: int = 365) -> float:
    """
    Compute similarity between two date strings.
    Returns a value between 0 and 1.
    """
    try:
        d1 = pd.to_datetime(date1)
        d2 = pd.to_datetime(date2)
        day_diff = abs((d1 - d2).days)
        return max(0.0, 1.0 - (day_diff / max_days))
    except Exception:
        return 0.0
