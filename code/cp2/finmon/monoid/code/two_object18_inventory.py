#!/usr/bin/env python3
"""Fresh integer scope inventory; no eighteen-arrow search is certified here."""
import argparse
import hashlib
import json
import math
from collections import Counter
from pathlib import Path


EXPECTED = [
    (5, 4, 9), (5, 5, 8), (5, 6, 7), (5, 7, 6), (5, 8, 5), (5, 9, 4),
    (6, 4, 8), (6, 5, 7), (6, 6, 6), (6, 7, 5), (6, 8, 4),
    (7, 3, 8), (7, 4, 7), (7, 5, 6), (7, 6, 5), (7, 7, 4),
    (8, 3, 7), (8, 4, 6), (8, 5, 5), (8, 6, 4),
    (9, 3, 6), (9, 4, 5), (9, 5, 4), (10, 3, 5), (10, 4, 4),
]
EXCEPTIONS = {
    (5, 3, 10): "CP2:A-baseline-right-zero-three-six",
    (6, 3, 9): "CP2:A-baseline-right-zero-three-six",
    (11, 3, 4): "CP2:A-right-zero-four-states",
}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    # Enumerate all positive triples independently of the displayed remainder.
    raw = sorted(
        (m, n, 18 - m - n)
        for m in range(5, 18)
        for n in range(1, 18)
        if 18 - m - n >= 1
    )
    assert len(raw) == math.comb(18 - 5 - 1 - 1 + 2, 2) == 78
    reduced = [p for p in raw if p[1] >= 3 and p[2] >= 4]
    assert len(reduced) == math.comb(18 - 5 - 3 - 4 + 2, 2) == 28
    residual = [p for p in reduced if p not in EXCEPTIONS]
    assert residual == EXPECTED
    records = []
    for p in raw:
        if p[1] <= 2:
            status, gate = "analytic_small_corner", "CP2:A-two-object-small-corner-eighteen"
        elif p[2] <= 3:
            status, gate = "analytic_at_most_three_cross", "universal_one_two_and_three_cross"
        elif p in EXCEPTIONS:
            status, gate = "analytic_three_element_opposite", EXCEPTIONS[p]
        else:
            status, gate = "UNCOMPLETED_FINITE_PROFILE", None
        records.append({
            "profile": list(p),
            "source_requires_positive_rational_H2": True,
            "status": status,
            "gate": gate,
            "completed_finite_search_receipt": None,
        })
    here = Path(__file__).resolve().parent.parent
    result = {
        "status": "PASS_CARDINALITY_INVENTORY_ONLY",
        "scope_claim": "Every two-object18 candidate reduces to one of the 25 listed profiles, using the cited analytic proofs.",
        "does_not_claim": "No new finite profile or unrestricted eighteen-arrow exclusion is certified by this inventory.",
        "model": "GPT-6 Astra Pro",
        "effort": "not exposed",
        "arrow_budget": 18,
        "raw_positive_source_profiles": len(raw),
        "after_small_corner_and_cross_gates": len(reduced),
        "additional_analytic_profiles": {",".join(map(str, p)): gate for p, gate in EXCEPTIONS.items()},
        "residual_profiles": [list(p) for p in residual],
        "residual_count": len(residual),
        "status_counts": dict(sorted(Counter(r["status"] for r in records).items())),
        "source_hashes": {
            "monoid/code/two_object18_inventory.py": digest(__file__),
            "monoid/sections_two_object18_scope.tex": digest(here / "sections_two_object18_scope.tex"),
        },
        "profiles": records,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in (
        "status", "raw_positive_source_profiles",
        "after_small_corner_and_cross_gates", "residual_count", "status_counts"
    )}))


if __name__ == "__main__":
    main()
