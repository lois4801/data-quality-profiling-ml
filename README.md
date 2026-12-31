<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.svg">
  <img src="assets/hero-light.svg" alt="data-quality-profiling-ml — automated data quality profiling, rule validation, and wine quality classification" width="1000">
</picture>

<br/>

![Python](https://img.shields.io/badge/python-3.10%2B-0F766E?style=flat-square)
![Data](https://img.shields.io/badge/data-100%25%20synthetic-115E59?style=flat-square)
![Stack](https://img.shields.io/badge/stack-NumPy%20%7C%20SciPy%20%7C%20Matplotlib%20%7C%20scikit--learn-134E4A?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-334155?style=flat-square)

<p>Automated <strong>Data Quality (DQ)</strong> profiling, a configurable DQ rule validation engine, and a reproducible synthetic wine quality physicochemical <strong>Machine Learning (ML)</strong> classification pipeline built with NumPy, SciPy, Matplotlib, and scikit-learn.</p>

</div>

<img src="assets/divider.svg" alt="" width="100%">

> [!IMPORTANT]
> All customer-form records and wine chemistry measurements are generated synthetically with a fixed random seed. No real customer, employee, or laboratory data is included.

## What Is This Repository For? (Plain-English Overview)

Before anyone trusts a dashboard or a prediction, someone has to answer two questions: what does this data actually look like, and does it follow the rules the business depends on?

**`data-quality-profiling-ml`** answers both, then shows how clean numeric features support a classification model:

1. **Profiling reports:** for every column, the profiler reports inferred type, missing values, completeness, distinct values, uniqueness, minimum, maximum, mean, standard deviation, and the most common values. It also counts fully duplicated rows.
2. **DQ rule engine:** ten configurable rules check required fields, duplicate customer IDs, invalid email formats, employee ID format anomalies, out-of-range or invalid dates, review dates that precede signup dates, out-of-range spend, and accepted region values.
3. **Quality scores:** completeness and validity are combined into one overall DQ score.
4. **Wine quality classification:** synthetic physicochemical measurements (acidity, sugar, chlorides, sulfur dioxide, density, pH, sulphates, alcohol) are used to classify wine into low, medium, and high quality bands with Logistic Regression and Random Forest models.
5. **Explainability reports:** validation accuracy, macro F1, a confusion matrix, Random Forest feature importance, and SciPy Spearman rank correlations, exported as JSON and Portable Network Graphics (PNG) charts.

## Animated Workflow

<div align="center">
  <img src="assets/dq-ml-workflow.gif" alt="Data quality profiling, rule validation, and wine quality machine learning workflow" width="850">
</div>

**Plain-English Explanation:** Step 01 creates two synthetic datasets: customer form records with deliberately planted mistakes, and wine chemistry measurements. Step 02 profiles each column so missing values, duplicates, and unusual ranges become visible. Step 03 applies the DQ rules, such as "an email must look like an email" and "a customer ID must not repeat". Step 04 turns those results into completeness, validity, and overall quality scores. Step 05 trains and validates the wine quality models and produces the confusion matrix and feature-importance charts. The highlighted card shows the active step.

## DQ Rules

| Rule | Check | Severity |
|---|---|---|
| DQ-001 | Customer ID is present | Error |
| DQ-002 | Customer ID is unique | Error |
| DQ-003 | Email address is present | Error |
| DQ-004 | Email address has a valid format | Error |
| DQ-005 | Employee ID matches `EMP` followed by four digits | Error |
| DQ-006 | Region is present | Warning |
| DQ-007 | Signup date is a valid date between 2020-01-01 and 2026-12-31 | Error |
| DQ-008 | Last review date is on or after the signup date | Error |
| DQ-009 | Annual spend is between 0 and 100,000 | Error |
| DQ-010 | Region is one of the accepted values | Warning |

## Quick Start

```bash
pip install -r requirements.txt
pip install -e ".[dev]"
pytest -v --tb=short
python -m data_quality_profiling_ml --out reports
```

Charts are written to `reports/wine_confusion_matrix.png` and `reports/wine_feature_importance.png`.

## Repository Layout

| Path | Purpose |
|---|---|
| `src/data_quality_profiling_ml/schemas.py` | Rule, result, column profile, and report contracts |
| `src/data_quality_profiling_ml/generator.py` | Deterministic synthetic customer and wine datasets |
| `src/data_quality_profiling_ml/profiling.py` | Column and dataset profiling |
| `src/data_quality_profiling_ml/rules.py` | DQ rule engine and quality scores |
| `src/data_quality_profiling_ml/ml.py` | Wine quality training, validation, and chart generation |
| `src/data_quality_profiling_ml/cli.py` | Command-line interface |
| `tests/` | Unit and integration tests |

## Design Decisions, Tradeoffs & Known Limitations

- **Profiling and rules are separate:** profiling describes the data without judging it; rules encode what is acceptable. This keeps descriptive statistics from being confused with pass/fail checks.
- **Blank values are handled once:** format and range rules skip blanks, while `not_null` rules own completeness, so one missing email is not counted as several different failures.
- **Reproducible ML:** fixed seeds for data generation, the train/validation split, and both models make metrics repeatable in CI.
- **Known scope boundary:** the wine dataset is synthetic and designed to contain a learnable signal. Its accuracy is not a claim about any public wine quality benchmark.

## Scoped Pull Request History

| PR | Branch | Scope |
|---|---|---|
| #1 | `feat/core-schemas` | DQ rule, result, profile, and report contracts + unit tests |
| #2 | `feat/core-engine` | Synthetic generators, profiling engine, DQ rule engine, wine quality ML pipeline |
| #3 | `feat/cli-and-reporting` | Command-line interface, JSON report, confusion matrix and feature-importance charts |
| #4 | `docs/animated-readme-and-architecture` | Dark/Light animated SVG hero banners, studio-grade animated GIF, and this README |
