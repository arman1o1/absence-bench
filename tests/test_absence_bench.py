"""Unit tests for absence-bench generator, mock sweep, and HTML scaling report."""

from __future__ import annotations

from pathlib import Path

from absence_bench.cli import main
from absence_bench.generator import generate_absence_task


def test_generator_plants_exactly_one_missing_auth_guard() -> None:
    task = generate_absence_task(10_000, depth_fraction=0.5, seed=7)
    assert task.total_routes >= 10
    assert task.missing_route_name in task.prompt_text
    # Every route except one calls require_auth(request, ...), plus the header/footer mention
    guard_calls = task.prompt_text.count("require_auth(request, scope=")
    assert guard_calls == task.total_routes - 1


def test_cli_mock_scaling_sweep(tmp_path: Path) -> None:
    html_out = tmp_path / "bench.html"
    json_out = tmp_path / "bench.json"
    rc = main(["--scales", "8000,16000", "--mock", "--html-out", str(html_out), "--json-out", str(json_out)])
    assert rc == 0
    assert html_out.exists() and json_out.exists()
    assert "<svg" in html_out.read_text(encoding="utf-8")
