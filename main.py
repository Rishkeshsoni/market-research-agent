"""
Multi-Agent Market Research & Report Generator — Main Entry Point.

Usage:
    python main.py --query "Tech Sector Q3 Analysis"

Orchestrates the CrewAI hierarchical crew, compiles the PDF report,
and writes execution benchmarks to benchmarks.json.
"""

import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone

import pandas as pd
from dotenv import load_dotenv

# Ensure project root is on sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from crew.crew import run_crew
from crew.tools import calculate_financial_metrics
from pdf_compiler import compile_pdf


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Multi-Agent Market Research & Report Generator"
    )
    parser.add_argument(
        "--query",
        type=str,
        required=True,
        help="Market research query to investigate (e.g. 'Tech Sector Q3 Analysis')",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="output/market_report.pdf",
        help="Output path for the generated PDF report",
    )
    parser.add_argument(
        "--csv",
        type=str,
        default="data/sample_metrics.csv",
        help="Path to the CSV file with financial metrics",
    )
    return parser.parse_args()


def run_benchmarked(func, label: str, benchmarks: dict, *args, **kwargs):
    """Run a function and record its execution time in the benchmarks dict."""
    print(f"\n{'='*60}")
    print(f"▶ Starting: {label}")
    print(f"{'='*60}\n")

    start = time.time()
    try:
        result = func(*args, **kwargs)
        elapsed = time.time() - start
        benchmarks["tasks"].append({
            "task": label,
            "status": "success",
            "duration_seconds": round(elapsed, 2),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })
        print(f"\n✅ Completed: {label} ({elapsed:.2f}s)")
        return result
    except Exception as e:
        elapsed = time.time() - start
        benchmarks["tasks"].append({
            "task": label,
            "status": "failed",
            "duration_seconds": round(elapsed, 2),
            "error": str(e),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })
        print(f"\n❌ Failed: {label} ({elapsed:.2f}s) — {e}")
        raise


def save_benchmarks(benchmarks: dict, path: str = "benchmarks.json"):
    """Save benchmarks to a JSON file."""
    benchmarks["total_duration_seconds"] = round(
        sum(t["duration_seconds"] for t in benchmarks["tasks"]), 2
    )
    benchmarks["completed_at"] = datetime.now(timezone.utc).isoformat()

    with open(path, "w", encoding="utf-8") as f:
        json.dump(benchmarks, f, indent=2)
    print(f"\n📊 Benchmarks saved to: {os.path.abspath(path)}")


def main():
    """Main entry point."""
    load_dotenv()
    args = parse_args()

    benchmarks = {
        "query": args.query,
        "started_at": datetime.now(timezone.utc).isoformat(),
        "tasks": [],
        "routing_history": [],
    }

    print(f"\n{'#'*60}")
    print(f"# Multi-Agent Market Research & Report Generator")
    print(f"# Query: {args.query}")
    print(f"{'#'*60}")

    # ── Step 1: Run the CrewAI hierarchical crew ─────────────────
    report_text = run_benchmarked(
        run_crew,
        "CrewAI Hierarchical Crew Execution",
        benchmarks,
        args.query,
    )
    benchmarks["routing_history"].append("Manager → Researcher → Analyst → Writer")

    # Save raw report as Markdown
    os.makedirs("output", exist_ok=True)
    md_path = os.path.join("output", "market_report.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(report_text)
    print(f"📝 Markdown report saved to: {os.path.abspath(md_path)}")

    # ── Step 2: Generate metrics table from CSV ──────────────────
    metrics_md = ""
    if os.path.exists(args.csv):
        metrics_md = run_benchmarked(
            lambda: pd.read_csv(args.csv).describe().to_markdown(),
            "Financial Metrics Computation",
            benchmarks,
        )

    # ── Step 3: Compile the PDF report ───────────────────────────
    pdf_path = run_benchmarked(
        compile_pdf,
        "PDF Report Compilation",
        benchmarks,
        report_text,
        args.query,
        metrics_md,
        args.output,
    )

    # ── Save benchmarks ──────────────────────────────────────────
    save_benchmarks(benchmarks)

    print(f"\n{'#'*60}")
    print(f"# ✅ ALL DONE!")
    print(f"# PDF Report:  {pdf_path}")
    print(f"# MD Report:   {os.path.abspath(md_path)}")
    print(f"# Benchmarks:  {os.path.abspath('benchmarks.json')}")
    print(f"{'#'*60}\n")


if __name__ == "__main__":
    main()
