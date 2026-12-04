#!/usr/bin/env python3
"""Replay all five CP2 witness programs and compare six exact output files."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
PROGRAMS = ["certify_upper.py", "check_acyclic32.py",
            "verify_compression_independent.py",
            "verify_acyclic32_statement_only.py", "bind_printed_data.py"]
environment = os.environ.copy()
environment.pop("PYTHONOPTIMIZE", None)


def run(program, *arguments):
    completed = subprocess.run(
        [sys.executable, "-B", str(program), *(str(a) for a in arguments)],
        cwd=program.parent, env=environment, capture_output=True, text=True)
    if completed.returncode:
        sys.stdout.write(completed.stdout)
        sys.stderr.write(completed.stderr)
        raise RuntimeError(f"{program.name} exited {completed.returncode}")
    if completed.stderr:
        sys.stderr.write(completed.stderr)


results = []
with tempfile.TemporaryDirectory(prefix="cp2_replay_") as directory:
    work = Path(directory)
    code = work / "checks" / "code" / "cp2"
    certificates = work / "checks" / "certificates" / "cp2"
    code.mkdir(parents=True)
    certificates.mkdir(parents=True)
    for name in PROGRAMS:
        shutil.copyfile(ROOT / "code" / name, code / name)
    table = ROOT / "inputs" / "acyclic32_table.json"
    run(code / "certify_upper.py")
    run(code / "check_acyclic32.py", table, certificates / "acyclic32_unit_check.json")
    run(code / "verify_compression_independent.py")
    run(code / "verify_acyclic32_statement_only.py")
    run(code / "bind_printed_data.py", certificates / "upper22_certificate.json",
        certificates / "acyclic32_statement_only" / "certificate.json", table,
        certificates / "printed_data_result.json")
    outputs = {
        "upper22_certificate.json": certificates / "upper22_certificate.json",
        "acyclic32_unit_check.json": certificates / "acyclic32_unit_check.json",
        "finite_algebra_result.json": code / "finite_algebra_result.json",
        "acyclic32_statement_only/certificate.json":
            certificates / "acyclic32_statement_only" / "certificate.json",
        "acyclic32_statement_only/summary.json":
            certificates / "acyclic32_statement_only" / "summary.json",
        "printed_data_result.json": certificates / "printed_data_result.json",
    }
    for name, path in outputs.items():
        actual = path.read_bytes()
        expected = (ROOT / "expected" / name).read_bytes()
        if actual != expected:
            raise RuntimeError(f"Exact output comparison failed: {name}")
        results.append({"file": name, "status": "PASS",
                        "sha256": hashlib.sha256(actual).hexdigest()})
print(json.dumps({"status": "PASS", "programs": len(PROGRAMS),
                  "exact_outputs": results, "ignored_fields": []}, indent=2))
