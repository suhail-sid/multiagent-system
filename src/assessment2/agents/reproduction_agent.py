from __future__ import annotations

from pathlib import Path

from ..models import LogAnalysisResult, ReproductionResult, TriageResult
from ..tools import run_pytest
from ..tracing import TraceLogger


class ReproductionAgent:
    name = "reproduction_agent"

    def run(
        self,
        repo_root: Path,
        artifacts_dir: Path,
        triage: TriageResult,
        log_analysis: LogAnalysisResult,
        logger: TraceLogger,
    ) -> ReproductionResult:
        logger.log(self.name, "Generating minimal reproducible test")

        repro_dir = artifacts_dir / "generated_repro"
        repro_dir.mkdir(parents=True, exist_ok=True)
        test_path = repro_dir / "test_repro_refund_bug.py"

        test_code = '''from order_service import is_refund_allowed


def test_refund_allows_iso8601_event_date():
    """Expected behavior: service accepts ISO-8601 event date emitted by upstream."""
    assert is_refund_allowed("2026-04-01T00:00:00Z", "2026-04-10") is True
'''
        test_path.write_text(test_code, encoding="utf-8")

        repo_src = repo_root / "src"
        run_result = run_pytest(test_path, repo_src, logger)
        failing = run_result["exit_code"] != 0

        if triage.severity == "high" and not log_analysis.stack_traces:
            logger.log(self.name, "Warning: high severity but no stack trace found")

        result = ReproductionResult(
            repro_artifact_path=str(test_path),
            run_command=run_result["command"],
            exit_code=run_result["exit_code"],
            stdout=run_result["stdout"],
            stderr=run_result["stderr"],
            failing=failing,
        )
        logger.log(self.name, "Completed reproduction", {"failing": failing, "exit_code": result.exit_code})
        return result
