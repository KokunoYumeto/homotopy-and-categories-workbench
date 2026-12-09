#!/usr/bin/env python3
"""Supplement the earlier monoid audit with exact mathematical source bindings.

This checker imports no constructor, relation-space enumerator, or projective
checker.  It preserves all earlier certificates and receipts.  Their literal
projective/bar checks are joined by the exact certificate SHA256; this new
receipt independently reconstructs actor multiplication and the affine
cocycle, and joins every certificate to its lattice hull or literal subset.
"""
from pathlib import Path
from itertools import product
from collections import Counter
import csv
import gzip
import hashlib
import json
import re
import time

ROOT = Path(__file__).resolve().parents[1]
C = ROOT / "certificates"


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


class Audit:
    def __init__(self):
        self.inputs = {}
        self.certificates = []
        self.support_tables = []
        self.counts = Counter()

    def bind(self, name):
        path = C / name
        digest = sha(path)
        if name in self.inputs:
            assert self.inputs[name] == digest, (name, "input changed during audit")
        self.inputs[name] = digest
        return digest

    def read(self, name):
        self.bind(name)
        with (gzip.open(C / name, "rt") if name.endswith(".gz") else (C / name).open()) as f:
            return json.load(f)

    def literal(self, name, data, expected_actors, expected_L, origin,
                verification=None, support=False, actors_key="actors", table_key="table",
                matrix_key="balanced_matrix_with_zero_row_column"):
        A = data[actors_key]
        L = data[matrix_key]
        T = data[table_key]
        assert A == expected_actors, (name, "actors differ from exact source")
        assert L == expected_L, (name, "balanced matrix differs from exact source")
        s, r = len(L), len(L[0])
        assert all(len(row) == r for row in L)
        assert all(v == 0 for v in L[0]) and all(row[0] == 0 for row in L)
        assert all(type(v) is int for row in L for v in row)
        keys = [tuple(map(tuple, a)) for a in A]
        assert len(set(keys)) == len(A)
        index = {a: i for i, a in enumerate(keys)}
        assert all(len(a) == 2 and len(a[0]) == r and len(a[1]) == s for a in A)
        assert all(type(v) is int and 0 <= v < r for a in A for v in a[0])
        assert all(type(v) is int and 0 <= v < s for a in A for v in a[1])
        assert all(len(row) == len(A) for row in T) and len(T) == len(A)
        # Independent direct composition: left actor acts on row coordinates,
        # right actor acts on column coordinates, in reverse order.
        for x, (sigma, tau) in enumerate(A):
            for y, (alpha, beta) in enumerate(A):
                result = (tuple(sigma[alpha[i]] for i in range(r)),
                          tuple(beta[tau[j]] for j in range(s)))
                assert result in index, (name, x, y, "actor set not closed")
                assert type(T[x][y]) is int and T[x][y] == index[result], (name, x, y, "literal product")
        # Check the actual balancing equation as well as the origin equality.
        for sigma, tau in A:
            for j, i in product(range(1, s), range(1, r)):
                assert L[tau[j]][i] - L[tau[0]][i] == L[j][sigma[i]] - L[j][sigma[0]], (name, "balance")
        cocycle_entries = 0
        if "cocycle" in data:
            u = data["cocycle"]
            assert len(u) == len(A) and all(len(row) == len(A) for row in u)
            for x, (_, tau) in enumerate(A):
                for y, (sigma, _) in enumerate(A):
                    assert type(u[x][y]) is int and u[x][y] == L[tau[0]][sigma[0]], (name, x, y, "affine cocycle")
                    cocycle_entries += 1
        digest = self.bind(name)
        if verification is not None:
            assert verification["status"] == "PASS", name
            assert verification["certificate_sha256"] == digest, (name, "prior literal check hash")
        item = {"certificate": name, "certificate_sha256": digest, "origin": origin,
                "shape": [r, s], "order": len(A), "literal_product_equations": len(A) ** 2,
                "balancing_equations": len(A) * (r - 1) * (s - 1),
                "affine_cocycle_entries": cocycle_entries,
                "prior_literal_projective_check_joined": verification is not None}
        (self.support_tables if support else self.certificates).append(item)
        self.counts["literal_product_equations"] += item["literal_product_equations"]
        self.counts["balancing_equations"] += item["balancing_equations"]
        self.counts["affine_cocycle_entries"] += cocycle_entries
        self.counts["cocycle_certificates"] += int(cocycle_entries > 0)
        return item


