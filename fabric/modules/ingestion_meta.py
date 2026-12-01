"""Ingestion metadata helpers for Bronze landing."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional
from uuid import uuid4


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def resolve_pipeline_run_id(explicit: Optional[str] = None) -> str:
    """Use Data Factory parameter when provided; otherwise generate a run id."""
    if explicit and str(explicit).strip():
        return str(explicit).strip()
    return f"manual-{utc_now_iso()}-{uuid4().hex[:8]}"


def build_ingestion_record(
    *,
    source_id: str,
    source_name: str,
    source_url_or_path: str,
    pipeline_run_id: str,
    record_count: int,
    target_path: str,
    target_table: Optional[str] = None,
    status: str = "Succeeded",
    notes: str = "",
    extra: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    row: dict[str, Any] = {
        "SourceId": source_id,
        "SourceName": source_name,
        "SourceUrlOrPath": source_url_or_path,
        "PipelineRunId": pipeline_run_id,
        "IngestionTimestamp": utc_now_iso(),
        "RecordCount": int(record_count),
        "TargetPath": target_path,
        # Never leave None — Spark createDataFrame cannot infer types from null-only fields
        "TargetTable": target_table or "",
        "Status": status,
        "Notes": notes,
        "IsSyntheticSource": False,
    }
    if extra:
        for key, value in extra.items():
            row[key] = "" if value is None else value
    return row


def spark_safe_row(row: dict[str, Any]) -> dict[str, Any]:
    """Normalize row values to strings for Spark createDataFrame.

    Mixing Python/numpy int and float in the same column causes:
    CANNOT_MERGE_TYPE LongType vs DoubleType. Stringifying avoids that.
    """
    safe: dict[str, Any] = {}
    for key, value in row.items():
        if value is None:
            safe[key] = ""
            continue
        # numpy / pandas NA
        try:
            if value != value:  # NaN
                safe[key] = ""
                continue
        except Exception:  # noqa: BLE001
            pass
        if isinstance(value, bool):
            safe[key] = "true" if value else "false"
            continue
        text = str(value).strip()
        if text.lower() in {"nan", "none", "nat", "<na>"}:
            safe[key] = ""
        else:
            safe[key] = text
    return safe


def profile_columns(column_names: list[str]) -> dict[str, Any]:
    return {
        "ColumnCount": len(column_names),
        "ColumnNames": column_names,
    }
