#!/usr/bin/env python3
"""Negative controls for the separately written exhaustive positive-band checker."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--checker", type=Path, required=True)
    ap.add_argument("--fixture", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    lines = args.fixture.read_text().splitlines()
    valid = subprocess.run([str(args.checker), "2", "2", "6", str(args.fixture)],
                           capture_output=True, text=True)
    assert valid.returncode == 0, valid.stderr
    cases = {"missing_class": lines[1:], "duplicate_literal": lines + [lines[0]]}
    fields = lines[0].split("\t")
    wrong_rank = fields[:]
    wrong_rank[3] = str(int(fields[3]) + 1)
    cases["wrong_exact_H2"] = ["\t".join(wrong_rank)] + lines[1:]
    corrupt = fields[:]
    table = list(corrupt[4])
    table[0] = "1"
    corrupt[4] = "".join(table)
    cases["wrong_identity"] = ["\t".join(corrupt)] + lines[1:]
    existing = {line.split("\t")[4] for line in lines}
    # A distinct relabelling of a reported class must be rejected as an
    # ordinary-isomorphism duplicate, not merely as a duplicate literal word.
    rename = [0, 3, 4, 1, 2, 5]
    relabelled = None
    for line in lines:
        values = line.split("\t")
        t = [int(x) for x in values[4]]
        out = [0] * 36
        for a in range(6):
            for b in range(6):
                out[6 * rename[a] + rename[b]] = rename[t[6 * a + b]]
        word = "".join(map(str, out))
        if word not in existing:
            values[4] = word
            relabelled = "\t".join(values)
            break
    assert relabelled is not None
    cases["duplicate_ordinary_class"] = lines + [relabelled]
    records = []
    folder = args.out.parent / "negative_fixture_files"
    folder.mkdir(parents=True, exist_ok=True)
    for name, altered in cases.items():
        file = folder / f"{name}.tsv"
        file.write_text("\n".join(altered) + "\n")
        result = subprocess.run([str(args.checker), "2", "2", "6", str(file)],
                                capture_output=True, text=True)
        assert result.returncode != 0, (name, result.stdout)
        assert '"status":"PASS' not in result.stdout
        records.append({"case": name, "returncode": result.returncode,
                        "stderr": result.stderr.strip(),
                        "input_sha256": hashlib.sha256(file.read_bytes()).hexdigest()})
    receipt = {
        "status": "PASS_POSITIVE_SOURCE_CHECKER_NEGATIVE_CONTROLS",
        "valid_fixture_result": json.loads(valid.stdout),
        "negative_controls": records,
        "checker_source_sha256": hashlib.sha256((Path(__file__).parent / "check_positive_ten_compact.cpp").read_bytes()).hexdigest(),
        "checker_binary_sha256": hashlib.sha256(args.checker.read_bytes()).hexdigest(),
        "control_source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    args.out.write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"status": receipt["status"], "rejected": len(records)}))


if __name__ == "__main__":
    main()
