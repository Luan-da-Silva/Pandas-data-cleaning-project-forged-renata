"""Expose the public interface of the rainfall-data tokenizer.

Import :func:`tokenize` and :class:`TokenizeResult` from this module to
run the full data-cleaning pipeline without accessing internal
implementation details in ``core.py``.

Example
-------
>>> result = tokenize("data/messy_rainfall.csv")  # noqa: E501
>>> list(result.data.columns)
['Date', 'Region', 'Rainfall(mm)']
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Union

import pandas as pd

from .core import run_pipeline, save_outputs

__all__ = ["TokenizeResult", "tokenize"]


@dataclass
class TokenizeResult:
    """Encapsulate the output of a :func:`tokenize` call.

    Attributes
    ----------
    data : pandas.DataFrame
        Cleaned DataFrame with exactly three columns:

        * ``Date`` — ``datetime64[ns]``, one row per unique
          ``(Date, Region)`` pair, sorted chronologically.
        * ``Region`` — ``str``, title-cased (e.g. ``"North"``,
          ``"South"``).
        * ``Rainfall(mm)`` — ``float64``, comma-decimal strings
          normalised, missing values imputed with the column median.

    rows_dropped : int
        Number of input rows removed during the date-parsing step
        because they contained invalid or empty date strings (e.g.
        ``""`` or ``"junk_row"``).
    """

    data: pd.DataFrame
    rows_dropped: int


def tokenize(
    input_path: Union[str, Path],
    results_dir: Optional[Union[str, Path]] = None,
) -> TokenizeResult:
    """Clean and normalise a messy rainfall CSV dataset.

    Execute the full pipeline in sequence:

    1. **Text normalisation** — strip leading/trailing whitespace from
       every string column; title-case the ``Region`` column.
    2. **Date parsing** — parse the ``Date`` column with
       ``errors="coerce"``; drop rows whose date cannot be parsed.
    3. **Numeric normalisation** — replace comma decimals with dots,
       convert to ``float64``, impute ``NaN`` with the column median.
    4. **Deduplication** — drop duplicate ``(Date, Region)`` pairs,
       keep the first occurrence, sort chronologically.

    When *results_dir* is provided the function additionally writes
    three artefacts to that directory (creating it if necessary):
    ``cleaned_rainfall.csv``, ``summary.txt``, and ``quick_plot.png``.

    Parameters
    ----------
    input_path : str or pathlib.Path
        Path to the raw, messy CSV file. The file must contain at
        minimum the columns ``Date``, ``Rainfall(mm)``, and
        ``Region``.
    results_dir : str, pathlib.Path, or None, optional
        Directory for persisting cleaned outputs. Pass ``None``
        (default) to run in-memory only, skipping all file output.

    Returns
    -------
    TokenizeResult
        A :class:`TokenizeResult` containing the cleaned
        :class:`pandas.DataFrame` (``data``) and the number of rows
        dropped during date parsing (``rows_dropped``).

    Examples
    --------
    In-memory usage (no file output):

    >>> result = tokenize("data/messy_rainfall.csv")
    >>> list(result.data.columns)
    ['Date', 'Region', 'Rainfall(mm)']
    >>> result.rows_dropped
    4

    With output persistence:

    >>> result = tokenize("data/messy_rainfall.csv", results_dir="results/")
    >>> result.data.shape
    (2, 3)
    """
    cleaned, rows_dropped = run_pipeline(
        Path(input_path),
        results_dir=Path(results_dir) if results_dir is not None else None,
    )
    return TokenizeResult(data=cleaned, rows_dropped=rows_dropped)
