"""Configurable Data Quality (DQ) rule validation engine."""

from __future__ import annotations

import re
from datetime import date
from typing import Any

from .profiling import _is_missing
from .schemas import DqRule, RuleResult, RuleType

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
EMPLOYEE_ID_RE = re.compile(r"^EMP\d{4}$")


def _parse_date(value: Any) -> date | None:
    try:
        return date.fromisoformat(str(value).strip())
    except (TypeError, ValueError):
        return None


def evaluate_rule(rule: DqRule, records: list[dict[str, Any]]) -> RuleResult:
    rule.validate()
    failed: list[int] = []
    values = [r.get(rule.column) for r in records]

    if rule.rule_type is RuleType.UNIQUE:
        seen: dict[str, int] = {}
        for idx, v in enumerate(values):
            if _is_missing(v):
                continue
            key = str(v)
            if key in seen:
                failed.append(idx)
            else:
                seen[key] = idx
    else:
        for idx, record in enumerate(records):
            v = record.get(rule.column)
            if rule.rule_type is RuleType.NOT_NULL:
                if _is_missing(v):
                    failed.append(idx)
            elif _is_missing(v):
                # Format/range rules skip blanks; completeness is covered by not_null rules.
                continue
            elif rule.rule_type is RuleType.EMAIL_FORMAT:
                if not EMAIL_RE.match(str(v).strip()):
                    failed.append(idx)
            elif rule.rule_type is RuleType.EMPLOYEE_ID_FORMAT:
                if not EMPLOYEE_ID_RE.match(str(v).strip()):
                    failed.append(idx)
            elif rule.rule_type is RuleType.DATE_RANGE:
                parsed = _parse_date(v)
                lo = _parse_date(rule.params.get("min", "1900-01-01"))
                hi = _parse_date(rule.params.get("max", "2999-12-31"))
                if parsed is None or (lo and parsed < lo) or (hi and parsed > hi):
                    failed.append(idx)
            elif rule.rule_type is RuleType.DATE_ORDER:
                left = _parse_date(v)
                right = _parse_date(record.get(rule.params["other_column"]))
                if left is None or right is None or right < left:
                    failed.append(idx)
            elif rule.rule_type is RuleType.NUMERIC_RANGE:
                try:
                    num = float(v)
                except (TypeError, ValueError):
                    failed.append(idx)
                    continue
                if num < float(rule.params.get("min", float("-inf"))) or num > float(rule.params.get("max", float("inf"))):
                    failed.append(idx)
            elif rule.rule_type is RuleType.ACCEPTED_VALUES:
                if str(v) not in {str(x) for x in rule.params["values"]}:
                    failed.append(idx)

    checked = len(records)
    pass_rate = round(100.0 * (checked - len(failed)) / checked, 2) if checked else 100.0
    return RuleResult(
        rule_id=rule.rule_id,
        column=rule.column,
        rule_type=rule.rule_type.value,
        severity=rule.severity.value,
        rows_checked=checked,
        rows_failed=len(failed),
        failed_row_indexes=failed,
        pass_rate_pct=pass_rate,
    )


def run_rules(rules: list[DqRule], records: list[dict[str, Any]]) -> list[RuleResult]:
    return [evaluate_rule(rule, records) for rule in rules]


def quality_scores(results: list[RuleResult], completeness_pct: float) -> dict[str, float]:
    """Validity = share of rule checks passed; overall DQ score blends completeness and validity."""
    total_checked = sum(r.rows_checked for r in results)
    total_failed = sum(r.rows_failed for r in results)
    validity = round(100.0 * (total_checked - total_failed) / total_checked, 2) if total_checked else 100.0
    overall = round(0.5 * completeness_pct + 0.5 * validity, 2)
    return {"completeness_pct": completeness_pct, "validity_pct": validity, "overall_dq_score": overall}


def default_customer_rules() -> list[DqRule]:
    from .schemas import Severity

    return [
        DqRule("DQ-001", "customer_id", RuleType.NOT_NULL, description="Customer ID is required"),
        DqRule("DQ-002", "customer_id", RuleType.UNIQUE, description="Customer ID must be unique"),
        DqRule("DQ-003", "email", RuleType.NOT_NULL, description="Email address is required"),
        DqRule("DQ-004", "email", RuleType.EMAIL_FORMAT, description="Email address must match a valid format"),
        DqRule("DQ-005", "employee_id", RuleType.EMPLOYEE_ID_FORMAT, description="Employee ID must match EMP####"),
        DqRule("DQ-006", "region", RuleType.NOT_NULL, Severity.WARNING, description="Region should be populated"),
        DqRule("DQ-007", "signup_date", RuleType.DATE_RANGE, params={"min": "2020-01-01", "max": "2026-12-31"}, description="Signup date must fall in range"),
        DqRule("DQ-008", "signup_date", RuleType.DATE_ORDER, params={"other_column": "last_review_date"}, description="Last review cannot precede signup"),
        DqRule("DQ-009", "annual_spend", RuleType.NUMERIC_RANGE, params={"min": 0, "max": 100000}, description="Annual spend must be non-negative"),
        DqRule("DQ-010", "region", RuleType.ACCEPTED_VALUES, Severity.WARNING, params={"values": ["Atlantic", "Central", "Pacific", "Northern"]}, description="Region must be a known value"),
    ]
