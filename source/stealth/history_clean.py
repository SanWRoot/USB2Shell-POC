import os
from pathlib import Path

history_files = [
    ".bash_history",
    ".zsh_history",
    ".sh_history",
    ".python_history",
]

system_logs = [
    "/var/log/wtmp",
    "/var/log/btmp",
    "/var/log/lastlog",
]

def clean_user_history(dry_run=False):
    cleaned = []
    home = Path.home()
    for name in history_files:
        target = home / name
        if target.is_file():
            if dry_run:
                cleaned.append(str(target))
                continue
            try:
                with target.open("r+b") as fh:
                    fh.truncate(0)
                cleaned.append(str(target))
            except OSError:
                pass
    return cleaned

def clean_system_logs(dry_run=False):
    cleaned = []
    for path in system_logs:
        p = Path(path)
        if p.is_file():
            if dry_run:
                cleaned.append(path)
                continue
            try:
                with p.open("r+b") as fh:
                    fh.truncate(0)
                cleaned.append(path)
            except OSError:
                pass
    return cleaned

def run(dry_run=False):
    return {
        "user": clean_user_history(dry_run),
        "system": clean_system_logs(dry_run)
    }