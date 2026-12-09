#!/usr/bin/env python3
"""Bind each finished source10 producer to an independent exhaustive checker."""
import argparse
import concurrent.futures
import hashlib
import json
import subprocess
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
    ap.add_argument("--checker", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--shapes", nargs="+", required=True, help="e.g. 2x3 3x2")
    args = ap.parse_args()
    source = Path(__file__).resolve().parent / "check_positive_ten_compact.cpp"
    source_sha, binary_sha = sha(source), sha(args.checker)
    def run(shape):
        r, c = map(int, shape.split("x"))
        prefix = args.root / f"r{r}_c{c}_n10"
        producer_file = prefix.with_suffix(".producer_complete.json")
        producer = json.loads(producer_file.read_text())
        stream = prefix.with_suffix(".positive.tsv")
        before = sha(stream)
        assert before == producer["positive_file_sha256"]
        output = prefix.with_suffix(".compact_independent_verified.json")
        if output.exists():
            raise RuntimeError(f"Refusing to overwrite completed check: {output}")
        command = [str(args.checker), str(r), str(c), "10", str(stream)]
        with prefix.with_suffix(".compact_independent.stdout.json").open("x") as out, prefix.with_suffix(".compact_independent.stderr").open("x") as err:
            result = subprocess.run(command, stdout=out, stderr=err)
        assert result.returncode == 0, f"{shape} checker failed: {result.returncode}"
        checked = json.loads(prefix.with_suffix(".compact_independent.stdout.json").read_text())
        assert checked["status"] == "PASS_COMPLETE_POSITIVE_BAND_SCOPE"
        assert sha(stream) == before and sha(source) == source_sha and sha(args.checker) == binary_sha
        for target, original in [
            ("ordinary_positive_classes", "ordinary_positive_classes"),
            ("all_actor_multisets", "all_actor_multisets"),
            ("positive_actor_multisets", "exact_positive_actor_multisets"),
            ("positive_closed_multisets", "positive_closed_multisets"),
            ("literal_positive_leaves", "labelled_positive_leaves"),
        ]:
            assert checked[target] == producer[original], (shape, target)
        checked.update({
            "positive_file_sha256": before,
            "producer_receipt_sha256": sha(producer_file),
            "producer_source_sha256": producer["producer_source_sha256"],
            "checker_source_sha256": source_sha,
            "checker_binary_sha256": binary_sha,
            "scope_linker_sha256": sha(__file__),
            "exact_producer_checker_scope_join": True,
        })
        output.write_text(json.dumps(checked, indent=2) + "\n")
        print(json.dumps({"family": shape, **checked}), flush=True)
        return checked
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        list(executor.map(run, args.shapes))


if __name__ == "__main__":
    main()
