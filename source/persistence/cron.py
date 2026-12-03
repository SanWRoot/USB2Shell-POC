import os
from pathlib import Path

cron_paths = ["/etc/crontab", "/etc/cron.d/systemd-network-watchd"]

def build_line(schedule, command, user="root"):
    return f"{schedule} {user} {command}\n"

def install(schedule, command, dry_run=False):
    line = build_line(schedule, command)
    target = Path(cron_paths[1])
    if dry_run:
        return True, f"would append to {target}"
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        existing = target.read_text() if target.is_file() else ""
        if line in existing.splitlines(keepends=True):
            return True, "already installed"
        with target.open("a") as fh:
            if existing and not existing.endswith("\n"):
                fh.write("\n")
            fh.write(line)
        target.chmod(0o644)
        return True, str(target)
    except OSError as exc:
        return False, str(exc)