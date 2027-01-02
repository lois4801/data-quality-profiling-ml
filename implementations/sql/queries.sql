-- Evaluation & Quality Gate Queries (data-quality-profiling-ml)
SELECT dataset_name, f1_score, p95_latency_ms, gate_passed
FROM dataset_quality_profiles
ORDER BY f1_score DESC;

SELECT gate_passed, COUNT(*) AS runs, ROUND(AVG(f1_score), 3) AS avg_f1
FROM dataset_quality_profiles
GROUP BY gate_passed;

SELECT ROUND(MAX(p95_latency_ms), 2) AS worst_p95_ms, ROUND(AVG(null_rate), 4) AS avg_null_rate
FROM dataset_quality_profiles;
