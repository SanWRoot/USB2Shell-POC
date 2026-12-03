import os
import tempfile
from pathlib import Path

artifact_patterns = [
    "*.pfx",
    "*.ccache",
    "*.kirbi",
    "usb2shell.log",
]

def collect(dirs):
    found = []
    for d in dirs:
        base = Path(d)
        if not base.is_dir():
            continue
        for pattern in artifact_patterns:
            found.extend(base.glob(pattern))
    return found

def remove(paths, dry_run=False):
    removed = []
    for p in paths:
        if dry_run:
            removed.append(str(p))
            continue
        try:
            p.unlink()
            removed.append(str(p))
        except OSError:
            continue
    return removed

def run(dirs=None, dry_run=False):
    targets = dirs or [tempfile.gettempdir(), os.getcwd()]
    found = collect(targets)
    return remove(found, dry_run)