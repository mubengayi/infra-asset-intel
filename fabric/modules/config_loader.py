"""Load YAML config from Lakehouse Files."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from paths import CONFIG_DIR


def load_yaml(name: str) -> dict[str, Any]:
    path = Path(CONFIG_DIR) / name
    if not path.exists():
        # Fallback to repo-synced alternate path if present
        alt = Path("/lakehouse/default/Files/config") / name
        path = alt if alt.exists() else path
    text = path.read_text(encoding="utf-8")
    try:
        import yaml  # type: ignore
    except ImportError as exc:
        raise ImportError("PyYAML required in Fabric Environment (pyyaml)") from exc
    data = yaml.safe_load(text) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Config {name} must be a mapping")
    return data
