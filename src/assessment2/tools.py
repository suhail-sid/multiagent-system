from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path
from typing import Any

from .tracing import TraceLogger


def read_json(path: Path, logger: TraceLogger) -> dict[str, Any]:
    logger.log("tool.read_json", "Reading JSON file", {"path": str(path)})
    import json

    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def read_text(path: Path, logger: TraceLogger) -> str:
    logger.log("tool.read_text", "Reading text file", {"path": str(path)})
    return path.read_text(encoding="utf-8")


def search_with_rg(pattern: str, target_path: Path, logger: TraceLogger) -> list[str]:
    logger.log(
        "tool.search_with_rg",
        "Searching with ripgrep",
        {"pattern": pattern, "target_path": str(target_path)},
    )
    rg_cmd = ["rg", "-n", "-i", pattern, str(target_path)]
    try:
        result = subprocess.run(rg_cmd, capture_output=True, text=True, check=False)
        if result.returncode not in (0, 1):
            logger.log(
                "tool.search_with_rg",
                "rg returned non-standard exit code; using fallback",
                {"exit_code": result.returncode},
            )
            return _search_fallback(pattern, target_path)
        return [line for line in result.stdout.splitlines() if line.strip()]
    except FileNotFoundError:
        logger.log("tool.search_with_rg", "rg not found; using fallback parser")
        return _search_fallback(pattern, target_path)


def _search_fallback(pattern: str, target_path: Path) -> list[str]:
    regex = re.compile(pattern, re.IGNORECASE)
    matches: list[str] = []
    for idx, line in enumerate(target_path.read_text(encoding="utf-8").splitlines(), start=1):
        if regex.search(line):
            matches.append(f"{target_path}:{idx}:{line}")
    return matches


def extract_stack_traces(log_text: str, logger: TraceLogger) -> list[str]:
    logger.log("tool.extract_stack_traces", "Extracting Python-like stack traces")
    lines = log_text.splitlines()
    traces: list[str] = []
    current: list[str] = []
    in_trace = False
    for line in lines:
        if line.startswith("Traceback (most recent call last):"):
            if current:
                traces.append("\n".join(current))
                current = []
            in_trace = True
            current.append(line)
            continue

        if in_trace:
            current.append(line)
            if re.match(r"^[A-Za-z_]+Error:", line.strip()):
                traces.append("\n".join(current))
                current = []
                in_trace = False

    if current:
        traces.append("\n".join(current))
    return traces


def run_pytest(test_path: Path, repo_src_path: Path, logger: TraceLogger) -> dict[str, Any]:
    logger.log(
        "tool.run_pytest",
        "Running pytest for generated repro",
        {"test_path": str(test_path), "repo_src_path": str(repo_src_path)},
    )

    command = [sys.executable, "-m", "pytest", str(test_path), "-q"]
    env = dict(**__import__("os").environ)
    existing_pythonpath = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = str(repo_src_path) if not existing_pythonpath else f"{repo_src_path};{existing_pythonpath}"

    process = subprocess.run(command, capture_output=True, text=True, env=env, check=False)
    return {
        "command": " ".join(command),
        "exit_code": process.returncode,
        "stdout": process.stdout,
        "stderr": process.stderr,
    }
