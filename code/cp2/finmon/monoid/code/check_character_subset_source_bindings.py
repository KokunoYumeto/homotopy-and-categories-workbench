#!/usr/bin/env python3
"""Recompute the four character-pruned source scopes without old rewrites.

The old receipts bound their ambient hull but did not hash the prune JSON.
This supplemental checker derives the characters and entire allowed closure
lattice directly from the source table and balanced form, compares the exact
reported maximal subsets, and binds every target table, actor list and form.
It imports neither a constructor nor any earlier checker implementation.
"""
from pathlib import Path
from collections import deque
from itertools import product
import hashlib
import json
import time

ROOT = Path(__file__).resolve().parents[1]
C = ROOT / "certificates"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    start = time.monotonic()
    binding_path = C / "monoid_source_bindings_verified.json"
    binding = json.loads(binding_path.read_text())
    assert binding["status"] == "PASS_ALL_EARLIER_MONOID_SOURCE_BINDINGS"
    prior_hashes = {x["path"]: x["sha256"] for x in binding["inputs"]}
    prior_certificates = {x["certificate"]: x for x in binding["certificates"]}
    inputs = {}

    def read(name):
        path = C / name
        digest = sha(path)
        if name in prior_hashes:
            assert digest == prior_hashes[name], (name, "changed since source-binding audit")
        inputs[name] = digest
        return json.loads(path.read_text())

    records = []
    totals = {"cyclic_subgroups_recomputed": 0, "cocycle_equations": 0,
              "closure_lattice_nodes": 0, "adjoined_actor_closure_tests": 0,
              "maximal_target_tables": 0, "restricted_product_equations": 0}
    for r, s, no in [(3, 3, 11), (3, 4, 38), (3, 5, 198), (3, 5, 200)]:
        stem = f"hull_{r}x{s}_{no}"
        source_name = stem + ".json"
        prune_name = stem + "_character_prune.json"
        source = read(source_name)
        prune = read(prune_name)
        old = read(stem + "_character_prune_verified.json")
        assert old["status"] == "PASS" and old["source_sha256"] == inputs[source_name]
        assert prune["source"] == source_name and prune["shape"] == [r, s]
        A, T, L = source["actors"], source["table"], source["balanced_matrix_with_zero_row_column"]
        n = len(A)
        assert prune["order"] == n
        assert A[0] == [list(range(r)), list(range(s))]
        band = [[[i] * r, [j] * s] for i in range(r) for j in range(s)]
        assert A[1:1 + r * s] == band
        assert all(T[0][x] == x == T[x][0] for x in range(n))
        u = [[L[A[x][1][0]][A[y][0][0]] for y in range(n)] for x in range(n)]
        for x, y, z in product(range(n), repeat=3):
            assert T[T[x][y]][z] == T[x][T[y][z]]
            assert u[y][z] - u[T[x][y]][z] + u[x][T[y][z]] - u[x][y] == 0
        totals["cocycle_equations"] += n ** 3
        forbidden = {}
        for x in range(n):
            # Powers start at x^0=1, so a cyclic group of units includes 1.
            sequence = []
            position = {}
            y = 0
            while y not in position:
                position[y] = len(sequence)
                sequence.append(y)
                y = T[y][x]
            group = frozenset(sequence[position[y]:])
            identities = [e for e in group if all(T[e][h] == h == T[h][e] for h in group)]
            assert len(identities) == 1
            e = identities[0]
            g = T[e][x]
            assert {T[h][g] for h in group} == set(group)
            assert all(u[e][h] == u[e][e] == u[h][e] for h in group)
            value = sum(u[h][g] - u[e][e] for h in group)
            if value % len(group):
                forbidden[x] = {"cyclic_group": sorted(group), "group_identity": e,
                                "generator": g, "character_residue": value % len(group), "modulus": len(group)}
        totals["cyclic_subgroups_recomputed"] += n
        reported = {x["actor"]: x for x in prune["cyclic_character_exclusions"]}
        assert len(reported) == len(prune["cyclic_character_exclusions"]) and set(reported) == set(forbidden)
        for x, actual in forbidden.items():
            claim = reported[x]
            assert sorted(claim["cyclic_group"]) == actual["cyclic_group"]
            assert claim["group_identity"] == actual["group_identity"] and claim["generator"] == actual["generator"]
            assert claim["modulus"] == actual["modulus"]
            assert claim["character_sum"] % actual["modulus"] == actual["character_residue"]
        allowed = frozenset(set(range(n)) - set(forbidden))
        assert prune["allowed_actors"] == sorted(allowed)
        base = frozenset(range(1 + r * s))
        assert base <= allowed

        def closure(generators):
            current = set(generators)
            while True:
                fresh = {T[a][b] for a in current for b in current} - current
                if not fresh:
                    return frozenset(current)
                if not fresh <= allowed:
                    return None
                current.update(fresh)

        assert closure(base) == base
        # Every allowed submonoid contains base and is reached by adjoining
        # its elements one at a time.  A node is maximal precisely when none
        # of its missing allowed elements generates a valid proper extension.
        queue = deque([base])
        seen = {base}
        maxima = set()
        adjoining_tests = 0
        while queue:
            S = queue.popleft()
            maximal = True
            for x in sorted(allowed - S):
                adjoining_tests += 1
                extension = closure(S | {x})
                if extension is None:
                    continue
                assert S < extension
                maximal = False
                if extension not in seen:
                    seen.add(extension)
                    queue.append(extension)
            if maximal:
                maxima.add(S)
        assert maxima == {frozenset(S) for S in prune["maximal_sets"]}
        assert len(maxima) == len(prune["maximal_sets"])
        if "closed_subsets" in prune:
            assert seen == {frozenset(S) for S in prune["closed_subsets"]}
            assert len(seen) == len(prune["closed_subsets"]) == old["closed_submonoids"]
        else:
            assert maxima == {allowed} and old["closed_submonoids"] is None
        assert old["forbidden_actors"] == len(forbidden) and old["allowed_actors"] == len(allowed)
        totals["closure_lattice_nodes"] += len(seen)
        totals["adjoined_actor_closure_tests"] += adjoining_tests
        targets = []
        for i, S in enumerate(prune["maximal_sets"]):
            assert S == sorted(set(S))
            name = stem + f"_allowed_{i}.json"
            target = read(name)
            v = read(stem + f"_allowed_{i}_verified.json")
            assert v["status"] == "PASS" and v["certificate_sha256"] == inputs[name]
            assert prior_certificates[name]["certificate_sha256"] == inputs[name]
            assert target["actors"] == [A[x] for x in S]
            assert target["balanced_matrix_with_zero_row_column"] == L
            inverse = {x: j for j, x in enumerate(S)}
            for a, x in enumerate(S):
                for b, y in enumerate(S):
                    assert T[x][y] in inverse and target["table"][a][b] == inverse[T[x][y]]
            totals["restricted_product_equations"] += len(S) ** 2
            totals["maximal_target_tables"] += 1
            targets.append({"file": name, "sha256": inputs[name], "maximal_set_index": i, "actor_indices": S,
                            "literal_product_equations": len(S) ** 2})
        assert {x["file"] for x in targets} == {x["file"] for x in old["maximal_allowed_targets"]}
        records.append({"source": source_name, "source_sha256": inputs[source_name], "prune_record": prune_name,
                        "prune_record_sha256": inputs[prune_name], "order": n,
                        "forbidden": [{"actor": x, **value} for x, value in sorted(forbidden.items())],
                        "allowed_actors": sorted(allowed), "complete_allowed_closure_lattice_nodes": len(seen),
                        "adjoined_actor_closure_tests": adjoining_tests, "maximal_targets": targets})

    assert len(records) == 4 and totals["maximal_target_tables"] == 12
    result = {"status": "PASS_ALL_FOUR_CHARACTER_SUBSET_SOURCE_SCOPES", "scope": "Fresh complete character and allowed-submonoid reconstruction for all four earlier character-pruned hulls; exact maximal actor subsets, restricted tables and balanced forms bound to every existing target certificate.",
              **totals, "records": records,
              "previous_source_binding_receipt": {"file": binding_path.name, "sha256": sha(binding_path)},
              "inputs": [{"path": name, "sha256": digest} for name, digest in sorted(inputs.items())],
              "checker_sha256": sha(Path(__file__)), "seconds": time.monotonic() - start}
    out = C / "character_subset_source_bindings_verified.json"
    assert not out.exists(), "This supplemental receipt is immutable."
    out.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"], **totals, "seconds": result["seconds"]}))


if __name__ == "__main__":
    main()
