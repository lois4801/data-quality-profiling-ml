from data_quality_profiling_ml.generator import generate_customer_records, generate_wine_quality
from data_quality_profiling_ml.profiling import profile_column, profile_dataset
from data_quality_profiling_ml.rules import default_customer_rules, evaluate_rule, quality_scores, run_rules
from data_quality_profiling_ml.schemas import DqRule, RuleType, Severity


def test_generate_customer_records_deterministic():
    r1 = generate_customer_records(seed=42, rows=200)
    r2 = generate_customer_records(seed=42, rows=200)
    assert r1 == r2 and len(r1) == 200


def test_generate_wine_quality_shapes_match():
    feats, labels, names = generate_wine_quality(seed=7, rows=60)
    assert len(feats) == 60 and len(labels) == 60 and len(names) > 0


def test_profile_column_counts_nulls_and_distinct():
    prof = profile_column("age", [25, 30, None, 25, 40])
    assert prof.missing_count == 1
    assert prof.distinct_count == 3


def test_profile_dataset_returns_column_profiles():
    recs = generate_customer_records(seed=3, rows=200)
    rep = profile_dataset(recs, dataset="customers")
    assert rep.row_count == 200
    assert len(rep.columns) > 0


def test_default_customer_rules_execute_and_score():
    recs = generate_customer_records(seed=5, rows=200)
    results = run_rules(default_customer_rules(), recs)
    assert len(results) > 0
    scores = quality_scores(results, completeness_pct=95.0)
    assert isinstance(scores, dict)


def test_custom_not_null_rule_flags_missing_values():
    sev = list(Severity)[0]
    rule = DqRule(rule_id="req_id", column="id", rule_type=RuleType.NOT_NULL, severity=sev, params={}, description="Required id")
    res = evaluate_rule(rule, [{"id": 1}, {"id": None}, {"id": 3}])
    assert res.rows_failed == 1 and res.pass_rate_pct < 100.0


def test_profile_column_all_nulls_handles_gracefully():
    prof = profile_column("empty_col", [None, None, None])
    assert prof.missing_count == 3 and prof.completeness_pct == 0.0


def test_profile_dataset_empty_records():
    rep = profile_dataset([], dataset="empty")
    assert rep.row_count == 0
