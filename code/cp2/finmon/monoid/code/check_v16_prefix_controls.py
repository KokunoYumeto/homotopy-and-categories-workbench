#!/usr/bin/env python3
"""Actual tree-record controls plus independently built disallowed-size graphs."""
import argparse
import copy
import gzip
import hashlib
import json
import subprocess
import sys
from pathlib import Path


def components(n, edges):
    # Deliberately use disjoint-set unions, rather than either checker's BFS.
    parent = list(range(n))
    def root(v):
        while parent[v] != v:
            parent[v] = parent[parent[v]]
            v = parent[v]
        return v
    for a, b in edges:
        parent[root(a)] = root(b)
    return len({root(i) for i in range(n)})


def recompute(record):
    A, U, _, _, B, V, _, C, W, D = record["profile"]
    p, q, r = record["p"], record["q"], record["r"]
    vertices = [A * V + U * C, B * W + V * D]
    edges03 = [(a * V + q[b * C + c], A * V + p[a * B + b] * C + c)
               for a in range(A) for b in range(B) for c in range(C)
               if p[a * B + b] >= 0 and q[b * C + c] >= 0]
    edges14 = [(b * W + r[c * D + d], B * W + q[b * C + c] * D + d)
               for b in range(B) for c in range(C) for d in range(D)
               if q[b * C + c] >= 0 and r[c * D + d] >= 0]
    counts = [components(vertices[0], edges03), components(vertices[1], edges14)]
    flat = p + q + r
    record["prefix_length"] = next((i for i, x in enumerate(flat) if x < 0), len(flat))
    record["vertex_counts"] = vertices
    record["raw_short_completions"] = str(U ** p.count(-1) * V ** q.count(-1) * W ** r.count(-1))
    return counts


