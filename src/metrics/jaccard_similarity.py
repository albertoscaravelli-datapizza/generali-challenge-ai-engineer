"""Mean Jaccard score (0–100), explicitly aligned by question ID."""

import math
import numbers
import re

import pandas as pd


def _dish_ids(value):
    if pd.isna(value) or value == "":
        return set()
    if isinstance(value, bool):
        raise ValueError("Dish IDs must be non-negative integers")
    if isinstance(value, numbers.Real):
        if not math.isfinite(value) or value < 0 or int(value) != value:
            raise ValueError("Dish IDs must be non-negative integers")
        return {int(value)}
    tokens = str(value).split(",")
    if not all(re.fullmatch(r"[0-9]+", token.strip()) for token in tokens):
        raise ValueError(f"Invalid dish ID list: {value!r}")
    return {int(token.strip()) for token in tokens}


def _indexed(frame, row_id_column_name, label):
    if row_id_column_name not in frame.columns or "result" not in frame.columns:
        raise ValueError(f"{label}: required columns {row_id_column_name!r} and 'result'")
    permitted = {row_id_column_name, "result"}
    if label == "solution":
        permitted.add("Usage")
    if set(frame.columns) - permitted:
        raise ValueError(f"{label}: unexpected columns")
    ids = frame[row_id_column_name]
    if ids.isna().any() or ids.astype(str).str.strip().eq("").any():
        raise ValueError(f"{label}: missing question ID")
    # The dtype may differ between CSVs loaded with pandas and in-memory DataFrames.
    keys = ids.map(str).str.strip()
    if keys.duplicated().any():
        raise ValueError(f"{label}: duplicate question ID")
    result = frame[["result"]].copy()
    result.index = keys
    return result


def compare_answers(solution: pd.DataFrame, submission: pd.DataFrame, row_id_column_name: str) -> list:
    """Return per-question comparisons without modifying the inputs.

    Both DataFrames must contain the same non-empty set of unique question
    IDs. Order does not matter. Empty answers are allowed as abstentions,
    following the convention described in the challenge instructions.
    """
    expected = _indexed(solution, row_id_column_name, "solution")
    actual = _indexed(submission, row_id_column_name, "submission")
    if expected.empty:
        raise ValueError("The reference solution is empty")
    if set(expected.index) != set(actual.index):
        raise ValueError("Submission question IDs do not match the reference solution")
    actual = actual.reindex(expected.index)
    comparisons = []
    for row_id in expected.index:
        target = _dish_ids(expected.at[row_id, "result"])
        predicted = _dish_ids(actual.at[row_id, "result"])
        union = target | predicted
        comparisons.append({
            "row_id": row_id,
            "expected_dish_ids": sorted(target),
            "submitted_dish_ids": sorted(predicted),
            "missing_dish_ids": sorted(target - predicted),
            "extra_dish_ids": sorted(predicted - target),
            "jaccard": len(target & predicted) / len(union) if union else 1.0,
        })
    return comparisons


def score(solution: pd.DataFrame, submission: pd.DataFrame, row_id_column_name: str) -> float:
    """Mean Jaccard score 0–100, using the per-question comparison metric."""
    comparisons = compare_answers(solution, submission, row_id_column_name)
    return sum(row["jaccard"] for row in comparisons) / len(comparisons) * 100
