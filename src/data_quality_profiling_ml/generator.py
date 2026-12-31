"""Deterministic synthetic datasets: customer records with planted DQ defects and wine chemistry."""

from __future__ import annotations

import random
from datetime import date, timedelta

import numpy as np

FIRST = ("alex", "jordan", "sam", "riley", "casey", "morgan", "taylor", "quinn", "avery", "drew")
LAST = ("hart", "sloan", "mercer", "ellison", "rowan", "bennett", "calloway", "frost")
REGIONS = ("Atlantic", "Central", "Pacific", "Northern")


def generate_customer_records(seed: int = 42, rows: int = 600) -> list[dict[str, str]]:
    """Synthetic customer / workforce form records with planted quality defects."""
    rng = random.Random(seed)
    records: list[dict[str, str]] = []
    start = date(2024, 1, 1)
    for i in range(1, rows + 1):
        first, last = rng.choice(FIRST), rng.choice(LAST)
        signup = start + timedelta(days=rng.randint(0, 700))
        review = signup + timedelta(days=rng.randint(1, 60))
        records.append(
            {
                "customer_id": f"CUST{i:05d}",
                "employee_id": f"EMP{rng.randint(1, 80):04d}",
                "email": f"{first}.{last}{i}@example.com",
                "region": rng.choice(REGIONS),
                "signup_date": signup.isoformat(),
                "last_review_date": review.isoformat(),
                "annual_spend": f"{rng.uniform(50, 5000):.2f}",
                "satisfaction_score": str(rng.randint(1, 10)),
            }
        )

    # Planted defects (deterministic indexes)
    defect_idx = rng.sample(range(rows), 48)
    for j, idx in enumerate(defect_idx):
        kind = j % 8
        rec = records[idx]
        if kind == 0:
            rec["email"] = rec["email"].replace("@", "_at_")  # invalid email
        elif kind == 1:
            rec["email"] = ""  # missing required attribute
        elif kind == 2:
            rec["employee_id"] = "E-" + rec["employee_id"][3:]  # employee ID anomaly
        elif kind == 3:
            rec["signup_date"] = "2099-01-15"  # future / out-of-range date
        elif kind == 4:
            rec["last_review_date"] = "2023-01-01"  # review before signup
        elif kind == 5:
            rec["region"] = ""  # missing attribute
        elif kind == 6:
            rec["annual_spend"] = "-25.00"  # out-of-range numeric
        elif kind == 7 and idx > 0:
            rec["customer_id"] = records[idx - 1]["customer_id"]  # duplicate ID
    return records


WINE_FEATURES = (
    "fixed_acidity",
    "volatile_acidity",
    "citric_acid",
    "residual_sugar",
    "chlorides",
    "free_sulfur_dioxide",
    "total_sulfur_dioxide",
    "density",
    "ph",
    "sulphates",
    "alcohol",
)


def generate_wine_quality(seed: int = 42, rows: int = 1500) -> tuple[np.ndarray, np.ndarray, list[str]]:
    """Synthetic physicochemical wine measurements and a 3-band quality label.

    Bands: 0 = low (quality <= 4), 1 = medium (5-6), 2 = high (>= 7).
    The label depends on alcohol, volatile acidity, sulphates, and citric acid plus noise,
    so a classifier can learn a real but imperfect signal.
    """
    rng = np.random.default_rng(seed)
    fixed_acidity = rng.normal(8.3, 1.7, rows).clip(4.5, 15.5)
    volatile_acidity = rng.normal(0.53, 0.18, rows).clip(0.1, 1.6)
    citric_acid = rng.normal(0.27, 0.19, rows).clip(0.0, 1.0)
    residual_sugar = rng.lognormal(0.8, 0.6, rows).clip(0.9, 15.5)
    chlorides = rng.lognormal(-2.1, 0.3, rows).clip(0.01, 0.6)
    free_so2 = rng.normal(30, 10, rows).clip(1, 72)
    total_so2 = (free_so2 * rng.uniform(2.5, 4.5, rows) + rng.normal(0, 15, rows)).clip(6, 290)
    density = (0.995 + 0.003 * (fixed_acidity - 8) / 8 - 0.002 * (rng.normal(10.4, 1.1, rows) - 10) + rng.normal(0, 0.001, rows)).clip(0.990, 1.004)
    ph = rng.normal(3.31, 0.15, rows).clip(2.7, 4.0)
    sulphates = rng.normal(0.66, 0.17, rows).clip(0.3, 2.0)
    alcohol = rng.normal(10.4, 1.1, rows).clip(8.0, 14.9)

    score = (
        1.15 * (alcohol - 10.4)
        - 2.6 * (volatile_acidity - 0.53)
        + 1.6 * (sulphates - 0.66)
        + 0.9 * (citric_acid - 0.27)
        - 1.2 * (chlorides - 0.09) * 5
        + rng.normal(0, 0.9, rows)
    )
    labels = np.where(score < -1.1, 0, np.where(score > 1.25, 2, 1))
    features = np.column_stack(
        [fixed_acidity, volatile_acidity, citric_acid, residual_sugar, chlorides, free_so2, total_so2, density, ph, sulphates, alcohol]
    )
    return np.round(features, 4), labels.astype(int), list(WINE_FEATURES)