def canonical_actors(h, r, s):
    identity = [list(range(r)), list(range(s))]
    band = [[[i] * r, [j] * s] for i in range(r) for j in range(s)]
    assert identity in h["actors"] and all(x in h["actors"] for x in band)
    return [identity] + band + [a for a in h["actors"] if a != identity and a not in band]


def zero_padded(f, r, s):
    assert len(f) == (r - 1) * (s - 1)
    return [[0] * r] + [[0] + f[j * (r - 1):(j + 1) * (r - 1)] for j in range(s - 1)]


def structural_case(L):
    s, r = len(L), len(L[0])
    if all(L[j][i] * L[k][h] == L[j][h] * L[k][i]
           for j, k, i, h in product(range(s), range(s), range(r), range(r))):
        return "rank-one balanced matrix"
    if len({tuple(row) for row in L}) < s or len({tuple(L[j][i] for j in range(s)) for i in range(r)}) < r:
        return "duplicate row or column"
    return None


def main():
    start = time.monotonic()
    audit = Audit()
    lattice = {}
    metadata = {}
    full_names = set()
    shape_counts = []
    for r, s, spaces, orbits, rank_one in [(3, 3, 111, 13, 6), (3, 4, 2767, 53, 21),
                                           (3, 5, 68719, 214, 71), (4, 4, 169323, 577, 149)]:
        name = f"relation_lattice_{r}x{s}.json"
        d = audit.read(name)
        receipt = audit.read(name[:-5] + "_verified.json")
        assert d["complete"] and receipt["status"] == "PASS"
        assert receipt["certificate_sha256"] == audit.bind(name)
        assert (d["proper_relation_spaces"], d["orbit_count"]) == (spaces, orbits)
        assert (receipt["proper_relation_spaces"], receipt["permutation_orbits"]) == (spaces, orbits)
        H = {h["orbit"]: h for h in d["orbits"]}
        assert len(H) == orbits
        lattice[r, s] = H
        records = audit.read(f"hull_prefixes_{r}x{s}.json")
        targets = {i for i, h in H.items() if h["H2_rational_rank"] == 1}
        assert len(targets) == rank_one and len(records) == rank_one
        assert {z["orbit"] for z in records} == targets
        for rec in records:
            no = rec["orbit"]
            h = H[no]
            assert len(h["balanced_forms"]) == 1
            L = zero_padded(h["balanced_forms"][0], r, s)
            assert rec["shape"] == [r, s] and rec["balanced_matrix"] == L
            assert rec["hull_order"] == len(h["actors"])
            kind = structural_case(L)
            assert rec.get("structural_case") == kind, (r, s, no, "structural partition")
            metadata[r, s, no] = rec
            if kind is None:
                assert not rec.get("error")
                assert rec["name"] == f"hull_{r}x{s}_{no}"
                full_names.add(rec["name"] + ".json")
        shape_counts.append({"shape": [r, s], "all_rank_one_H2_hulls": rank_one,
                             "structural": sum(z.get("structural_case") is not None for z in records),
                             "literal_prefixes": sum(z.get("structural_case") is None for z in records)})

    prior = audit.read("projective_prefix_batch_verified.json")
    assert len(prior) == 129
    batch = {rec["file"]: rec for rec in prior}
    assert len(batch) == len(prior)
    allowed_sources = {}
    character_links = []
    for r, s, no in [(3, 3, 11), (3, 4, 38), (3, 5, 198), (3, 5, 200)]:
        stem = f"hull_{r}x{s}_{no}"
        source = audit.read(stem + ".json")
        prune = audit.read(stem + "_character_prune.json")
        receipt = audit.read(stem + "_character_prune_verified.json")
        assert receipt["status"] == "PASS" and receipt["source_sha256"] == audit.bind(stem + ".json")
        assert prune["source"] == stem + ".json"
        expected_targets = {stem + f"_allowed_{i}.json" for i in range(len(prune["maximal_sets"]))}
        assert {z["file"] for z in receipt["maximal_allowed_targets"]} == expected_targets
        # Exact target choices are bound to the separately checked maximal-set
        # scope.  Their multiplication is independently reconstructed below.
        for i, S in enumerate(prune["maximal_sets"]):
            assert S == sorted(set(S)) and set(range(1 + r * s)) <= set(S)
            assert set(S) <= set(prune["allowed_actors"])
            allowed_sources[stem + f"_allowed_{i}.json"] = (source, S, stem + "_character_prune.json", i)
        character_links.append({"source": stem + ".json", "scope": stem + "_character_prune.json",
                                "maximal_targets": len(expected_targets)})
    assert set(batch) == full_names | set(allowed_sources) | {"hull_3x4_40_cup.json"}

    def hull_expected(name):
        match = re.fullmatch(r"hull_(\d+)x(\d+)_(\d+)(?:_cup)?\.json(?:\.gz)?", name)
        assert match, name
        r, s, no = map(int, match.groups())
        h = lattice[r, s][no]
        assert h["H2_rational_rank"] == 1
        return (canonical_actors(h, r, s), zero_padded(h["balanced_forms"][0], r, s),
                {"kind": "complete_relation_lattice_hull", "file": f"relation_lattice_{r}x{s}.json", "orbit": no})

    for name, rec in sorted(batch.items()):
        assert rec["status"] == "PASS" and rec["exit_code"] == 0
        data = audit.read(name)
        if name in allowed_sources:
            source, S, scope, i = allowed_sources[name]
            expected = [source["actors"][x] for x in S]
            L = source["balanced_matrix_with_zero_row_column"]
            origin = {"kind": "maximal_character_allowed_subset", "scope": scope,
                      "maximal_set_index": i, "actor_indices": S}
        else:
            expected, L, origin = hull_expected(name)
        audit.literal(name, data, expected, L, origin, rec["verification"])

    ambient = [223, 359, 448, 454, 455, 495, 499]
    for no in ambient:
        name = f"hull_4x4_{no}_cup.json.gz"
        expected, L, origin = hull_expected(name)
        v = audit.read(f"hull_4x4_{no}_cup_verified.json")
        audit.literal(name, audit.read(name), expected, L, origin, v)

    residuals = audit.read("bounded4_residual_cups.json")
    assert len(residuals) == 43
    residual_by_name = {x["name"]: x for x in residuals}
    assert len(residual_by_name) == len(residuals)
    stream_manifest = {x["file"]: x for x in audit.read("bounded4_stream_manifest.json")}
    selected = set()
    residual_streams = []
    for no, expected_count in [(216, 10), (217, 17), (221, 16)]:
        inp_name = f"bounded4_{no}_input.json"
        inp = audit.read(inp_name)
        inp_v = audit.read(f"bounded4_{no}_input_verified.json")
        assert inp_v["status"] == "PASS" and inp_v["sha256"] == audit.bind(inp_name)
        A, L, origin = hull_expected(f"hull_4x4_{no}.json")
        audit.literal(inp_name, inp, A, L, origin, support=True, matrix_key="balanced_matrix")
        stream = f"bounded4_{no}_homology.tsv.gz"
        assert audit.bind(stream) == stream_manifest[stream]["compressed_sha256"]
        count = 0
        nrows = 0
        with gzip.open(C / stream, "rt") as f:
            for ix, row in enumerate(csv.DictReader(f, delimiter="\t")):
                nrows += 1
                b2, b3, b4 = map(int, row["betti_2_3_4"].split(","))
                if b2 != 1 or b3 != 0 or b4 == 0:
                    continue
                name = f"bounded4_{no}_residual_{ix}"
                assert name in residual_by_name
                rec = residual_by_name[name]
                S = list(range(17)) + list(map(int, row["actors"].split(",")))
                assert S == sorted(set(S)) and len(S) == int(row["order"])
                assert rec["orbit"] == no and rec["actors"] == S and rec["status"] == "PASS"
                assert rec["certificate"] == name + ".json.gz"
                expected = [A[x] for x in S]
                origin = {"kind": "bounded_image_homology_residual", "ambient": inp_name,
                          "stream": stream, "data_row_index": ix, "actor_indices": S}
                audit.literal(rec["certificate"], audit.read(rec["certificate"]), expected, L, origin, rec["verification"])
                selected.add(name)
                count += 1
        assert count == expected_count and nrows == stream_manifest[stream]["data_rows"]
        residual_streams.append({"stream": stream, "all_rows": nrows, "exact_selected_rows": count})
    assert selected == set(residual_by_name)

    # Join the exceptional order-23 hull to the canonical lattice orbit before
    # binding its two minimal candidates and the three explicit control files.
    hull_name = "cp23_hull.json"
    hull = audit.read(hull_name)
    hv = audit.read("cp23_hull_verified.json")
    assert hv["status"] == "PASS" and hv["certificate_sha256"] == audit.bind(hull_name)
    h = lattice[3, 5][164]
    L = zero_padded(h["balanced_forms"][0], 3, 5)
    audit.literal(hull_name, hull, h["actors"], L,
                  {"kind": "complete_relation_lattice_hull", "file": "relation_lattice_3x5.json", "orbit": 164},
                  support=True, actors_key="hull_actors", table_key="hull_table", matrix_key="balanced_matrix")
    assert hull["CP2_homology_candidates"] == hv["candidate_indices"] == [1412, 1651]
    candidate_actors = {}
    for ix in hull["CP2_homology_candidates"]:
        S = hull["closed_subsets"][ix]
        ordered = [hull["identity"]] + hull["band"] + sorted(set(S) - set(hull["band"]) - {hull["identity"]})
        assert len(S) == len(ordered) == 23 and set(S) == set(ordered)
        A = [hull["hull_actors"][x] for x in ordered]
        candidate_actors[ix] = A
        name = f"cp23_candidate_{ix}.json"
        v = audit.read(f"cp23_candidate_{ix}_verified.json")
        audit.literal(name, audit.read(name), A, L,
                      {"kind": "complete_exceptional_hull_subset", "file": hull_name,
                       "closed_subset_index": ix, "ordered_actor_indices": ordered}, v)
    for name, receipt in [("cp23_literal.json", "cp23_verified.json"),
                          ("cp23_generic_control.json", "cp23_generic_control_verified.json"),
                          ("cp23_prefix_control.json", "cp23_prefix_control_verified.json")]:
        v = audit.read(receipt)
        audit.literal(name, audit.read(name), candidate_actors[1412], L,
                      {"kind": "same_literal_actors_as_minimal_candidate", "file": "cp23_candidate_1412.json"}, v)

    assert len(audit.certificates) == 184 and len(audit.support_tables) == 4
    assert len({x["certificate"] for x in audit.certificates}) == 184
    # Bind the verifier sources whose already-passed exact mathematical checks
    # are reused here; no old checker or certificate is modified by this audit.
    verifier_sources = {}
    for name in ["relation_lattice_check.py", "projective_prefix_check.py", "character_prune_check.py",
                 "bounded4_input_check.py", "bounded4_check.cpp", "cp23_hull_check.py", "independent_check.py"]:
        path = ROOT / "code" / name
        if path.exists():
            verifier_sources["code/" + name] = sha(path)
    result = {
        "status": "PASS_ALL_EARLIER_MONOID_SOURCE_BINDINGS",
        "scope": "All 247 rank-one-H2 hull records; all 129 earlier projective-prefix batch certificates, seven ambient 4x4 cup certificates, 43 exact bounded-image residual cup certificates, two order-23 candidates, and three explicit controls. This supplements rather than modifies earlier projective/resolution checks.",
        "rank_one_H2_hulls": sum(x["all_rank_one_H2_hulls"] for x in shape_counts),
        "shape_counts": shape_counts,
        "projective_certificates": len(audit.certificates),
        "support_tables": len(audit.support_tables),
        **dict(audit.counts),
        "character_subset_source_links": character_links,
        "bounded_residual_exact_stream_joins": residual_streams,
        "certificates": audit.certificates,
        "support_table_bindings": audit.support_tables,
        "inputs": [{"path": name, "sha256": digest} for name, digest in sorted(audit.inputs.items())],
        "reused_verifier_sources": verifier_sources,
        "checker_sha256": sha(Path(__file__)),
        "seconds": time.monotonic() - start,
    }
    target = C / "monoid_source_bindings_verified.json"
    assert not target.exists(), "This supplemental receipt is immutable; choose a new filename for a later version."
    target.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ["status", "rank_one_H2_hulls", "projective_certificates", "support_tables",
                                                 "literal_product_equations", "affine_cocycle_entries", "seconds"]}))


if __name__ == "__main__":
    main()
