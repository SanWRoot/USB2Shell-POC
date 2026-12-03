import json
import os
import subprocess
from pathlib import Path

def find_binary(explicit=None):
    if explicit:
        p = Path(explicit)
        if p.is_file() and os.access(p, os.X_OK):
            return str(p)
    defaults = [
        Path.cwd() / "source" / "gadget" / "usb2shell_gadget",
        Path(__file__).resolve().parent.parent / "gadget" / "usb2shell_gadget",
    ]
    for p in defaults:
        if p.is_file() and os.access(p, os.X_OK):
            return str(p)
    return None

def run_gadget(binary, udc, offsets_path, mode="leak", timeout=30):
    cmd = [binary, "--udc", udc, "--offsets", offsets_path, "--mode", mode]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except FileNotFoundError:
        return {"ok": False, "error": "gadget binary not found"}
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "gadget timed out"}
    if p.returncode != 0:
        return {"ok": False, "error": p.stderr.strip() or "gadget exited nonzero"}
    try:
        return json.loads(p.stdout)
    except json.JSONDecodeError:
        return {"ok": False, "error": "gadget returned malformed json", "raw": p.stdout[:200]}