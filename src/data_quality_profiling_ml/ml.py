"""Reproducible synthetic wine quality physicochemical classification pipeline."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
from scipy import stats
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

BAND_NAMES = ("low", "medium", "high")


def feature_quality_correlations(features: np.ndarray, labels: np.ndarray, names: list[str]) -> list[dict[str, Any]]:
    """Spearman rank correlation (SciPy) between each chemical feature and the quality band."""
    rows = []
    for idx, name in enumerate(names):
        rho, p_value = stats.spearmanr(features[:, idx], labels)
        rows.append({"feature": name, "spearman_rho": round(float(rho), 4), "p_value": float(p_value)})
    return sorted(rows, key=lambda r: abs(r["spearman_rho"]), reverse=True)


def train_wine_quality_models(features: np.ndarray, labels: np.ndarray, names: list[str], seed: int = 42) -> dict[str, Any]:
    x_train, x_val, y_train, y_val = train_test_split(
        features, labels, test_size=0.25, random_state=seed, stratify=labels
    )
    models = {
        "logistic_regression": Pipeline(
            [("scale", StandardScaler()), ("clf", LogisticRegression(max_iter=2000, random_state=seed))]
        ),
        "random_forest": RandomForestClassifier(n_estimators=200, random_state=seed, n_jobs=1),
    }
    results: dict[str, Any] = {}
    fitted: dict[str, Any] = {}
    for name, model in models.items():
        model.fit(x_train, y_train)
        pred = model.predict(x_val)
        matrix = confusion_matrix(y_val, pred, labels=[0, 1, 2])
        results[name] = {
            "validation_accuracy": round(float(accuracy_score(y_val, pred)), 4),
            "validation_macro_f1": round(float(f1_score(y_val, pred, average="macro")), 4),
            "confusion_matrix": matrix.tolist(),
            "confusion_matrix_labels": list(BAND_NAMES),
        }
        fitted[name] = model

    forest = fitted["random_forest"]
    importance = sorted(
        (
            {"feature": n, "importance": round(float(v), 4)}
            for n, v in zip(names, forest.feature_importances_)
        ),
        key=lambda r: r["importance"],
        reverse=True,
    )
    best = max(results, key=lambda k: results[k]["validation_macro_f1"])
    return {
        "seed": seed,
        "train_rows": int(len(y_train)),
        "validation_rows": int(len(y_val)),
        "class_distribution": {BAND_NAMES[i]: int((labels == i).sum()) for i in range(3)},
        "models": results,
        "best_model": best,
        "feature_importance": importance,
        "feature_correlations": feature_quality_correlations(features, labels, names),
        "_fitted": fitted,
        "_validation": (x_val, y_val),
    }


def render_reports(result: dict[str, Any], out_dir: Path) -> list[str]:
    """Write confusion-matrix and feature-importance charts as Portable Network Graphics (PNG)."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[str] = []

    best = result["best_model"]
    matrix = np.array(result["models"][best]["confusion_matrix"])
    fig, ax = plt.subplots(figsize=(5.2, 4.4), dpi=140)
    im = ax.imshow(matrix, cmap="BuGn")
    ax.set_xticks(range(3), BAND_NAMES)
    ax.set_yticks(range(3), BAND_NAMES)
    ax.set_xlabel("Predicted quality band")
    ax.set_ylabel("Actual quality band")
    ax.set_title(f"Confusion Matrix — {best.replace('_', ' ').title()}")
    for i in range(3):
        for j in range(3):
            ax.text(j, i, str(matrix[i, j]), ha="center", va="center", color="#0F172A")
    fig.colorbar(im, ax=ax, fraction=0.046)
    fig.tight_layout()
    path = out_dir / "wine_confusion_matrix.png"
    fig.savefig(path)
    plt.close(fig)
    written.append(str(path))

    imp = result["feature_importance"][::-1]
    fig, ax = plt.subplots(figsize=(6.4, 4.6), dpi=140)
    ax.barh([r["feature"] for r in imp], [r["importance"] for r in imp], color="#0F766E")
    ax.set_xlabel("Random forest feature importance")
    ax.set_title("Wine Quality — Feature Importance")
    fig.tight_layout()
    path = out_dir / "wine_feature_importance.png"
    fig.savefig(path)
    plt.close(fig)
    written.append(str(path))
    return written


def public_result(result: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in result.items() if not k.startswith("_")}
