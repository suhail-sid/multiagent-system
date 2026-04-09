from __future__ import annotations

from ..models import TriageResult
from ..tracing import TraceLogger


class TriageAgent:
    name = "triage_agent"

    def run(self, bug_report: dict, logger: TraceLogger) -> TriageResult:
        logger.log(self.name, "Starting triage")
        symptoms = bug_report.get("symptoms", [])
        expected_behavior = bug_report.get("expected_behavior", "")
        actual_behavior = bug_report.get("actual_behavior", "")
        environment = bug_report.get("environment", {})

        hypotheses = [
            "Date parsing assumes strict YYYY-MM-DD format while upstream emits ISO-8601 timestamps.",
            "Input validation for date format is missing before refund eligibility logic.",
        ]

        result = TriageResult(
            symptoms=symptoms,
            expected_behavior=expected_behavior,
            actual_behavior=actual_behavior,
            environment=environment,
            hypotheses=hypotheses,
            severity="high",
        )
        logger.log(self.name, "Completed triage", {"severity": result.severity, "hypotheses": len(hypotheses)})
        return result
