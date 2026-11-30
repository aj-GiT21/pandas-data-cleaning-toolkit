"""Tests for cleaning.py."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pandas as pd
import pytest

from cleaning import (
    clean_supplier_name, deduplicate_records, flag_outliers,
    parse_currency, parse_duration,
)


def test_clean_supplier_name_suffixes():
    assert clean_supplier_name("Softcat Plc") == "Softcat PLC"
    assert clean_supplier_name("ACME ltd") == "ACME Ltd"
    assert clean_supplier_name("Widgets Limited") == "Widgets Ltd"


def test_clean_supplier_name_whitespace_and_punctuation():
    assert clean_supplier_name("  Foo   Bar Ltd. ") == "Foo Bar Ltd"
    assert clean_supplier_name(None) == ""
    assert clean_supplier_name(float("nan")) == ""


def test_parse_currency_plain_and_formatted():
    assert parse_currency("£1,234.56") == 1234.56
    assert parse_currency(500) == 500.0
    assert parse_currency("£750") == 750.0


def test_parse_currency_suffixes():
    assert parse_currency("£1.96bn") == 1_960_000_000.0
    assert parse_currency("£2.5m") == 2_500_000.0
    assert parse_currency("£750k") == 750_000.0


def test_parse_currency_bad_input():
    assert parse_currency(None) is None
    assert parse_currency("not money") is None
    assert parse_currency("") is None


def test_parse_duration_units():
    assert parse_duration("2 years") == 2.0
    assert parse_duration("18 months") == 1.5
    assert parse_duration("36 months") == 3.0
    assert parse_duration(3) == 3.0
    assert parse_duration("3y") == 3.0


def test_parse_duration_bad_input():
    assert parse_duration(None) is None
    assert parse_duration("sometime") is None


def test_deduplicate_records():
    df = pd.DataFrame({"a": [1, 1, 2], "b": ["x", "x", "y"]})
    cleaned, removed = deduplicate_records(df)
    assert removed == 1 and len(cleaned) == 2
    cleaned2, removed2 = deduplicate_records(df, subset=["a"])
    assert removed2 == 1


def test_flag_outliers_iqr():
    series = pd.Series([10, 11, 12, 11, 10, 12, 11, 500])
    flags = flag_outliers(series)
    assert bool(flags.iloc[-1]) is True
    assert flags.iloc[:-1].sum() == 0


def test_flag_outliers_unknown_method():
    with pytest.raises(ValueError):
        flag_outliers(pd.Series([1, 2, 3]), method="zscore")
