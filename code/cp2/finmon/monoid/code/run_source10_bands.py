#!/usr/bin/env python3
"""Run the six fresh positive-band source10 families with immutable receipts."""
import argparse
import concurrent.futures
import datetime
import hashlib
import json
import math
import subprocess
import time
from pathlib import Path


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, required=True)
    ap.add_argument("--binary", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()
    args.root.mkdir(parents=True, exist_ok=True)
    source = Path(__file__).resolve().parent / "positive_corners_ten_sparse.cpp"
    hashes = {"producer_source_sha256": sha(source), "producer_binary_sha256": sha(args.binary),
              "runner_sha256": sha(__file__)}
    jobs = [(2, 2), (2, 3), (3, 2), (2, 4), (4, 2), (3, 3)]
    inventory = []
    for r, c in jobs:
        q = 10 - r * c
        inventory.append({"rows": r, "columns": c, "order": 10, "outside": q,
                          "all_actor_multisets": math.comb(r ** r * c ** c + q - 2, q - 1),
                          "status": "NOT_STARTED"})
    (args.root / "band10_planned_inventory.json").write_text(
        json.dumps({"status": "PLANNED_INPUT_SCOPE", "families": inventory, **hashes}, indent=2) + "\n")

    def run(shape):
        r, c = shape
        prefix = args.root / f"r{r}_c{c}_n10"
        complete = prefix.with_suffix(".producer_complete.json")
        if complete.exists():
            raise RuntimeError(f"Refusing to overwrite a completed family: {prefix}")
        command = [str(args.binary), str(r), str(c), "10", str(prefix)]
        started = datetime.datetime.now(datetime.timezone.utc).isoformat()
        with prefix.with_suffix(".stdout.json").open("x") as out, prefix.with_suffix(".stderr").open("x") as err:
            proc = subprocess.Popen(command, stdout=out, stderr=err)
            prefix.with_suffix(".started.json").write_text(json.dumps({
                "status": "RUNNING_NOT_A_COMPLETENESS_CLAIM", "started_utc": started,
                "pid": proc.pid, "command": command, **hashes}, indent=2) + "\n")
            code = proc.wait()
        if code:
            raise RuntimeError(f"{shape} exited {code}; incomplete outputs preserved")
        result = json.loads(prefix.with_suffix(".stdout.json").read_text())
        if result["status"] != "COMPLETE_POSITIVE_SOURCE_PRODUCER":
            raise RuntimeError(f"Missing complete footer: {prefix}")
        if sha(source) != hashes["producer_source_sha256"] or sha(args.binary) != hashes["producer_binary_sha256"]:
            raise RuntimeError("Producer changed during the run")
        result.update(hashes)
        result["positive_file_sha256"] = sha(prefix.with_suffix(".positive.tsv"))
        result["started_utc"] = started
        result["scope_status"] = "PRODUCER_COMPLETE_INDEPENDENT_CHECK_PENDING"
        complete.write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps({"family": shape, **result}), flush=True)
        return result

    begin = time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        results = list(executor.map(run, jobs))
    (args.root / "band10_producers_complete.json").write_text(json.dumps({
        "status": "ALL_SIX_POSITIVE_BAND_PRODUCERS_COMPLETE_CHECKS_PENDING",
        "families": results, "ordinary_positive_band_classes": sum(x["ordinary_positive_classes"] for x in results),
        "seconds": time.monotonic() - begin, **hashes}, indent=2) + "\n")


if __name__ == "__main__":
    main()
