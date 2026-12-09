#!/usr/bin/env python3
"""Exact seven-piece scope/source join for every positive-H2 order10 monoid."""
import argparse
import hashlib
import itertools
import json
from collections import Counter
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
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    own = Path(__file__).resolve().parent.parent
    shapes = [(2, 2), (2, 3), (3, 2), (2, 4), (4, 2), (3, 3)]
    expected_counts = [151930, 2584, 2584, 16, 16, 1]
    families = []
    bound_sources = {}
    hist = Counter()
    band_count = 0
    derived = args.root / "band_sources_10.tsv"
    combined = args.root / "all_positive_sources_10.tsv"
    assert not derived.exists() and not combined.exists(), "Do not overwrite a completed catalog join"
    with derived.open("w") as d, combined.open("w") as all_out:
        all_out.write("index\torder\tminimal_rows\tminimal_columns\tminimal_group_order\tH2_Q\tideal_labels\ttable_word\n")
        for (r, c), expected in zip(shapes, expected_counts):
            prefix = args.root / f"r{r}_c{c}_n10"
            producer_path = prefix.with_suffix(".producer_complete.json")
            check_path = prefix.with_suffix(".compact_independent_verified.json" if (r, c) == (2, 2)
                                           else ".independent_verified.json")
            producer = json.loads(producer_path.read_text())
            check = json.loads(check_path.read_text())
            stream = prefix.with_suffix(".positive.tsv")
            before = sha(stream)
            assert check["status"] == "PASS_COMPLETE_POSITIVE_BAND_SCOPE"
            assert check["exact_producer_checker_scope_join"] is True
            assert before == producer["positive_file_sha256"] == check["positive_file_sha256"]
            assert sha(producer_path) == check["producer_receipt_sha256"]
            producer_source = own / "code/positive_corners_ten_sparse.cpp"
            checker_source = own / ("code/check_positive_ten_compact.cpp" if (r, c) == (2, 2)
                                    else "code/check_positive_ten.cpp")
            linker_source = own / ("code/check_source10_band_runs_compact.py" if (r, c) == (2, 2)
                                   else "code/check_source10_band_runs.py")
            for path, key in [(producer_source, "producer_source_sha256"),
                              (checker_source, "checker_source_sha256"),
                              (linker_source, "scope_linker_sha256")]:
                value = sha(path)
                assert value == check[key], (path, key)
                bound_sources[str(path)] = value
            assert producer["ordinary_positive_classes"] == check["ordinary_positive_classes"] == expected
            for pkey, ckey in [
                ("all_actor_multisets", "all_actor_multisets"),
                ("exact_positive_actor_multisets", "positive_actor_multisets"),
                ("positive_closed_multisets", "positive_closed_multisets"),
                ("labelled_positive_leaves", "literal_positive_leaves"),
            ]:
                assert producer[pkey] == check[ckey]
            number = 0
            previous = None
            with stream.open() as f:
                for line in f:
                    order, rr, cc, b2, word = line.rstrip().split("\t")
                    assert (int(order), int(rr), int(cc)) == (10, r, c)
                    assert len(word) == 100 and (previous is None or previous < word)
                    previous = word
                    b2 = int(b2)
                    assert b2 > 0
                    table = [int(x) for x in word]
                    row_maps = [[(table[10 * a + 1 + i * c] - 1) // c for i in range(r)] for a in range(10)]
                    col_maps = [[(table[10 * (1 + j) + a] - 1) % c for j in range(c)] for a in range(10)]
                    ideal = "".join(str(x) for x in range(1, r * c + 1))
                    d.write("\t".join([str(band_count), "10", str(r), str(c), word, ideal,
                                      "".join(map(str, itertools.chain.from_iterable(row_maps))),
                                      "".join(map(str, itertools.chain.from_iterable(col_maps)))]) + "\n")
                    all_out.write("\t".join(map(str, [band_count, 10, r, c, 1, b2, ideal, word])) + "\n")
                    band_count += 1
                    number += 1
                    hist[str(b2)] += 1
            assert number == expected and sha(stream) == before
            families.append({
                "shape": [r, c, 1], "ordinary_positive_classes": number,
                "positive_catalog": {"path": str(stream), "sha256": before},
                "producer_receipt": {"path": str(producer_path), "sha256": sha(producer_path)},
                "independent_receipt": {"path": str(check_path), "sha256": sha(check_path)},
                "labelled_positive_tables": check["literal_positive_leaves"],
                "independent_DFS_nodes": check["independent_DFS_nodes"],
            })
        group_path = own / "certificates/source10_c2_rees.json"
        group_check_path = own / "certificates/source10_c2_rees_verified.json"
        groups = json.loads(group_path.read_text())
        group_check = json.loads(group_check_path.read_text())
        assert group_check["status"] == "PASS_COMPLETE_C2_REES_ORDER10_SOURCE_SCOPE"
        assert group_check["input_sha256"] == sha(group_path)
        assert group_check["source_sha256"] == sha(own / "code/source10_c2_rees.py")
        assert group_check["checker_sha256"] == sha(own / "code/check_source10_c2_rees.py")
        states = list(itertools.product(range(2), repeat=3))
        encode = {state: i + 1 for i, state in enumerate(states)}
        group_positive = 0
        representative_equations = 0
        for row in groups["classes"]:
            bit = row["sandwich_bit"]
            rep = [int(x) for x in row["representative_table"]]
            actor = row["representative_actor"]
            for x, (i, g, j) in enumerate(states, 1):
                assert rep[90 + x] == encode[actor["rows"][i], (g + actor["left_group"][i]) % 2, j]
                assert rep[10 * x + 9] == encode[i, (g + actor["right_group"][j]) % 2, actor["columns"][j]]
                representative_equations += 2
                for y, (k, h, l) in enumerate(states, 1):
                    assert rep[10 * x + y] == encode[i, (g + h + bit * j * k) % 2, l]
                    representative_equations += 1
            assert rep[99] == row["representative_square"]
            autos = next(f["ideal_automorphisms"] for f in groups["families"] if f["sandwich_bit"] == bit)
            candidates = []
            for p in autos:
                transformed = [0] * 100
                for a, b in itertools.product(range(10), repeat=2):
                    transformed[10 * p[a] + p[b]] = p[rep[10 * a + b]]
                candidates.append("".join(map(str, transformed)))
            assert min(candidates) == row["canonical_table"], "actor/representative/canonical source join"
            if row["H2_Q"] > 0:
                all_out.write("\t".join(map(str, [band_count + group_positive, 10, 2, 2, 2,
                                                 row["H2_Q"], "12345678", row["canonical_table"]])) + "\n")
                group_positive += 1
                hist[str(row["H2_Q"])] += 1
        assert group_positive == group_check["positive_H2_classes"] == 14
    assert band_count == 157131 and band_count + group_positive == 157145
    result = {
        "status": "PASS_COMPLETE_ORDER10_POSITIVE_SOURCE_CATALOG",
        "ordinary_positive_classes": band_count + group_positive,
        "band_classes": band_count,
        "nontrivial_minimal_group_classes": group_positive,
        "rational_H2_dimension_histogram": dict(sorted(hist.items(), key=lambda x: int(x[0]))),
        "band_families": families,
        "group_family": {
            "catalog": {"path": str(group_path), "sha256": sha(group_path)},
            "independent_receipt": {"path": str(group_check_path), "sha256": sha(group_check_path)},
            "representative_actor_and_ideal_product_equations": representative_equations,
            "all_22_representatives_bound_to_canonical_words": True,
        },
        "derived_band_inputs": {"path": str(derived), "sha256": sha(derived), "rows": band_count},
        "combined_catalog": {"path": str(combined), "sha256": sha(combined), "rows": band_count + group_positive},
        "bound_source_hashes": bound_sources,
        "join_source_sha256": sha(__file__),
        "scope": "All ordinary order10 monoids with positive rational H2. No eighteen-arrow biset profile is certified.",
        "interrupted_check_not_used": str(args.root / "r2_c2_n10.independent.stdout.json"),
    }
    args.out.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in ("status", "ordinary_positive_classes", "band_classes",
                                           "nontrivial_minimal_group_classes", "rational_H2_dimension_histogram")}))


if __name__ == "__main__":
    main()
