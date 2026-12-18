"""Jaccard medio (0–100), con allineamento esplicito per ID della domanda."""

import math
import numbers
import re

import pandas as pd


def _dish_ids(value):
    if pd.isna(value) or value == "":
        return set()
    if isinstance(value, bool):
        raise ValueError("Gli ID dei piatti devono essere interi non negativi")
    if isinstance(value, numbers.Real):
        if not math.isfinite(value) or value < 0 or int(value) != value:
            raise ValueError("Gli ID dei piatti devono essere interi non negativi")
        return {int(value)}
    tokens = str(value).split(",")
    if not all(re.fullmatch(r"[0-9]+", token.strip()) for token in tokens):
        raise ValueError(f"Lista di ID dei piatti non valida: {value!r}")
    return {int(token.strip()) for token in tokens}


def _indexed(frame, row_id_column_name, label):
    if row_id_column_name not in frame.columns or "result" not in frame.columns:
        raise ValueError(f"{label}: colonne richieste {row_id_column_name!r} e 'result'")
    permitted = {row_id_column_name, "result"}
    if label == "solution":
        permitted.add("Usage")
    if set(frame.columns) - permitted:
        raise ValueError(f"{label}: colonne non previste")
    ids = frame[row_id_column_name]
    if ids.isna().any() or ids.astype(str).str.strip().eq("").any():
        raise ValueError(f"{label}: ID domanda mancante")
    # Il dtype può differire tra CSV caricati con pandas e DataFrame già in memoria.
    keys = ids.map(str).str.strip()
    if keys.duplicated().any():
        raise ValueError(f"{label}: ID domanda duplicato")
    result = frame[["result"]].copy()
    result.index = keys
    return result


def compare_answers(solution: pd.DataFrame, submission: pd.DataFrame, row_id_column_name: str) -> list:
    """Restituisce il confronto per domanda, senza modificare gli input.

    Entrambi i DataFrame devono contenere lo stesso insieme, non vuoto, di ID
    domanda univoci. L'ordine è irrilevante. Le risposte vuote restano ammesse dal
    motore come astensione, secondo la convenzione descritta nella traccia.
    """
    expected = _indexed(solution, row_id_column_name, "solution")
    actual = _indexed(submission, row_id_column_name, "submission")
    if expected.empty:
        raise ValueError("La soluzione di riferimento è vuota")
    if set(expected.index) != set(actual.index):
        raise ValueError("Gli ID domanda della submission non corrispondono alla soluzione")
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
    """Jaccard medio 0–100: stessa metrica del confronto per domanda."""
    comparisons = compare_answers(solution, submission, row_id_column_name)
    return sum(row["jaccard"] for row in comparisons) / len(comparisons) * 100
