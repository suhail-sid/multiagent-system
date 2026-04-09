from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class AgentContext:
    bug_report: dict[str, Any]
    log_file_path: str
    repo_root: str
    artifacts_dir: str


@dataclass
class TriageResult:
    symptoms: list[str]
    expected_behavior: str
    actual_behavior: str
    environment: dict[str, Any]
    hypotheses: list[str]
    severity: str


@dataclass
class LogAnalysisResult:
    matched_lines: list[str]
    stack_traces: list[str]
    error_signatures: list[str]
    anomaly_notes: list[str]


@dataclass
class ReproductionResult:
    repro_artifact_path: str
    run_command: str
    exit_code: int
    stdout: str
    stderr: str
    failing: bool


@dataclass
class FixPlanResult:
    root_cause: str
    confidence: float
    patch_plan: dict[str, Any]
    validation_plan: list[str]
    open_questions: list[str]


@dataclass
class ReviewResult:
    concerns: list[str]
    edge_cases: list[str]
    confidence_adjustment: float


@dataclass
class FinalReport:
    bug_summary: dict[str, Any]
    evidence: dict[str, Any]
    repro: dict[str, Any]
    root_cause_hypothesis: dict[str, Any]
    patch_plan: dict[str, Any]
    validation_plan: list[str]
    open_questions: list[str]
    reviewer_notes: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
