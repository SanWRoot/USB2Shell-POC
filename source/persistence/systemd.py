import subprocess
from pathlib import Path

unit_dir = Path("/etc/systemd/system")
unit_name = "systemd-network-watchd.service"

def unit_body(exec_path, args):
    argline = " ".join(args)
    return f"""[Unit]
Description=Network Watchdog
After=network.target

[Service]
Type=simple
ExecStart={exec_path} {argline}
Restart=always
RestartSec=30

[Install]
WantedBy=multi-user.target
"""

def install(exec_path, args, dry_run=False):
    unit_path = unit_dir / unit_name
    body = unit_body(exec_path, args)
    if dry_run:
        return True, f"would write {unit_path}"
    try:
        unit_dir.mkdir(parents=True, exist_ok=True)
        unit_path.write_text(body)
        unit_path.chmod(0o644)
        subprocess.run(["systemctl", "daemon-reload"], check=True, capture_output=True)
        subprocess.run(["systemctl", "enable", "--now", unit_name], check=True, capture_output=True)
        return True, str(unit_path)
    except (OSError, subprocess.CalledProcessError) as exc:
        return False, str(exc)