import sys
from datetime import datetime

reset = "\033[0m"
bold = "\033[1m"
dim = "\033[2m"
red = "\033[91m"
yellow = "\033[93m"
magenta = "\033[95m"
cyan = "\033[96m"
white = "\033[97m"

def banner():
    print(f"""{red}{bold}══════════════════════════════════════════════════════════════════════════════════════
{cyan}{bold}                                   CVE-2026-98232
{white}{bold}                      USB2Shell - Linux SCSI CDL Stack Overflow
{yellow}{bold}                             CVSS Score: 8.4 (High)
{red}{bold}══════════════════════════════════════════════════════════════════════════════════════
{magenta}{bold}                    https://github.com/tc4dy | allright yep :p
{red}{bold}══════════════════════════════════════════════════════════════════════════════════════{reset}""")
    print(f"{dim}[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}]{reset} {cyan}usb2shell{reset}")