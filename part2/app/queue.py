"""Queue stored as one name per line.

The HTTP server must call these functions. Tests call them directly,
with a temporary directory, and do not start Docker.
"""

from __future__ import annotations

from pathlib import Path


def join(path: str | Path, name: str) -> int:
    """Append one person and return the ticket number.

    The ticket number is how many names are in the file after this join.
    Strip spaces around the name before storing it.
    Raise ValueError, and do not create or change the file, when the
    stripped name is empty, longer than 40 characters, or the original
    name contains a newline.
    """
    path = Path(path)
    # Validate first, so a bad name never creates or changes the file.
    clean = name.strip()
    if not clean or len(clean) > 40 or "\n" in name or "\r" in name:
        raise ValueError("invalid name")
    with open(path, "a", encoding="utf-8") as f:
        f.write(clean + "\n")
    with open(path, "r", encoding="utf-8") as f:
        return len(f.read().splitlines())


def take(path: str | Path) -> str:
    """Remove and return the first name.

    Raise LookupError when the file is missing or has no names.
    """
    path = Path(path)
    if not path.exists():
        raise LookupError("empty")
    names = path.read_text(encoding="utf-8").splitlines()
    if not names:
        raise LookupError("empty")
    path.write_text("".join(n + "\n" for n in names[1:]), encoding="utf-8")
    return names[0]
