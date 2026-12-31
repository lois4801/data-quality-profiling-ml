"""Automated Data Quality (DQ) profiling reports."""

from __future__ import annotations

from collections import Counter
from typing import Any

import numpy as np

from .schemas import ColumnProfile, ProfilingReport


def _is_missing(value: Any) -> bool:
    return value is None or (isinstance(value, str) and value.strip() == "")


def _as_float(value: Any) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def profile_column(column: str, values: list[Any]) -> ColumnProfile:
    row_count = len(values)
    present = [v for v in values if not _is_missing(v)]
    missing = row_count - len(present)
    numeric = [_as_float(v) for v in present]
    is_numeric = bool(present) and all(n is not None for n in numeric)
    distinct = len({str(v) for v in present})
    counts = Counter(str(v) for v in present).most_common(3)
    profile = ColumnProfile(
        column=column,
        inferred_type="numeric" if is_numeric else ("empty" if not present else "text"),
        row_count=row_count,
        missing_count=missing,
        completeness_pct=round(100.0 * len(present) / row_count, 2) if row_count else 0.0,
        distinct_count=distinct,
        uniqueness_pct=round(100.0 * distinct / len(present), 2) if present else 0.0,
        top_values=[{"value": v, "count": c} for v, c in counts],
    )
    if is_numeric:
        arr = np.array(numeric, dtype=float)
        profile.minimum = float(arr.min())
        profile.maximum = float(arr.max())
        profile.mean = round(float(arr.mean()), 4)
        profile.std_dev = round(float(arr.std(ddof=1)), 4) if arr.size > 1 else 0.0
    elif present:
        profile.minimum = min(str(v) for v in present)
        profile.maximum = max(str(v) for v in present)
    return profile


def profile_dataset(records: list[dict[str, Any]], dataset: str = "dataset") -> ProfilingReport:
    if not records:
        return ProfilingReport(dataset, 0, 0, 0, 0.0, [])
    columns = list(records[0].keys())
    profiles = [profile_column(c, [r.get(c) for r in records]) for c in columns]
    seen: set[tuple] = set()
    duplicates = 0
    for r in records:
        key = tuple(str(r.get(c, "")) for c in columns)
        if key in seen:
            duplicates += 1
        seen.add(key)
    overall = round(sum(p.completeness_pct for p in profiles) / len(profiles), 2)
    return ProfilingReport(
        dataset=dataset,
        row_count=len(records),
        column_count=len(columns),
        duplicate_row_count=duplicates,
        overall_completeness_pct=overall,
        columns=profiles,
    )
