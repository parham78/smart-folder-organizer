from __future__ import annotations

from pathlib import Path
import shutil
import time


def _safe_destination_path(dest_dir: Path, filename: str) -> Path:
    """
    If a file already exists, create a new name like:
    report.pdf -> report (1).pdf -> report (2).pdf ...
    """
    base = Path(filename).stem
    ext = Path(filename).suffix
    candidate = dest_dir / (base + ext)

    if not candidate.exists():
        return candidate

    i = 1
    while True:
        candidate = dest_dir / f"{base} ({i}){ext}"
        if not candidate.exists():
            return candidate
        i += 1


def wait_until_stable(path: Path, timeout_s: float = 6.0) -> bool:
    """
    Wait until file size stops changing to avoid moving half-downloaded files.
    Returns True if stable, False if timed out.
    """
    start = time.time()
    last_size = -1

    while time.time() - start < timeout_s:
        try:
            size = path.stat().st_size
        except FileNotFoundError:
            return False

        if size == last_size and size > 0:
            return True

        last_size = size
        time.sleep(0.5)

    return False


def move_file(src: Path, dest_dir: Path, *, dry_run: bool) -> Path:
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_path = _safe_destination_path(dest_dir, src.name)

    if dry_run:
        return dest_path

    shutil.move(str(src), str(dest_path))
    return dest_path
