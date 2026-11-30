# pandas-data-cleaning-toolkit

Reusable pandas cleaning helpers, derived from the cleaning work in my
Contracts Finder analysis (`uk-public-contracts-sme-analysis`) — the
supplier-name normalisation, currency parsing and outlier handling that
analysis needed. Built in November 2026.

## Functions

| Function | What it does |
|---|---|
| `clean_supplier_name(name)` | Normalises whitespace/punctuation and legal suffixes: `Plc`/`PLC`/`plc` → `PLC`, `Ltd`/`Limited` → `Ltd`. |
| `parse_currency(value)` | `"£1,234.56"` → `1234.56`; also handles `£1.96bn`, `£2.5m`, `£750k`. Returns `None` when unparseable. |
| `parse_duration(value)` | `"2 years"`, `"18 months"`, `"3y"` → years as a float. |
| `deduplicate_records(df, subset=None)` | Drops duplicate rows; returns `(cleaned_df, rows_removed)`. |
| `flag_outliers(series)` | IQR method — flags values outside Q1 − 1.5·IQR / Q3 + 1.5·IQR. |

## Example

```python
import pandas as pd
from cleaning import clean_supplier_name, parse_currency, flag_outliers

df = pd.DataFrame({
    "supplier": ["Softcat Plc", "SOFTcat plc", "Acme Ltd."],
    "value": ["£1,200", "£1.96bn", "£300"],
})
df["supplier"] = df["supplier"].map(clean_supplier_name)
df["value_gbp"] = df["value"].map(parse_currency)
df["is_outlier"] = flag_outliers(df["value_gbp"])
```

## Tests

```bash
pip install -r requirements.txt
python -m pytest tests/ -v
```

10 tests.
