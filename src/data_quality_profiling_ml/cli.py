"""Command-line interface for profiling, DQ rules, and wine quality classification."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .generator import generate_customer_records, generate_wine_quality
from .ml import public_result, render_reports, train_wine_quality_models
from .profiling import profile_dataset
from .rules import default_customer_rules, quality_scores, run_rules


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dq-profiling-ml",
        description="Profile synthetic data, validate Data Quality (DQ) rules, and classify synthetic wine quality.",
    )
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", default=None, help="Optional output folder for JSON reports and charts.")
    parser.add_argument("--skip-charts", action="store_true")
    parser.add_argument("--format", choices=["json", "summary"], default="summary")
    return parser


def run(seed: int = 42, out: str | None = None, skip_charts: bool = False) -> dict:
    records = generate_customer_records(seed=seed)
    profile = profile_dataset(records, dataset="synthetic_customer_records")
    rule_results = run_rules(default_customer_rules(), records)
    scores = quality_scores(rule_results, profile.overall_completeness_pct)

    features, labels, names = generate_wine_quality(seed=seed)
    ml = train_wine_quality_models(features, labels, names, seed=seed)
    charts: list[str] = []
    if out and not skip_charts:
        charts = render_reports(ml, Path(out))

    payload = {
        "synthetic": True,
        "seed": seed,
        "profiling": profile.to_dict(),
        "rule_results": [
            {k: v for k, v in r.to_dict().items() if k != "failed_row_indexes"} | {"failed_row_sample": r.failed_row_indexes[:5]}
            for r in rule_results
        ],
        "quality_scores": scores,
        "wine_quality_ml": public_result(ml),
        "charts": charts,
    }
    if out:
        out_dir = Path(out)
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "dq_ml_report.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    payload = run(seed=args.seed, out=args.out, skip_charts=args.skip_charts)
    if args.format == "json":
        json.dump(payload, sys.stdout, indent=2)
        sys.stdout.write("\n")
    else:
        p = payload["profiling"]
        print(f"Profiled {p['row_count']} synthetic rows across {p['column_count']} columns")
        print(f"Overall completeness: {p['overall_completeness_pct']}%")
        print(f"Quality scores: {payload['quality_scores']}")
        for r in payload["rule_results"]:
            print(f"  {r['rule_id']} {r['rule_type']:<20} {r['column']:<18} failed={r['rows_failed']}")
        ml = payload["wine_quality_ml"]
        best = ml["best_model"]
        print(f"Best wine model: {best} macro F1={ml['models'][best]['validation_macro_f1']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