def set_winner(record):
    counts = recompute(record)
    A, U, _, _, B, V, _, C, W, D = record["profile"]
    record.pop("tree_stalk_gate", None)
    record.pop("component_counts", None)
    if counts[0] == 1:
        graph, tree = "03", False
    elif counts[1] == 1:
        graph, tree = "14", False
    elif counts[0] == 2 and (U <= 2 or (A <= 2 and B <= 3)):
        graph, tree = "03", True
    elif counts[1] == 2 and (W <= 2 or (D <= 2 and C <= 3)):
        graph, tree = "14", True
    else:
        raise ValueError("no valid gate")
    record["connected_graph"] = graph
    if tree:
        record.update(tree_stalk_gate=True, component_counts=counts)
    return record


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("actual_stream", type=Path)
    ap.add_argument("--cpp", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    python_checker = Path(__file__).parent / "check_partial_long_prunes_v16.py"
    trees = {}
    singleton = None
    with gzip.open(args.actual_stream, "rt") as stream:
        for line in stream:
            record = json.loads(line)
            if record.get("tree_stalk_gate"):
                trees.setdefault(record["connected_graph"], record)
            elif singleton is None:
                singleton = record
            if set(trees) == {"03", "14"} and singleton is not None:
                break
    assert set(trees) == {"03", "14"} and singleton is not None
    controls = []
    def run(name, records, valid):
        path = args.out_dir / f"{name}.jsonl.gz"
        with gzip.open(path, "wt") as f:
            for record in records:
                f.write(json.dumps(record, separators=(",", ":")) + "\n")
        checked = []
        for kind, command in [
            ("python", [sys.executable, str(python_checker)]),
            ("cpp", [str(args.cpp)]),
        ]:
            output = args.out_dir / f"{name}.{kind}.json"
            assert not output.exists()
            result = subprocess.run(command + [str(path), "--out", str(output)],
                                    capture_output=True, text=True)
            if valid:
                assert result.returncode == 0, (name, kind, result.stderr)
                checked.append(json.loads(output.read_text()))
            else:
                assert result.returncode != 0 and not output.exists(), (name, kind)
            controls.append({"case": name, "checker": kind, "accepted": valid,
                             "returncode": result.returncode, "stderr": result.stderr.strip()})
        if valid:
            assert checked[0]["ordered_record_and_graph_comparison_sha256"] == checked[1]["ordered_record_and_graph_comparison_sha256"]
            assert checked[0]["profile_counts"] == checked[1]["profile_counts"]
    for graph, record in trees.items():
        assert recompute(copy.deepcopy(record)) == record["component_counts"]
        run("actual_tree_" + graph, [record], True)
    run("actual_singleton", [singleton], True)
    base = trees["03"]
    bad = copy.deepcopy(base); bad.pop("tree_stalk_gate")
    run("missing_tree_flag", [bad], False)
    bad = copy.deepcopy(base); bad["tree_stalk_gate"] = False
    run("false_tree_flag", [bad], False)
    bad = copy.deepcopy(base); bad["tree_stalk_gate"] = 1
    run("integer_tree_flag", [bad], False)
    bad = copy.deepcopy(base); bad["component_counts"][0] += 1
    run("wrong_component_count", [bad], False)
    bad = copy.deepcopy(base); bad["connected_graph"] = "14"
    run("wrong_gate_priority", [bad], False)
    bad = copy.deepcopy(singleton)
    bad["tree_stalk_gate"] = True; bad["component_counts"] = recompute(bad)
    run("singleton_cannot_claim_tree", [bad], False)
    bad = copy.deepcopy(base); bad["raw_short_completions"] = str(int(bad["raw_short_completions"]) + 1)
    run("wrong_raw_count", [bad], False)
    run("duplicate_tree_prefix", [base, base], False)
    # Exactly two known03 components, but U=3 and A=3 violate both source
    # tree size alternatives; the other graph has three components.
    forbidden = {
        "profile": [3, 3, 1, 1, 4, 1, 1, 1, 3, 3],
        "p": [0, 1, 0, 1] * 3, "q": [0] * 4, "r": [0, 1, 2],
        "connected_graph": "03", "tree_stalk_gate": True,
    }
    forbidden["component_counts"] = recompute(forbidden)
    assert forbidden["component_counts"] == [2, 3]
    run("two_components_disallowed_source_sizes", [forbidden], False)
    A, U, L, X, B, V, T, C, W, D = forbidden["profile"]
    dual = {
        "profile": [D, W, T, X, C, V, L, B, U, A],
        "p": [forbidden["r"][c * D + d] for d in range(D) for c in range(C)],
        "q": [forbidden["q"][b * C + c] for c in range(C) for b in range(B)],
        "r": [forbidden["p"][a * B + b] for b in range(B) for a in range(A)],
        "connected_graph": "14", "tree_stalk_gate": True,
    }
    dual["component_counts"] = recompute(dual)
    assert dual["component_counts"] == [3, 2]
    run("two_components_disallowed_sink_sizes", [dual], False)
    # Give a valid certified prefix an additional assigned cell. Both
    # records separately satisfy a gate; together their cylinders overlap.
    ancestor = None
    with gzip.open(args.actual_stream, "rt") as stream:
        for line in stream:
            record = json.loads(line)
            if record.get("tree_stalk_gate") and -1 in record["p"] + record["q"] + record["r"]:
                ancestor = record
                break
    assert ancestor is not None
    descendant = copy.deepcopy(ancestor)
    for key in ["p", "q", "r"]:
        if -1 in descendant[key]:
            descendant[key][descendant[key].index(-1)] = 0
            break
    set_winner(descendant)
    run("valid_descendant_alone", [descendant], True)
    run("overlapping_tree_prefixes", [ancestor, descendant], False)
    source_files = [python_checker, Path(__file__).parent / "check_partial_long_prunes_v16.cpp",
                    Path(__file__).parent / "check_universal_short_prunes.cpp", Path(__file__)]
    receipt = {
        "status": "PASS_V16_ACTUAL_TREE_AND_NEGATIVE_CONTROLS",
        "actual_stream_sha256": hashlib.sha256(args.actual_stream.read_bytes()).hexdigest(),
        "sources": {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in source_files},
        "controls": controls,
        "positive_cases": sum(c["accepted"] for c in controls) // 2,
        "negative_cases": sum(not c["accepted"] for c in controls) // 2,
    }
    output = args.out_dir / "controls_verified.json"
    output.write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({k: receipt[k] for k in ("status", "positive_cases", "negative_cases")}))


if __name__ == "__main__":
    main()
