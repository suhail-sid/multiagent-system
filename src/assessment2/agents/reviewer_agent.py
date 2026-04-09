from __future__ import annotations

from ..models import FixPlanResult, LogAnalysisResult, ReproductionResult, ReviewResult
from ..tracing import TraceLogger


class ReviewerCriticAgent:
    name = "reviewer_critic_agent"

    def run(
        self,
        logs: LogAnalysisResult,
        repro: ReproductionResult,
        fix_plan: FixPlanResult,
        logger: TraceLogger,
    ) -> ReviewResult:
        logger.log(self.name, "Reviewing assumptions and safety")
        concerns = []
        if not repro.failing:
            concerns.append("Generated repro did not fail; root-cause confidence should be reduced.")
        if len(logs.stack_traces) == 0:
            concerns.append("No stack traces were extracted; evidence quality is weak.")
        if "validation error" not in " ".join(fix_plan.patch_plan.get("approach", [])).lower():
            concerns.append("Patch plan should define explicit invalid input behavior.")

        edge_cases = [
            "Leap-year date parsing around Feb 29.",
            "Date boundary near midnight UTC and timezone offsets.",
            "Null/empty event_date payload handling.",
        ]

        confidence_adjustment = -0.2 if concerns else -0.05
        result = ReviewResult(
            concerns=concerns,
            edge_cases=edge_cases,
            confidence_adjustment=confidence_adjustment,
        )
        logger.log(self.name, "Completed review", {"concerns": len(concerns)})
        return result
