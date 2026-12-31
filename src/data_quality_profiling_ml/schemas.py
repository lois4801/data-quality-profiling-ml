"""Typed contracts for Data Quality (DQ) profiling and rule validation."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any


class RuleType(str, Enum):
    NOT_NULL = "not_null"
    UNIQUE = "unique"
    EMAIL_FORMAT = "email_format"
    EMPLOYEE_ID_FORMAT = "employee_id_format"
    DATE_RANGE = "date_range"
    DATE_ORDER = "date_order"
    NUMERIC_RANGE = "numeric_range"
    ACCEPTED_VALUES = "accepted_values"


class Severity(str, Enum):
    ERROR = "error"
    WARNING = "warning"


@dataclass(frozen=True)
class DqRule:
    rule_id: str
    column: str
    rule_type: RuleType
    severity: Severity = Severity.ERROR
    params: dict[str, Any] = field(default_factory=dict)
    description: str = ""

    def validate(self) -> None:
        if not self.rule_id or not self.column:
            raise ValueError("rule_id and column are required")
        if not isinstance(self.rule_type, RuleType):
            raise ValueError("rule_type must be a RuleType")
        if self.rule_type is RuleType.DATE_ORDER and "other_column" not in self.params:
            raise ValueError("date_order requires params.other_column")
        if self.rule_type is RuleType.ACCEPTED_VALUES and not self.params.get("values"):
            raise ValueError("accepted_values requires params.values")


@dataclass
class RuleResult:
    rule_id: str
    column: str
    rule_type: str
    severity: str
    rows_checked: int
    rows_failed: int
    failed_row_indexes: list[int]
    pass_rate_pct: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ColumnProfile:
    column: str
    inferred_type: str
    row_count: int
    missing_count: int
    completeness_pct: float
    distinct_count: int
    uniqueness_pct: float
    minimum: Any = None
    maximum: Any = None
    mean: float | None = None
    std_dev: float | None = None
    top_values: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ProfilingReport:
    dataset: str
    row_count: int
    column_count: int
    duplicate_row_count: int
    overall_completeness_pct: float
    columns: list[ColumnProfile]

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        return data
