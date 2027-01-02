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
---

## Multi-Language Proof Suite

This repository is part of a **37-repository polyglot open-source engineering suite** spanning 7 production languages and infrastructure stacks. Explore the full [AI Engineering Proof Hub](https://github.com/lois4801/ai-engineering-proof-hub) or jump directly to native flagship repositories:

| Language / Stack | Flagship Repository | Focus Area |
| :--- | :--- | :--- |
| **Python** | [ai-systems-engineering-capstone-kit](https://github.com/lois4801/ai-systems-engineering-capstone-kit) | Unified 6-role AI, ML, Gen AI, Agentic, SWE & FDE primitives |
| **TypeScript** | [ts-agentic-streaming-sdk-kit](https://github.com/lois4801/ts-agentic-streaming-sdk-kit) | SSE/NDJSON streaming, incremental PII redaction & HITL tool sandbox |
| **Go** | [go-ai-gateway-rate-limiter](https://github.com/lois4801/go-ai-gateway-rate-limiter) | Race-free sharded rate limiter, failover router & idempotency middleware |
| **Java 21** | [java-enterprise-ai-workflow-engine](https://github.com/lois4801/java-enterprise-ai-workflow-engine) | Immutable DAG Saga orchestrator, tenant RBAC & SHA-256 audit ledger |
| **C# / .NET 8** | [dotnet-ai-adapter-kit](https://github.com/lois4801/dotnet-ai-adapter-kit) | Enterprise .NET AI provider adapter, circuit breaker & escalation hooks |
| **SQL / dbt** | [sql-dbt-data-quality-kit](https://github.com/lois4801/sql-dbt-data-quality-kit) | ELT runner, data quality gates & dbt staging/mart schema tests |
| **Terraform HCL** | [multicloud-ai-terraform-iac](https://github.com/lois4801/multicloud-ai-terraform-iac) | Multi-cloud AI infrastructure, budget guardrails & policy-as-code |
