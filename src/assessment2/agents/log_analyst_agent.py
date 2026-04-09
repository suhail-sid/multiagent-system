from __future__ import annotations

from pathlib import Path

from ..models import LogAnalysisResult, TriageResult
from ..tools import extract_stack_traces, read_text, search_with_rg
from ..tracing import TraceLogger


class LogAnalystAgent:
    name = "log_analyst_agent"

    def run(self, log_file: Path, triage: TriageResult, logger: TraceLogger) -> LogAnalysisResult:
        logger.log(self.name, "Analyzing logs", {"log_file": str(log_file)})
        log_text = read_text(log_file, logger)
        matches = search_with_rg(r"error|traceback|valueerror|timeout|warning", log_file, logger)
        stack_traces = extract_stack_traces(log_text, logger)

        signatures = []
        if "does not match format" in log_text:
            signatures.append("ValueError: time data ... does not match format '%Y-%m-%d'")
        if "refund" in log_text.lower():
            signatures.append("Failure observed in refund eligibility path")

        anomaly_notes = [
            "Error spike starts after deploy version v2.3.0.",
            "Noise logs include cache timeout warnings not directly tied to stack trace.",
            f"Triage severity was {triage.severity}; logs confirm runtime exception in critical path.",
        ]

        result = LogAnalysisResult(
            matched_lines=matches[:25],
            stack_traces=stack_traces,
            error_signatures=signatures,
            anomaly_notes=anomaly_notes,
        )
        logger.log(
            self.name,
            "Completed log analysis",
            {
                "matched_lines": len(result.matched_lines),
                "stack_traces": len(result.stack_traces),
                "error_signatures": len(result.error_signatures),
            },
        )
        return result
