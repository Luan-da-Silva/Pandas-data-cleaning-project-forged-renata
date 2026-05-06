"""Core data-cleaning pipeline extracted from the tokenizer notebook.

Logic is preserved as-is from
notebooks/tokenizer/pandas_data_cleaning_exercise.ipynb.
Colab-specific path resolution has been replaced with explicit
function parameters.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional, Tuple

import pandas as pd


def generate_messy_data(output_path: Path) -> pd.DataFrame:
    """Generate the synthetic messy rainfall dataset used for testing."""
    rows = [
        {"Date": "2024-01-01", "Rainfall(mm)": " 12.5 ", "Region": "North", "Note": "ok"},
        {"Date": "01/02/2024", "Rainfall(mm)": "NaN", "Region": "south", "Note": "error"},
        {"Date": "2024/01/03", "Rainfall(mm)": "15.0", "Region": "EAST", "Note": "ok"},
        {"Date": "", "Rainfall(mm)": "", "Region": "West", "Note": "missing"},
        {"Date": "2024-01-05", "Rainfall(mm)": "20,3", "Region": "north", "Note": "ok"},
        {"Date": "junk_row", "Rainfall(mm)": "junk_value", "Region": "??", "Note": "not needed"},
        {"Date": "2024-01-05", "Rainfall(mm)": "20,3", "Region": "north", "Note": "ok"},  # duplicate
    ]
    raw_df = pd.DataFrame(rows)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    raw_df.to_csv(output_path, index=False)
    return raw_df


def clean_text_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Strip whitespace and title-case the Region column."""
    obj_cols = df.select_dtypes(include="object").columns
    for c in obj_cols:
        df[c] = df[c].astype(str).str.strip()
    if "Region" in df.columns:
        df["Region"] = df["Region"].str.title()
    return df


def parse_dates(
    df: pd.DataFrame,
    col: str = "Date",
) -> Tuple[pd.DataFrame, int]:
    """Parse a date column, coercing errors to NaT and dropping invalid rows."""
    parsed_col = col + "_parsed"
    df[parsed_col] = pd.to_datetime(df[col], errors="coerce")
    before = len(df)
    df = df[df[parsed_col].notna()].copy()
    after = len(df)
    return df, before - after


def normalize_numeric(
    df: pd.DataFrame,
    source_col: str = "Rainfall(mm)",
    target_col: str = "Rainfall_norm",
) -> pd.DataFrame:
    """Normalize a numeric column: replace comma decimals, cast to float, impute median."""
    df[target_col] = (
        df[source_col]
        .astype(str)
        .str.replace(",", ".", regex=False)
        .str.replace(" ", "", regex=False)
    )
    df[target_col] = pd.to_numeric(df[target_col], errors="coerce")
    median_val = df[target_col].median(skipna=True)
    df[target_col] = df[target_col].fillna(median_val)
    return df


def deduplicate(
    df: pd.DataFrame,
    date_col: str = "Date_parsed",
    region_col: str = "Region",
    value_col: str = "Rainfall_norm",
) -> pd.DataFrame:
    """Drop duplicate rows and return a tidy, sorted DataFrame."""
    df = df.drop_duplicates(subset=[date_col, region_col])
    clean = df.loc[:, [date_col, region_col, value_col]].rename(
        columns={date_col: "Date", value_col: "Rainfall(mm)"}
    )
    clean = clean.sort_values(["Date", region_col]).reset_index(drop=True)
    return clean


def save_outputs(clean: pd.DataFrame, results_dir: Path) -> None:
    """Persist cleaned CSV, summary TXT, and a sanity PNG plot."""
    import matplotlib  # local import to keep backend setting scoped
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    results_dir = Path(results_dir)
    results_dir.mkdir(parents=True, exist_ok=True)

    clean.to_csv(results_dir / "cleaned_rainfall.csv", index=False)

    summary_txt = clean.describe(include="all").to_string()
    (results_dir / "summary.txt").write_text(summary_txt, encoding="utf-8")

    plt.figure(figsize=(7, 4))
    for region, sub in clean.groupby("Region"):
        plt.plot(sub["Date"], sub["Rainfall(mm)"], marker="o", label=region)
    plt.title("Rainfall Over Time (cleaned)")
    plt.xlabel("Date")
    plt.ylabel("Rainfall (mm)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(results_dir / "quick_plot.png", dpi=160)
    plt.close()


def run_pipeline(
    input_path: Path,
    results_dir: Optional[Path] = None,
) -> Tuple[pd.DataFrame, int]:
    """Execute the full cleaning pipeline and return (clean_df, rows_dropped)."""
    df = pd.read_csv(input_path)
    df = clean_text_columns(df)
    df, rows_dropped = parse_dates(df, col="Date")
    df = normalize_numeric(df, source_col="Rainfall(mm)", target_col="Rainfall_norm")
    clean = deduplicate(
        df,
        date_col="Date_parsed",
        region_col="Region",
        value_col="Rainfall_norm",
    )
    if results_dir is not None:
        save_outputs(clean, results_dir)
    return clean, rows_dropped
