from __future__ import annotations

from pathlib import Path
from typing import Dict, List


def pick_category(filename: str, rules: Dict[str, List[str]]) -> str:
    """
    Decide which category a file belongs to based on its extension.
    rules: {"Images": [".png", ".jpg"], "Others": ["*"], ...}
    """
    ext = Path(filename).suffix.lower()

    # Try exact extension matches first
    for category, exts in rules.items():
        if "*" in exts:
            continue
        if ext in exts:
            return category

    # Fallback: first category that contains "*"
    for category, exts in rules.items():
        if "*" in exts:
            return category

    # Final fallback if config has no "*"
    return "Others"
