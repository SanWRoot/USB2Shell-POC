import subprocess
from pathlib import Path

target_logs = [
    "/var/log/auth.log",
    "/var/log/syslog",
    "/var/log/kern.log",
    "/var/log/dmesg",
    "/var/log/messages",
]

def truncate_file(path, dry_run=False):
    p = Path(path)
    if not p.is_file():
        return False
    if dry_run:
        return True
    try:
        with p.open("r+b") as fh:
            fh.truncate(0)
        return True
    except OSError:
        return False

def journal_vacuum(dry_run=False):
    if dry_run:
        return True
    try:
        subprocess.run(
            ["journalctl", "--rotate", "--vacuum-time=1s"],
            check=False,
            capture_output=True,
        )
        return True
    except FileNotFoundError:
        return False

def run(dry_run=False):
    wiped = []
    for path in target_logs:
        if truncate_file(path, dry_run):
            wiped.append(path)
    journal_vacuum(dry_run)
    return wiped