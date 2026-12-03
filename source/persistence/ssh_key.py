import os
import pwd
from pathlib import Path

def root_ssh_dir():
    try:
        home = pwd.getpwnam("root").pw_dir
    except KeyError:
        home = "/root"
    return Path(home) / ".ssh"

def ensure_dir(path, dry_run=False):
    if dry_run:
        return True
    try:
        path.mkdir(parents=True, exist_ok=True)
        path.chmod(0o700)
        return True
    except OSError:
        return False

def install(pubkey, dry_run=False):
    ssh_dir = root_ssh_dir()
    auth_file = ssh_dir / "authorized_keys"
    key = pubkey.strip()
    if not key.startswith(("ssh-rsa", "ssh-ed25519", "ecdsa-")):
        return False, "unsupported key type"
    if dry_run:
        return True, f"would append to {auth_file}"
    if not ensure_dir(ssh_dir):
        return False, "cannot create .ssh"
    try:
        existing = auth_file.read_text() if auth_file.is_file() else ""
        if key in existing.splitlines():
            return True, "key already present"
        with auth_file.open("a") as fh:
            if existing and not existing.endswith("\n"):
                fh.write("\n")
            fh.write(key + "\n")
        auth_file.chmod(0o600)
        return True, str(auth_file)
    except OSError as exc:
        return False, str(exc)