import os
import time
from pathlib import Path

def apply(path, reference, dry_run=False):
    p = Path(path)
    ref = Path(reference)
    if not p.is_file() or not ref.is_file():
        return False
    if dry_run:
        return True
    try:
        st = ref.stat()
        os.utime(p, (st.st_atime, st.st_mtime))
        return True
    except OSError:
        return False

def run(paths, reference, dry_run=False):
    results = {}
    for p in paths:
        results[p] = apply(p, reference, dry_run)
    return results