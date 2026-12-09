#!/usr/bin/env python3
"""Exact Python/C++ record comparisons and adversarial prefix controls."""
from pathlib import Path
import copy
import gzip
import hashlib
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "certificates/partial_long"
CPP = Path("/tmp/check_partial_long_prunes_cpp")
PYTHON = ROOT / "code/check_partial_long_prunes.py"
FIELDS = ["status", "records", "connected_graph_counts", "partial_long03_pruned", "partial_long14_pruned",
          "partial_raw_short_completions", "profile_counts", "inputs", "ordered_record_and_graph_comparison_sha256"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compare(left, right):
    a, b = json.loads(left.read_text()), json.loads(right.read_text())
    for key in FIELDS:
        assert a[key] == b[key], (left.name, right.name, key)
    return {"python_receipt": left.name, "python_receipt_sha256": sha(left),
            "cpp_receipt": right.name, "cpp_receipt_sha256": sha(right),
            "records": a["records"], "ordered_record_and_graph_comparison_sha256": a["ordered_record_and_graph_comparison_sha256"],
            "python_seconds": a["seconds"], "cpp_seconds": b["seconds"], "all_mathematical_fields_identical": True}


def main():
    comparisons = [compare(DEST / f"five{n}_v14.verified.json", DEST / f"five{n}_v14.cpp_verified.json") for n in [27, 29]]
    with gzip.open(DEST / "five27_v14.verified.tsv.gz", "rb") as f:
        py_details = f.read()
    with gzip.open(DEST / "five27_v14.cpp_verified.tsv.gz", "rb") as f:
        cpp_details = f.read()
    assert py_details == cpp_details
    controls = json.loads((DEST / "negative_controls_verified.json").read_text())
    target = DEST / "negative_controls_cpp"
    target.mkdir(exist_ok=True)
    negative = []
    for record in controls["negative_cases"]:
        name = record["case"]
        source = DEST / "negative_controls" / (name + ".jsonl.gz")
        assert sha(source) == record["input_sha256"]
        out = target / (name + ".unexpected_pass.json")
        assert not out.exists()
        child = subprocess.run([str(CPP), str(source), "--expected-arrows", "27", "--out", str(out)], capture_output=True, text=True)
        (target / (name + ".stderr")).write_text(child.stderr)
        assert child.returncode != 0 and record["expected_error"] in child.stderr and not out.exists(), (name, child.stderr)
        negative.append({"case": name, "status": "REJECTED_AS_REQUIRED", "input_sha256": sha(source),
                         "exit_code": child.returncode, "observed_error": child.stderr.strip()})

    large_source = DEST / "negative_controls/positive_unbounded_integer.jsonl.gz"
    out = target / "positive_unbounded_integer.cpp_verified.json"
    child = subprocess.run([str(CPP), str(large_source), "--expected-arrows", "144", "--out", str(out)], capture_output=True, text=True)
    assert child.returncode == 0, child.stderr
    comparisons.append(compare(DEST / "negative_controls/positive_unbounded_integer.verified.json", out))

    # Independent Python comparison also checks addition across arbitrarily
    # many limbs, not merely multiplication within one raw-completion count.
    with gzip.open(large_source, "rt") as f:
        one = json.loads(next(f))
    two = copy.deepcopy(one)
    two["profile"][9] = 130
    two["r"].append(-1)
    two["vertex_counts"][1] += 1
    two["raw_short_completions"] = str(2 ** 130)
    combined = target / "two_unbounded_counts.jsonl.gz"
    with gzip.open(combined, "wt") as f:
        for item in [one, two]:
            f.write(json.dumps(item, separators=(",", ":")) + "\n")
    for label, command in [("python", [sys.executable, str(PYTHON)]), ("cpp", [str(CPP)])]:
        receipt = target / f"two_unbounded_counts.{label}_verified.json"
        child = subprocess.run(command + [str(combined), "--out", str(receipt)], capture_output=True, text=True)
        assert child.returncode == 0, child.stderr
        assert json.loads(receipt.read_text())["partial_raw_short_completions"] == str(2 ** 129 + 2 ** 130)
    comparisons.append(compare(target / "two_unbounded_counts.python_verified.json", target / "two_unbounded_counts.cpp_verified.json"))

    broken = target / "truncated_gzip.jsonl.gz"
    broken.write_bytes(large_source.read_bytes()[:-8])
    out = target / "truncated_gzip.unexpected_pass.json"
    assert not out.exists()
    child = subprocess.run([str(CPP), str(broken), "--out", str(out)], capture_output=True, text=True)
    (target / "truncated_gzip.stderr").write_text(child.stderr)
    assert child.returncode != 0 and "gzip CRC or EOF" in child.stderr and not out.exists(), child.stderr
    negative.append({"case": "truncated_gzip", "status": "REJECTED_AS_REQUIRED", "input_sha256": sha(broken),
                     "exit_code": child.returncode, "observed_error": child.stderr.strip()})

    result = {"status": "PASS_PARTIAL_PREFIX_CPP_PYTHON_EXACT_REGRESSION", "comparisons": comparisons,
              "full_27_uncompressed_per_record_TSV_identical": True, "full_27_per_record_TSV_sha256": hashlib.sha256(py_details).hexdigest(),
              "negative_cases": negative, "bigint_single_count": str(2 ** 129), "bigint_sum": str(2 ** 129 + 2 ** 130),
              "cpp_source_sha256": sha(ROOT / "code/check_partial_long_prunes.cpp"),
              "cpp_independent_support_source_sha256": sha(ROOT / "code/check_universal_short_prunes.cpp"),
              "python_source_sha256": sha(PYTHON), "regression_driver_sha256": sha(Path(__file__)),
              "scope_note": "Exact complete-stream regression plus malformed fixtures; search enumeration coverage remains a separate join."}
    path = DEST / "cpp_python_regression_verified.json"
    assert not path.exists()
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "actual_stream_records_compared": sum(x["records"] for x in comparisons[:2]),
                      "negative_cases": len(negative), "bigint_sum": result["bigint_sum"]}))


if __name__ == "__main__":
    main()
