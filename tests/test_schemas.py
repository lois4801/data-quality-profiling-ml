import pytest

from data_quality_profiling_ml.schemas import DqRule, RuleType


def test_rule_contract_requires_other_column_for_date_order():
    with pytest.raises(ValueError):
        DqRule("R", "signup_date", RuleType.DATE_ORDER).validate()


def test_rule_contract_requires_ids():
    with pytest.raises(ValueError):
        DqRule("", "email", RuleType.NOT_NULL).validate()


def test_accepted_values_requires_values():
    with pytest.raises(ValueError):
        DqRule("R", "region", RuleType.ACCEPTED_VALUES).validate()


def test_valid_rule_passes():
    DqRule("DQ-004", "email", RuleType.EMAIL_FORMAT).validate()
