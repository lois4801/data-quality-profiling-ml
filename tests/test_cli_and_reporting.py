import json

from data_quality_profiling_ml.cli import main, run
from data_quality_profiling_ml.schemas import Severity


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
