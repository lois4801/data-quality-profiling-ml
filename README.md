<div align="center">

<img src="assets/hero-banner.svg" alt="data-quality-profiling-ml — Linen Chalk & Botanical Sage" width="1000">

<br/>

[![CI](https://github.com/lois4801/data-quality-profiling-ml/actions/workflows/ci.yml/badge.svg?style=flat-square)](https://github.com/lois4801/data-quality-profiling-ml/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-F4F7F4?style=flat-square&labelColor=2D6A4F)
![Dependencies](https://img.shields.io/badge/dependencies-NumPy%20%2B%20SciPy-1E293B?style=flat-square)
![Tests](https://img.shields.io/badge/tests-22%20passing-10B981?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-334155?style=flat-square)

<p><strong>Data Quality Profiling & ML Validation</strong> — Automated column profiling, declarative data quality rule evaluation, composite quality scoring, and downstream ML sensitivity validation.</p>

</div>

---

## 1. Architecture & Workflow Visuals

### Visual 1: Dq Ml Workflow

<div align="center">
  <img src="assets/dq-ml-workflow.gif" alt="data-quality-profiling-ml — Dq Ml Workflow" width="940">
</div>

**What this visual shows and why it matters:** Traces raw tabular records through Automated Column Profiling, Declarative Quality Rules, Composite Scoring, and Downstream ML Model Validation so data issues are caught before training.

---

## 2. Why This Matters

Silent upstream schema shifts, null spikes, and corrupt categorical values quietly degrade machine learning models long before training pipelines crash. This kit profiles every column, evaluates severity-ranked data quality rules, and quantifies downstream ML feature correlation and model impact.

---

## 3. Module & Capability Matrix

| Module | Core Primitives | Guarantees & Failure Modes Handled |
| --- | --- | --- |
| `profiling.py` | profile_column, profile_dataset | Infers types, completeness, uniqueness, min/max/mean/std, and top values across records |
| `rules.py` | evaluate_rule, run_rules, quality_scores | Not-null, uniqueness, range, and pattern checks with composite quality scoring |
| `ml.py` | feature_quality_correlations, train_wine_quality_models | Connects data hygiene directly to model accuracy and feature stability |
| `generator.py / cli.py` | Synthetic generators & dq-profiling-ml CLI | Seed-deterministic datasets and automated JSON/report CLI |

---

## 4. Quickstart & Runnable Walkthrough

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
dq-profiling-ml --skip-charts
```

---

## Multi-Language Implementations (TypeScript, Go, Java, C, C# / .NET 8 & SQLite SQL)

Alongside the primary Python package in `src/`, this repository includes native, zero-dependency domain implementations of **Dataset Completeness, IQR Outlier & Quality Gate Profiler** under `implementations/` so engineering teams can adopt or benchmark the same core logic across polyglot stacks:

| Language / Runtime | Directory | Run / Verification Command |
| :--- | :--- | :--- |
| **TypeScript (Node 24)** | `implementations/typescript/` | `node --test implementations/typescript/index.test.ts` |
| **Go (1.21+)** | `implementations/go/` | `cd implementations/go && go test -v ./...` |
| **Java (21 LTS)** | `implementations/java/` | `cd implementations/java && javac CoreEngine.java CoreEngineTest.java && java CoreEngineTest` |
| **C (C11 / GCC)** | `implementations/c/` | `gcc -std=c11 -Wall -Wextra -Werror implementations/c/core.c implementations/c/test_core.c -lm -o /tmp/test_core && /tmp/test_core` |
| **C# / .NET 8 (xUnit)** | `implementations/csharp/` | `dotnet test implementations/csharp/CoreEngine.csproj` |
| **SQLite SQL** | `implementations/sql/` | `python3 -c "import sqlite3; c=sqlite3.connect(':memory:'); c.executescript(open('implementations/sql/schema.sql').read()); print('SQLite schema & seed OK')"` |

---

## 5. Verification & Quality Summary

| Check | Status | Details |
| --- | --- | --- |
| Automated Test Suite | Passing (`22` tests) | Covers core paths, boundary conditions, failure/recovery, adversarial inputs, and CLI smoke tests |
| Visual Identity | Bespoke Luxury Theme | `Linen Chalk & Botanical Sage` animated SVG hero (`assets/hero-banner.svg`) + animated workflow visual(s) |
| Runtime Footprint | `NumPy + SciPy` | Deterministic, local-first execution with reproducible seeds |
| Security & IP Hygiene | Verified (`0` leaks) | Zero secrets, zero private URLs, zero external credentials — see [`SECURITY.md`](SECURITY.md) |

---

## 6. Security & Scope Boundary

This repository is strictly a **standalone, synthetic open-source reference kit** designed for reproducible engineering verification, architecture evaluation, and CI testing. It contains **no production credentials, no private endpoints, and no proprietary application internals**. See [`SECURITY.md`](SECURITY.md) for responsible disclosure guidelines and [`LICENSE`](LICENSE) for MIT licensing terms.
