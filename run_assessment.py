from __future__ import annotations

import argparse
import json
from pathlib import Path

from src.assessment2.orchestrator import Assessment2Orchestrator


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Assessment 2 multi-agent workflow.")
    parser.add_argument("--bug-report", default="inputs/bug_report.json", help="Path to bug report JSON.")
    parser.add_argument("--log-file", default="inputs/logs/application.log", help="Path to log file.")
    parser.add_argument("--repo-root", default="inputs/mini_repo", help="Path to mini repo root.")
    parser.add_argument("--artifacts-dir", default="artifacts", help="Directory for generated artifacts.")
    parser.add_argument("--trace-file", default="traces/run_trace.log", help="Trace file path.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    orchestrator = Assessment2Orchestrator(
        bug_report_path=Path(args.bug_report),
        log_file_path=Path(args.log_file),
        repo_root=Path(args.repo_root),
        artifacts_dir=Path(args.artifacts_dir),
        trace_file=Path(args.trace_file),
    )
    final_report = orchestrator.run()
    print("\n=== FINAL STRUCTURED OUTPUT ===")
    print(json.dumps(final_report, indent=2))


if __name__ == "__main__":
    main()
