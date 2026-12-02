from __future__ import annotations

import fcntl
import os
import uuid
from contextlib import contextmanager
from pathlib import Path


@contextmanager
def _locked(path: Path):
    """Exclusive lock on a separate, permanent lock file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path.parent / "queue.lock", os.O_CREAT | os.O_RDWR, 0o644)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)   # closing the descriptor releases the lock, even on errors


def join(path: str | Path, name: str) -> int:
    path = Path(path)
    clean = name.strip()
    if not clean or len(clean) > 40 or "\n" in name or "\r" in name:
        raise ValueError("invalid name")
    with _locked(path):
        with open(path, "a", encoding="utf-8") as f:
            f.write(clean + "\n")
        return len(path.read_text(encoding="utf-8").splitlines())


def take(path: str | Path) -> str:
    path = Path(path)
    with _locked(path):
        if not path.exists():
            raise LookupError("empty")
        names = path.read_text(encoding="utf-8").splitlines()
        if not names:
            raise LookupError("empty")
        tmp = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
        try:
            with open(tmp, "w", encoding="utf-8") as f:
                f.write("".join(n + "\n" for n in names[1:]))
            os.replace(tmp, path)
        except BaseException:
            tmp.unlink(missing_ok=True)
            raise
        return names[0]