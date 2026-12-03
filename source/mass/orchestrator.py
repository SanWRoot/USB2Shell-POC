import time
from concurrent.futures import ThreadPoolExecutor, as_completed

def load_targets(path):
    targets = []
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            targets.append(line)
    return list(dict.fromkeys(targets))

def run_one(target, worker, retries=3, delay=1.0):
    last = None
    for attempt in range(retries):
        try:
            result = worker(target)
            if result.get("ok"):
                return result
            last = result
        except Exception as exc:
            last = {"ok": False, "error": str(exc)}
        time.sleep(delay)
    return last or {"ok": False, "error": "no attempt"}

def run(targets, worker, threads=4, retries=3):
    results = []
    with ThreadPoolExecutor(max_workers=threads) as pool:
        futures = {pool.submit(run_one, t, worker, retries): t for t in targets}
        for fut in as_completed(futures):
            target = futures[fut]
            try:
                res = fut.result()
            except Exception as exc:
                res = {"ok": False, "error": str(exc)}
            res["target"] = target
            results.append(res)
    return results