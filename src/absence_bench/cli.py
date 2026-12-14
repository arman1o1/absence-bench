"""CLI for absence-bench."""

from __future__ import annotations

import argparse

from . import __version__
from .runner import DEFAULT_BASE_URL, DEFAULT_MODEL, run_scaling_sweep, write_benchmark_report


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="absence-bench", description="4M-token Global Absence Detection Benchmark.")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    p.add_argument("--scales", default="128000,512000,1000000,2000000", help="Comma-separated target token scales")
    p.add_argument("--depth", type=float, default=0.62, help="Relative depth (0..1) of missing handler")
    p.add_argument("--reasoning", choices=["low", "medium", "high", "max"], default="low")
    p.add_argument("--model", default=DEFAULT_MODEL)
    p.add_argument("--base-url", default=DEFAULT_BASE_URL)
    p.add_argument("--html-out", default="absence_bench_report.html")
    p.add_argument("--json-out", default=None)
    p.add_argument("--mock", action="store_true")
    args = p.parse_args(argv)

    scales = [int(x.strip()) for x in args.scales.split(",") if x.strip()]
    results = run_scaling_sweep(
        scales,
        base_url=args.base_url,
        model=args.model,
        reasoning_effort=args.reasoning,
        depth_fraction=args.depth,
        mock=args.mock,
    )
    out = write_benchmark_report(results, args.model, args.html_out, args.json_out)
    for r in results:
        print(
            f"[{ 'PASS' if r.passed else 'FAIL' }] {r.actual_prompt_tokens:>10,} tok | "
            f"{r.total_routes:>5} routes | {r.latency_seconds:>5.1f}s | ${r.cost_usd:.4f} | expected={r.expected_handler}"
        )
    print(f"Report written to: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
