#!/usr/bin/env python3
"""Complete normalized C2-Rees ideals plus identity and one outside element."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    two = list(itertools.product(range(2), repeat=2))
    perms = [(0, 1), (1, 0)]
    states = list(itertools.product(range(2), repeat=3))
    encode = {v: i + 1 for i, v in enumerate(states)}
    classes = []
    families = []
    for sandwich in (0, 1):
        def mul(x, y):
            i, g, j = states[x - 1]
            k, h, l = states[y - 1]
            return encode[i, (g + h + sandwich * j * k) % 2, l]

        automorphisms = set()
        for rows, cols, delta, eps in itertools.product(perms, perms, two, two):
            p = (0,) + tuple(
                encode[rows[i], (g + delta[i] + eps[j]) % 2, cols[j]]
                for i, g, j in states
            ) + (9,)
            if all(p[mul(x, y)] == mul(p[x], p[y]) for x in range(1, 9) for y in range(1, 9)):
                automorphisms.add(p)
        actors = []
        labelled = []
        catalog = {}
        for rows, cols, delta, eps in itertools.product(two, two, two, two):
            if not all(
                (eps[j] + sandwich * cols[j] * k
                 - sandwich * j * rows[k] - delta[k]) % 2 == 0
                for j in range(2) for k in range(2)
            ):
                continue
            actor = {"rows": rows, "columns": cols, "left_group": delta, "right_group": eps}
            actors.append(actor)
            base = [[-1] * 10 for _ in range(10)]
            for a in range(10):
                base[0][a] = base[a][0] = a
            for x, (i, g, j) in enumerate(states, 1):
                base[9][x] = encode[rows[i], (g + delta[i]) % 2, j]
                base[x][9] = encode[i, (g + eps[j]) % 2, cols[j]]
                for y in range(1, 9):
                    base[x][y] = mul(x, y)
            for square in range(10):
                table = [row[:] for row in base]
                table[9][9] = square
                if not all(table[table[a][b]][c] == table[a][table[b][c]]
                           for a in range(10) for b in range(10) for c in range(10)):
                    continue
                word = "".join(map(str, itertools.chain.from_iterable(table)))
                labelled.append(word)
                images = []
                for p in automorphisms:
                    out = [0] * 100
                    for a in range(10):
                        for b in range(10):
                            out[10 * p[a] + p[b]] = p[table[a][b]]
                    images.append("".join(map(str, out)))
                key = min(images)
                b2 = int(rows[1] - rows[0] == cols[1] - cols[0])
                if key not in catalog:
                    catalog[key] = {
                        "sandwich_bit": sandwich,
                        "canonical_table": key,
                        "H2_Q": b2,
                        "representative_actor": actor,
                        "representative_square": square,
                        "representative_table": word,
                        "labelled_orbit_size": 0,
                    }
                assert catalog[key]["H2_Q"] == b2
                catalog[key]["labelled_orbit_size"] += 1
        rows = sorted(catalog.values(), key=lambda x: x["canonical_table"])
        classes.extend(rows)
        families.append({
            "sandwich_bit": sandwich,
            "ideal_automorphisms": [list(p) for p in sorted(automorphisms)],
            "compatible_actors": len(actors),
            "labelled_associative_tables": len(labelled),
            "ordinary_classes": len(rows),
            "positive_H2_classes": sum(row["H2_Q"] != 0 for row in rows),
            "labelled_set_sha256": hashlib.sha256(("\n".join(sorted(labelled)) + "\n").encode()).hexdigest(),
        })
    result = {
        "status": "COMPLETE_PRODUCER_REQUIRES_INDEPENDENT_CHECK",
        "order": 10,
        "minimal_group": "C2",
        "minimal_rows": 2,
        "minimal_columns": 2,
        "outside_elements": [0, 9],
        "scope": "All order-ten monoids with nontrivial minimal group and positive rational H2 lie in these two normalized Rees-ideal families.",
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "families": families,
        "ordinary_classes": len(classes),
        "positive_H2_classes": sum(row["H2_Q"] != 0 for row in classes),
        "classes": classes,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in ("status", "ordinary_classes", "positive_H2_classes", "families")}))


if __name__ == "__main__":
    main()
