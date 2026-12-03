import logging
import sys
from logging.handlers import RotatingFileHandler

def get_logger(verbose=False, quiet=False):
    level = logging.WARNING if quiet else (logging.DEBUG if verbose else logging.INFO)
    logger = logging.getLogger("usb2shell")
    logger.setLevel(level)
    if not logger.handlers:
        file_handler = RotatingFileHandler("usb2shell.log", maxBytes=10485760, backupCount=5)
        file_handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        logger.addHandler(file_handler)
        console = logging.StreamHandler(sys.stdout)
        console.setFormatter(logging.Formatter("%(message)s"))
        logger.addHandler(console)
    return logger