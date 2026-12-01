"""Create Spark DataFrames with explicit schemas (null-safe typed Silver/Gold writes)."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any, Optional, Sequence

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql.types import (
    DateType,
    DoubleType,
    IntegerType,
    LongType,
    StringType,
    StructField,
    StructType,
)


def _to_str(value: Any) -> Optional[str]:
    if value is None:
        return None
    try:
        if value != value:  # NaN
            return None
    except Exception:  # noqa: BLE001
        pass
    text = str(value).strip()
    if text.lower() in {"", "none", "nan", "nat", "<na>", "null"}:
        return None
    return text


def _to_int(value: Any) -> Optional[int]:
    if value is None:
        return None
    try:
        if value != value:
            return None
    except Exception:  # noqa: BLE001
        pass
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, int) and not isinstance(value, bool):
        return int(value)
    text = _to_str(value)
    if text is None:
        return None
    try:
        return int(float(text))
    except ValueError:
        digits = "".join(ch for ch in text if ch.isdigit() or ch == "-")
        try:
            return int(digits) if digits not in {"", "-"} else None
        except ValueError:
            return None


def _to_double(value: Any) -> Optional[float]:
    if value is None:
        return None
    try:
        if value != value:
            return None
    except Exception:  # noqa: BLE001
        pass
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return float(value)
    text = _to_str(value)
    if text is None:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def to_date(value: Any) -> Optional[date]:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    text = _to_str(value)
    if text is None:
        return None
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%m/%d/%Y", "%d/%m/%Y", "%Y"):
        try:
            if fmt == "%Y" and len(text) == 4 and text.isdigit():
                return date(int(text), 1, 1)
            return datetime.strptime(text[:10], fmt).date()
        except ValueError:
            continue
    return None


_CONVERTERS = {
    StringType: _to_str,
    IntegerType: _to_int,
    LongType: _to_int,
    DoubleType: _to_double,
    DateType: to_date,
}


def create_typed_df(spark: SparkSession, rows: Sequence[dict[str, Any]], schema: StructType) -> DataFrame:
    data = []
    for row in rows:
        values = []
        for field in schema.fields:
            conv = None
            for t, fn in _CONVERTERS.items():
                if isinstance(field.dataType, t):
                    conv = fn
                    break
            raw = row.get(field.name)
            values.append(conv(raw) if conv else _to_str(raw))
        data.append(tuple(values))
    return spark.createDataFrame(data, schema=schema)


def write_typed_table(
    spark: SparkSession,
    rows: Sequence[dict[str, Any]],
    schema: StructType,
    table_name: str,
    *,
    mode: str = "overwrite",
) -> int:
    if not rows:
        # Materialize empty table with schema
        df = spark.createDataFrame([], schema=schema)
    else:
        df = create_typed_df(spark, rows, schema)
    df.write.format("delta").mode(mode).option("overwriteSchema", "true").saveAsTable(table_name)
    return df.count()
