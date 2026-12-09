#!/usr/bin/env python3
"""Adversarial fixtures for the frozen independent partial-prefix checker.

The fixtures test validation and are not search-scope records.  The positive
large-integer fixture deliberately exceeds 128 bits while having a completely
explicit connected known-edge graph.
"""
from pathlib import Path
import copy
import gzip
import hashlib
import importlib.util
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CHECKER = ROOT / "code/check_partial_long_prunes.py"
DEST = ROOT / "certificates/partial_long/negative_controls"
SOURCE = Path("/home/agent/FINMON_CP2_work/acyclic_v14/five_27_v14.partial_long_prunes.jsonl.gz")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_records(path, records):
    with gzip.open(path, "wt") as f:
        for record in records:
            f.write(json.dumps(record, separators=(",", ":")) + "\n")


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    spec = importlib.util.spec_from_file_location("frozen_independent_prefix_checker", CHECKER)
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)
    with gzip.open(SOURCE, "rt") as f:
        original = [json.loads(line) for line in f]
    assert len(original) == 393
    for record in original:
        checker.check_record(record, 27)
    first = original[0]
    assert first["r"] == [0, 0, 0, 0, 0, 1] and first["connected_graph"] == "14"
    cases = []

    def add(name, record, error):
        cases.append((name, record if isinstance(record, list) else [record], error))

    x = copy.deepcopy(first)
    x["vertex_counts"][0] += 1
    add("wrong_all_vertex_count", x, "all-vertex graph sizes")
    x = copy.deepcopy(first)
    x["p"][0] = -1
    add("invalid_global_unknown_suffix", x, "one global unknown suffix")
    x = copy.deepcopy(first)
    x["prefix_length"] += 1
    add("wrong_declared_prefix_length", x, "prefix length")
    found = False
    for record in original:
        for block, bound in [("p", record["profile"][1]), ("q", record["profile"][5]), ("r", record["profile"][8])]:
            if bound >= 2 and record[block][0] == 0:
                x = copy.deepcopy(record)
                x[block][0] = 1
                add("first_use_violation", x, "first-use output labels")
                found = True
                break
        if found:
            break
    assert found
    for delta, name in [(1, "raw_completion_count_plus_one"), (-1, "raw_completion_count_minus_one")]:
        x = copy.deepcopy(first)
        x["raw_short_completions"] = str(int(x["raw_short_completions"]) + delta)
        add(name, x, "exact unrestricted raw completion count")
    add("duplicate_prefix", [copy.deepcopy(first), copy.deepcopy(first)], "strict per-profile lexicographic order")
    base = next(record for record in original if record["connected_graph"] == "03" and -1 in record["p"] + record["q"] + record["r"])
    child = copy.deepcopy(base)
    for block in ["p", "q", "r"]:
        if -1 in child[block]:
            child[block][child[block].index(-1)] = 0
            break
    child["prefix_length"] += 1
    _, U, _, _, _, V, _, _, W, _ = child["profile"]
    child["raw_short_completions"] = str(U ** child["p"].count(-1) * V ** child["q"].count(-1) * W ** child["r"].count(-1))
    # Both individual records are valid.  The stream must reject their overlap.
    checker.check_record(base, 27)
    checker.check_record(child, 27)
    add("ancestor_and_descendant_prefixes", [copy.deepcopy(base), child], "prefix-free cylinders")
    x = copy.deepcopy(first)
    x["r"][-1] = 0
    add("disconnected_known_edge_graph", x, "connected graph and03 priority")

    results = []
    for name, records, error in cases:
        path = DEST / (name + ".jsonl.gz")
        receipt = DEST / (name + ".unexpected_pass.json")
        assert not receipt.exists()
        write_records(path, records)
        process = subprocess.run([sys.executable, str(CHECKER), str(path), "--expected-arrows", "27", "--out", str(receipt)],
                                 capture_output=True, text=True)
        (DEST / (name + ".stdout")).write_text(process.stdout)
        (DEST / (name + ".stderr")).write_text(process.stderr)
        assert process.returncode != 0 and error in process.stderr and not receipt.exists(), (name, process.returncode, process.stderr)
        results.append({"case": name, "status": "REJECTED_AS_REQUIRED", "exit_code": process.returncode,
                        "expected_error": error, "input_sha256": sha(path)})

    # One known P edge and one known Q edge connect both vertices of graph03.
    # Its completely unknown R block has 2^129 literal suffixes.
    large = {"profile": [1, 1, 1, 1, 1, 1, 1, 1, 2, 129],
             "p": [0], "q": [0], "r": [-1] * 129, "connected_graph": "03",
             "vertex_counts": [2, 131], "prefix_length": 2, "raw_short_completions": str(2 ** 129)}
    assert int(large["raw_short_completions"]) > 2 ** 128 - 1
    path = DEST / "positive_unbounded_integer.jsonl.gz"
    receipt = DEST / "positive_unbounded_integer.verified.json"
    write_records(path, [large])
    process = subprocess.run([sys.executable, str(CHECKER), str(path), "--expected-arrows", "144", "--out", str(receipt)],
                             capture_output=True, text=True)
    assert process.returncode == 0, process.stderr
    proof = json.loads(receipt.read_text())
    assert proof["records"] == 1 and proof["partial_raw_short_completions"] == str(2 ** 129)

    result = {"status": "PASS_PARTIAL_LONG_PREFIX_NEGATIVE_CONTROLS", "negative_cases": results,
              "positive_bigint_control": {"raw_short_completions": str(2 ** 129), "exceeds_unsigned_128_bits": True,
                                          "input_sha256": sha(path), "receipt_sha256": sha(receipt)},
              "actual_positive_source_records": len(original), "positive_source_sha256": sha(SOURCE),
              "checker_sha256": sha(CHECKER), "control_driver_sha256": sha(Path(__file__)),
              "scope_note": "New malformed fixtures and one synthetic arithmetic control; none is a search-scope premise."}
    out = ROOT / "certificates/partial_long/negative_controls_verified.json"
    assert not out.exists()
    out.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "negative_cases": len(results), "positive_bigint_bits": 130}))


if __name__ == "__main__":
    main()
