from __future__ import annotations

import json
from pathlib import Path

from .agents.fix_planner_agent import FixPlannerAgent
from .agents.log_analyst_agent import LogAnalystAgent
from .agents.reproduction_agent import ReproductionAgent
from .agents.reviewer_agent import ReviewerCriticAgent
from .agents.triage_agent import TriageAgent
from .models import FinalReport
from .tools import read_json
from .tracing import TraceLogger


class Assessment2Orchestrator:
    def __init__(
        self,
        bug_report_path: Path,
        log_file_path: Path,
        repo_root: Path,
        artifacts_dir: Path,
        trace_file: Path,
    ) -> None:
        self.bug_report_path = bug_report_path
        self.log_file_path = log_file_path
        self.repo_root = repo_root
        self.artifacts_dir = artifacts_dir
        self.trace_file = trace_file

        self.logger = TraceLogger(trace_file=self.trace_file)
        self.triage_agent = TriageAgent()
        self.log_analyst_agent = LogAnalystAgent()
        self.reproduction_agent = ReproductionAgent()
        self.fix_planner_agent = FixPlannerAgent()
        self.reviewer_agent = ReviewerCriticAgent()

    def run(self) -> dict:
        self.logger.log("orchestrator", "Starting assessment workflow")
        self.artifacts_dir.mkdir(parents=True, exist_ok=True)

        bug_report = read_json(self.bug_report_path, self.logger)
        triage = self.triage_agent.run(bug_report, self.logger)
        logs = self.log_analyst_agent.run(self.log_file_path, triage, self.logger)
        repro = self.reproduction_agent.run(self.repo_root, self.artifacts_dir, triage, logs, self.logger)
        fix_plan = self.fix_planner_agent.run(triage, logs, repro, self.logger)
        review = self.reviewer_agent.run(logs, repro, fix_plan, self.logger)

        adjusted_confidence = max(0.0, min(1.0, fix_plan.confidence + review.confidence_adjustment))

        final_report = FinalReport(
            bug_summary={
                "title": bug_report.get("title"),
                "symptoms": triage.symptoms,
                "scope": bug_report.get("scope"),
                "severity": triage.severity,
                "expected_behavior": triage.expected_behavior,
                "actual_behavior": triage.actual_behavior,
            },
            evidence={
                "error_signatures": logs.error_signatures,
                "matched_log_lines": logs.matched_lines,
                "stack_trace_excerpts": logs.stack_traces,
                "anomaly_notes": logs.anomaly_notes,
            },
            repro={
                "steps": [
                    "Generate repro test from bug report and log evidence.",
                    "Run pytest on generated test against mini repo source.",
                    "Observe deterministic failure tied to date parsing bug.",
                ],
                "artifact_path": repro.repro_artifact_path,
                "run_command": repro.run_command,
                "exit_code": repro.exit_code,
                "failing": repro.failing,
                "stdout": repro.stdout,
                "stderr": repro.stderr,
            },
            root_cause_hypothesis={
                "hypothesis": fix_plan.root_cause,
                "confidence": round(adjusted_confidence, 2),
                "what_increases_confidence": [
                    "Patch and verify repro test flips from fail to pass.",
                    "Confirm production payload samples consistently contain ISO-8601 event_date.",
                    "Validate no alternate stack trace points to unrelated code path.",
                ],
            },
            patch_plan=fix_plan.patch_plan,
            validation_plan=fix_plan.validation_plan,
            open_questions=fix_plan.open_questions,
            reviewer_notes={
                "concerns": review.concerns,
                "edge_cases": review.edge_cases,
            },
        )

        final_path = self.artifacts_dir / "final_report.json"
        final_path.write_text(json.dumps(final_report.to_dict(), indent=2), encoding="utf-8")
        self.logger.log("orchestrator", "Final report written", {"path": str(final_path)})
        self.logger.log("orchestrator", "Workflow complete")
        return final_report.to_dict()
