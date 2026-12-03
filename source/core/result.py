from dataclasses import dataclass
from typing import Optional

@dataclass
class ScanResult:
    target: str
    kernel: Optional[str] = None
    vulnerable: bool = False
    usb_storage: bool = False
    authorized_default: Optional[str] = None
    kaslr_base: Optional[str] = None
    leak_hex: Optional[str] = None
    root_uid: Optional[int] = None
    persistence: Optional[str] = None
    opsec: Optional[str] = None
    error: Optional[str] = None
    elapsed: float = 0.0

    def to_dict(self):
        return {
            "target": self.target,
            "kernel": self.kernel,
            "vulnerable": self.vulnerable,
            "usb_storage": self.usb_storage,
            "authorized_default": self.authorized_default,
            "kaslr_base": self.kaslr_base,
            "leak_hex": self.leak_hex,
            "root_uid": self.root_uid,
            "persistence": self.persistence,
            "opsec": self.opsec,
            "error": self.error,
            "elapsed": round(self.elapsed, 2),
        }