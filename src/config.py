"""Runtime paths shared by local, Docker, and Airflow executions."""

from __future__ import annotations

import os
from pathlib import Path


PROJECT_ROOT = Path(
    os.getenv("NTL_PROJECT_ROOT", str(Path(__file__).resolve().parent.parent))
).resolve()
DATA_DIR = Path(os.getenv("NTL_DATA_DIR", str(PROJECT_ROOT / "data"))).resolve()
MODEL_REGISTRY_DIR = Path(
    os.getenv("MODEL_REGISTRY_DIR", str(PROJECT_ROOT / "models_registry"))
).resolve()


def resolve_path(path: str | os.PathLike[str], root: Path = PROJECT_ROOT) -> Path:
    """Resolve a configured path without depending on the current directory."""
    candidate = Path(path)
    return candidate if candidate.is_absolute() else root / candidate

