from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

import yaml


@dataclass(frozen=True)
class ModeConfig:
    recursive: bool = False
    dry_run: bool = True


@dataclass(frozen=True)
class AppConfig:
    watch_folder: Path
    destination_folder: Path
    mode: ModeConfig
    folders: Dict[str, List[str]]  # folder_name -> [".ext", ...] or ["*"]


def load_config(path: str | Path) -> AppConfig:
    cfg_path = Path(path).expanduser().resolve()
    if not cfg_path.exists():
        raise FileNotFoundError(f"Config not found: {cfg_path}")

    raw = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("Config YAML must be a mapping (dictionary).")

    watch_folder = Path(str(raw.get("watch_folder", ""))).expanduser()
    destination_folder = Path(str(raw.get("destination_folder", ""))).expanduser()

    if not str(watch_folder):
        raise ValueError("config.yaml must include: watch_folder")
    if not str(destination_folder):
        raise ValueError("config.yaml must include: destination_folder")

    mode_raw = raw.get("mode", {}) or {}
    mode = ModeConfig(
        recursive=bool(mode_raw.get("recursive", False)),
        dry_run=bool(mode_raw.get("dry_run", True)),
    )

    folders_raw = raw.get("folders", {}) or {}
    if not isinstance(folders_raw, dict) or not folders_raw:
        raise ValueError("config.yaml must include: folders (mapping of category -> extensions)")

    folders: Dict[str, List[str]] = {}
    for name, exts in folders_raw.items():
        if not isinstance(name, str) or not name.strip():
            continue
        if not isinstance(exts, list) or not exts:
            raise ValueError(f"folders.{name} must be a non-empty list")
        cleaned = [str(x).strip().lower() for x in exts if str(x).strip()]
        if not cleaned:
            raise ValueError(f"folders.{name} has no valid extensions")
        folders[name.strip()] = cleaned

    return AppConfig(
        watch_folder=watch_folder,
        destination_folder=destination_folder,
        mode=mode,
        folders=folders,
    )
