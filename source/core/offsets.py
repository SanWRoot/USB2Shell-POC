import json
import struct
from pathlib import Path

try:
    from elftools.elf.elffile import ELFFile
    from elftools.elf.sections import SymbolTableSection
except ImportError:
    ELFFile = None

def from_vmlinux(path):
    if ELFFile is None:
        return None
    p = Path(path)
    if not p.is_file():
        return None
    result = {"symbols": {}, "base_offset": 0}
    with p.open("rb") as fh:
        elf = ELFFile(fh)
        for section in elf.iter_sections():
            if isinstance(section, SymbolTableSection):
                for sym in section.iter_symbols():
                    if sym.name and sym["st_value"]:
                        result["symbols"][sym.name] = sym["st_value"]
    return result

def save(path, data):
    Path(path).write_text(json.dumps(data, indent=2))

def load(path):
    p = Path(path)
    if not p.is_file():
        return None
    try:
        return json.loads(p.read_text())
    except (json.JSONDecodeError, OSError):
        return None

def lookup(data, symbol):
    if not data:
        return None
    return data.get("symbols", {}).get(symbol)