"""Reusable pandas data-cleaning helpers.

Derived from the cleaning work in the Contracts Finder analysis
(uk-public-contracts-sme-analysis): normalising supplier names, parsing
currency strings and durations, deduplicating awards and flagging outliers.
Built November 2026.
"""
import re

import pandas as pd


def clean_supplier_name(name):
    """Normalise a company/supplier name.

    Strips whitespace, collapses internal whitespace, removes trailing
    punctuation, and normalises legal suffixes (Plc/PLC/plc, Ltd/LTD/ltd,
    Limited) to a consistent form. Returns "" for missing values.
    """
    if name is None or (isinstance(name, float) and pd.isna(name)):
        return ""
    text = re.sub(r"\s+", " ", str(name)).strip().rstrip(".,;")
    text = re.sub(r"\b(plc|p\.l\.c\.)$", "PLC", text, flags=re.IGNORECASE)
    text = re.sub(r"\b(ltd|l\.t\.d\.)$", "Ltd", text, flags=re.IGNORECASE)
    text = re.sub(r"\blimited$", "Ltd", text, flags=re.IGNORECASE)
    return text


def parse_currency(value):
    """Parse a money string/number to a float of pounds.

    Handles "£1,234.56", "1234", "£1.96bn", "£2.5m", "£750k" and plain
    numbers. Returns None for missing/unparseable input. "bn"/"m"/"k"
    are billions/millions/thousands.
    """
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip().replace("£", "").replace(",", "").lower()
    if not text:
        return None
    multiplier = 1.0
    for suffix, mult in (("bn", 1e9), ("m", 1e6), ("k", 1e3)):
        if text.endswith(suffix):
            multiplier = mult
            text = text[: -len(suffix)]
            break
    try:
        return float(text) * multiplier
    except ValueError:
        return None


def parse_duration(value):
    """Parse a duration to years (float).

    Accepts numbers (assumed years), "2 years", "18 months", "36 months",
    "3y", "6m". Returns None for missing/unparseable input.
    """
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip().lower()
    match = re.match(r"([0-9]*\.?[0-9]+)\s*(years?|yrs?|y|months?|m)?$", text)
    if not match:
        return None
    number, unit = float(match.group(1)), match.group(2) or "y"
    if unit.startswith("m"):
        return number / 12.0
    return number


def deduplicate_records(df, subset=None):
    """Drop exact duplicate rows (optionally on `subset` columns).

    Returns (deduplicated DataFrame, number of rows removed).
    """
    before = len(df)
    cleaned = df.drop_duplicates(subset=subset, keep="first").reset_index(drop=True)
    return cleaned, before - len(cleaned)


def flag_outliers(series, method="iqr"):
    """Flag outliers in a numeric Series.

    Currently supports the IQR method (values outside Q1 - 1.5*IQR or
    Q3 + 1.5*IQR). Returns a boolean Series, True = outlier.
    """
    if method != "iqr":
        raise ValueError(f"unknown method: {method!r}")
    numeric = pd.to_numeric(series, errors="coerce")
    q1, q3 = numeric.quantile(0.25), numeric.quantile(0.75)
    iqr = q3 - q1
    return (numeric < q1 - 1.5 * iqr) | (numeric > q3 + 1.5 * iqr)
