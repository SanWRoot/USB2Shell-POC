import subprocess
from pathlib import Path

def run(dry_run=False):
    if dry_run:
        return True
    try:
        subprocess.run(["dmesg", "-C"], check=False, capture_output=True)
        log = Path("/var/log/dmesg")
        if log.is_file():
            with log.open("r+b") as fh:
                fh.truncate(0)
        return True
    except OSError:
        return False