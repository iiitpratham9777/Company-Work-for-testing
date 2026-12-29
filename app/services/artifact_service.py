"""Append NL2SQL query results to the artifact CSV registry."""

import csv
import json
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.config import settings


ARTIFACT_COLUMNS = [
    "artifact_id",
    "run_id",
    "usecase",
    "run_date",
    "zone",
    "type",
    "entity",
    "producer",
    "metadata",
    "content",
    "size_bytes",
    "created_at",
]

_WRITE_LOCK = threading.Lock()


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), default=str)


def append_query_result(
    *,
    request_id: str,
    question: str,
    intent: str | None,
    generated_sql: str | None,
    answer: str,
    query_result: list[dict[str, Any]],
) -> None:
    artifact_path = Path(settings.ARTIFACT_CSV).expanduser()
    artifact_path.parent.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc)
    artifact_id = f"art_{now:%Y%m%dT%H%M%S}_{request_id.replace('-', '')[:12]}"
    run_id = f"run_{now:%Y%m%dT%H%M%S}_{request_id.replace('-', '')[:12]}"
    content = _json({
        "question": question,
        "intent": intent,
        "generated_sql": generated_sql,
        "answer": answer,
        "result": query_result,
    })
    metadata = _json({
        "request_id": request_id,
        "question": question,
        "intent": intent,
    })
    row = {
        "artifact_id": artifact_id,
        "run_id": run_id,
        "usecase": "nl2sql_analytics",
        "run_date": now.date().isoformat(),
        "zone": "nl2sql",
        "type": "nl2sql_result",
        "entity": "nl2sql_result",
        "producer": "nl2sql.analytics_agent",
        "metadata": metadata,
        "content": content,
        "size_bytes": len(content.encode("utf-8")),
        "created_at": now.isoformat(sep=" ", timespec="microseconds"),
    }

    with _WRITE_LOCK:
        exists = artifact_path.is_file()
        with artifact_path.open("a", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=ARTIFACT_COLUMNS)
            if not exists or artifact_path.stat().st_size == 0:
                writer.writeheader()
            writer.writerow(row)
