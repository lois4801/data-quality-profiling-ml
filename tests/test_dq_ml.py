import json
from pathlib import Path

import numpy as np
import pytest

from data_quality_profiling_ml import (
    DqRule,
    RuleType,
    __version__,
    default_customer_rules,
    generate_customer_records,
    generate_wine_quality,
    profile_dataset,
    quality_scores,
    run_rules,
    train_wine_quality_models,
)
from data_quality_profiling_ml.cli import main, run
from data_quality_profiling_ml.rules import evaluate_rule
from data_quality_profiling_ml.schemas import Severity


def test_version():
    assert __version__ == "0.1.0"


def test_customer_generator_is_deterministic():
    assert generate_customer_records(seed=5) == generate_customer_records(seed=5)
    assert len(generate_customer_records(seed=5, rows=100)) == 100


def test_profile_detects_missing_values_and_types():
    records = generate_customer_records(seed=42)
    report = profile_dataset(records, "customers")
    assert report.row_count == 600
    email = next(c for c in report.columns if c.column == "email")
    assert email.missing_count > 0
    spend = next(c for c in report.columns if c.column == "annual_spend")
    assert spend.inferred_type == "numeric"
    assert spend.mean is not None
    assert 0 < report.overall_completeness_pct < 100


def test_profile_empty_dataset():
    report = profile_dataset([], "empty")
    assert report.row_count == 0 and report.columns == []


def test_email_rule_flags_invalid_formats():
    records = [
        {"email": "alex.hart@example.com"},
        {"email": "alex.hart_at_example.com"},
        {"email": "bad@domain"},
        {"email": ""},
    ]
    result = evaluate_rule(DqRule("R", "email", RuleType.EMAIL_FORMAT), records)
    assert result.rows_failed == 2
    assert result.failed_row_indexes == [1, 2]


def test_unique_rule_flags_duplicate_ids():
    records = [{"customer_id": "A"}, {"customer_id": "B"}, {"customer_id": "A"}]
    result = evaluate_rule(DqRule("R", "customer_id", RuleType.UNIQUE), records)
    assert result.failed_row_indexes == [2]


def test_employee_id_and_date_rules():
    records = [
        {"employee_id": "EMP0001", "signup_date": "2025-01-01", "last_review_date": "2025-02-01"},
        {"employee_id": "E-0002", "signup_date": "2099-01-01", "last_review_date": "2024-01-01"},
        {"employee_id": "EMP0003", "signup_date": "not-a-date", "last_review_date": "2025-01-01"},
    ]
    emp = evaluate_rule(DqRule("R1", "employee_id", RuleType.EMPLOYEE_ID_FORMAT), records)
    rng = evaluate_rule(DqRule("R2", "signup_date", RuleType.DATE_RANGE, params={"min": "2020-01-01", "max": "2026-12-31"}), records)
    order = evaluate_rule(DqRule("R3", "signup_date", RuleType.DATE_ORDER, params={"other_column": "last_review_date"}), records)
    assert emp.failed_row_indexes == [1]
    assert rng.failed_row_indexes == [1, 2]
    assert 1 in order.failed_row_indexes and 2 in order.failed_row_indexes


def test_rule_contract_validation():
    with pytest.raises(ValueError):
        DqRule("R", "signup_date", RuleType.DATE_ORDER).validate()
    with pytest.raises(ValueError):
        DqRule("", "email", RuleType.NOT_NULL).validate()


def test_default_rules_find_planted_defects():
    records = generate_customer_records(seed=42)
    results = run_rules(default_customer_rules(), records)
    by_id = {r.rule_id: r for r in results}
    assert len(results) == 10
    assert by_id["DQ-002"].rows_failed > 0  # duplicate IDs
    assert by_id["DQ-004"].rows_failed > 0  # invalid emails
    assert by_id["DQ-005"].rows_failed > 0  # employee ID anomalies
    scores = quality_scores(results, profile_dataset(records).overall_completeness_pct)
    assert 0 < scores["validity_pct"] < 100
    assert 0 < scores["overall_dq_score"] < 100


def test_wine_generator_shapes_and_bands():
    x, y, names = generate_wine_quality(seed=42, rows=300)
    assert x.shape == (300, 11)
    assert len(names) == 11
    assert set(np.unique(y)).issubset({0, 1, 2})
    x2, y2, _ = generate_wine_quality(seed=42, rows=300)
    assert np.array_equal(x, x2) and np.array_equal(y, y2)


def test_wine_models_are_reproducible_and_better_than_chance():
    x, y, names = generate_wine_quality(seed=42)
    a = train_wine_quality_models(x, y, names, seed=42)
    b = train_wine_quality_models(x, y, names, seed=42)
    assert a["models"] == b["models"]
    best = a["models"][a["best_model"]]
    assert best["validation_accuracy"] > 0.55
    assert len(best["confusion_matrix"]) == 3
    assert a["feature_importance"][0]["importance"] >= a["feature_importance"][-1]["importance"]
    top_corr = {r["feature"] for r in a["feature_correlations"][:3]}
    assert "alcohol" in top_corr or "volatile_acidity" in top_corr


def test_cli_writes_json_and_charts(tmp_path, capsys):
    code = main(["--out", str(tmp_path), "--format", "json"])
    assert code == 0
    payload = json.loads((tmp_path / "dq_ml_report.json").read_text())
    assert payload["synthetic"] is True
    assert (tmp_path / "wine_confusion_matrix.png").stat().st_size > 1000
    assert (tmp_path / "wine_feature_importance.png").stat().st_size > 1000
    printed = json.loads(capsys.readouterr().out)
    assert printed["quality_scores"] == payload["quality_scores"]


def test_run_skip_charts(tmp_path):
    payload = run(seed=1, out=str(tmp_path), skip_charts=True)
    assert payload["charts"] == []
    assert Severity.WARNING.value == "warning"
