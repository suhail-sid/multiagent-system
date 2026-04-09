from __future__ import annotations

from ..models import FixPlanResult, LogAnalysisResult, ReproductionResult, TriageResult
from ..tracing import TraceLogger


class FixPlannerAgent:
    name = "fix_planner_agent"

    def run(
        self,
        triage: TriageResult,
        logs: LogAnalysisResult,
        reproduction: ReproductionResult,
        logger: TraceLogger,
    ) -> FixPlanResult:
        logger.log(self.name, "Planning fix from evidence")

        confidence = 0.87 if reproduction.failing and logs.stack_traces else 0.62
        root_cause = (
            "Refund eligibility parser in order_service.py expects only '%Y-%m-%d'. "
            "Production payload includes ISO-8601 timestamps with 'Z', causing ValueError and 500 responses."
        )

        patch_plan = {
            "impacted_files": [
                "inputs/mini_repo/src/order_service.py",
                "inputs/mini_repo/tests/test_order_service.py",
            ],
            "approach": [
                "Add robust date normalization utility accepting '%Y-%m-%d' and ISO-8601 with timezone suffix.",
                "Fail gracefully with explicit validation error if unsupported date format appears.",
                "Update refund endpoint integration to return 4xx for invalid input instead of 500.",
            ],
            "risks": [
                "Overly permissive parser may accept malformed dates.",
                "Timezone normalization can shift date boundaries if not handled consistently in UTC.",
            ],
        }

        validation_plan = [
            "Add unit tests for YYYY-MM-DD, ISO-8601 with Z, and ISO-8601 with offsets.",
            "Add regression test for original failing payload from logs.",
            "Run full refund-related test suite and smoke test checkout/refund flows.",
            "Add canary monitor for ValueError signature and 5xx refund endpoint rate post-deploy.",
        ]

        open_questions = [
            "Should event_date be interpreted strictly in UTC or customer locale?",
            "Are there historical payload variants beyond ISO-8601 that must remain supported?",
        ]

        result = FixPlanResult(
            root_cause=root_cause,
            confidence=confidence,
            patch_plan=patch_plan,
            validation_plan=validation_plan,
            open_questions=open_questions,
        )
        logger.log(self.name, "Completed fix planning", {"confidence": confidence, "severity": triage.severity})
        return result
