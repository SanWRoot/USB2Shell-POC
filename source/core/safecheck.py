import os
import re
import subprocess
from dataclasses import dataclass
from typing import Optional

fixed_kernels = {
    (6, 6): (6, 6, 158),
    (6, 12): (6, 12, 112),
    (6, 18): (6, 18, 54),
    (7, 2): (7, 2, 8),
}

min_vulnerable = (6, 5)
max_vulnerable_branch = (7, 2, 7)

def run(cmd, timeout=5):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, p.stdout.strip(), p.stderr.strip()
    except (FileNotFoundError, subprocess.TimeoutExpired) as e:
        return 1, "", str(e)

def kernel_release():
    rc, out, _ = run(["uname", "-r"])
    if rc != 0:
        return None
    return out.split("-")[0].strip()

def parse_version(release):
    if not release:
        return None
    m = re.match(r"^(\d+)\.(\d+)(?:\.(\d+))?", release)
    if not m:
        return None
    return (int(m.group(1)), int(m.group(2)), int(m.group(3) or 0))

def compare(a, b):
    return (a > b) - (a < b)

def fixed_version(branch):
    return fixed_kernels.get(branch[:2])

def is_vulnerable(version):
    if version is None:
        return None
    if compare(version, min_vulnerable) < 0:
        return False
    if version[0] > 7 or (version[0] == 7 and version[1] >= 3):
        return False
    fix = fixed_version(version)
    if fix and compare(version, fix) >= 0:
        return False
    return True

def usb_storage_present():
    paths = [
        "/sys/module/usb_storage",
        "/sys/module/uas",
        "/sys/bus/usb/drivers/usb-storage",
        "/sys/bus/usb/drivers/uas",
    ]
    for p in paths:
        if os.path.isdir(p):
            return True
    kernel = kernel_release()
    if kernel:
        moddir = f"/lib/modules/{kernel}"
        if os.path.isdir(moddir):
            for root, _, files in os.walk(moddir):
                for f in files:
                    if f.startswith(("usb-storage.ko", "uas.ko")):
                        return True
    return False

def authorized_default():
    values = set()
    base = "/sys/bus/usb/devices"
    if not os.path.isdir(base):
        return None
    for entry in os.listdir(base):
        path = os.path.join(base, entry, "authorized_default")
        if os.path.isfile(path):
            try:
                with open(path) as fh:
                    values.add(fh.read().strip())
            except OSError:
                continue
    return " ".join(sorted(values)) if values else None

@dataclass
class SafeReport:
    kernel: Optional[str]
    vulnerable: Optional[bool]
    usb_storage: bool
    authorized: Optional[str]
    notes: Optional[str] = None

    def to_dict(self):
        return {
            "kernel": self.kernel,
            "vulnerable": self.vulnerable,
            "usb_storage": self.usb_storage,
            "authorized_default": self.authorized,
            "notes": self.notes,
        }

def check(retries=3):
    release = None
    for _ in range(retries):
        release = kernel_release()
        if release:
            break
    version = parse_version(release)
    vuln = is_vulnerable(version)
    storage = usb_storage_present()
    auth = authorized_default()
    note = None
    if vuln is None:
        note = "kernel release could not be parsed"
    elif vuln and not storage:
        note = "kernel vulnerable but no usb mass storage driver found"
    elif vuln and auth and "0" not in auth.split():
        note = "kernel vulnerable, usb storage present, authorized_default is 1"
    return SafeReport(release, vuln, storage, auth, note)