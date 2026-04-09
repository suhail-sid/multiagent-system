from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class TraceLogger:
    def __init__(self, trace_file: Path) -> None:
        self.trace_file = trace_file
        self.trace_file.parent.mkdir(parents=True, exist_ok=True)
        self.trace_file.write_text("", encoding="utf-8")

    def log(self, source: str, message: str, details: dict[str, Any] | None = None) -> None:
        event = {
            "ts_utc": datetime.now(timezone.utc).isoformat(),
            "source": source,
            "message": message,
            "details": details or {},
        }
        line = json.dumps(event, ensure_ascii=True)
        print(f"[{source}] {message}")
        with self.trace_file.open("a", encoding="utf-8") as f:
            f.write(line + "\n")
