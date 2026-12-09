#!/usr/bin/env python3
"""Fresh, conservative cardinality ledger for the four-object17 problem.

Every discarded profile has a named proof in the new manuscript.  This is a
profile reduction, not a composition-table census or a completed lower bound.
"""
import itertools
import json
from collections import Counter
from pathlib import Path

HERE = Path("FINMON_CP2/acyclic/outputs")
K = 4
PERMS = tuple(itertools.permutations(range(K)))
PAIRS = tuple(itertools.combinations(range(K), 2))


def canonical(h):
    # Output remains upper triangular, so the DFS can use topological labels.
    keys = []
    for p in PERMS:
        a = tuple(h[p[i]][p[j]] for i in range(K) for j in range(K))
        if not any(a[4*i+j] for i in range(K) for j in range(i)):
            keys.append(a)
        b = tuple(h[p[j]][p[i]] for i in range(K) for j in range(K))
        if not any(b[4*i+j] for i in range(K) for j in range(i)):
            keys.append(b)
    return min(keys)


def components(h, objs):
    left = set(objs)
    ans = []
    while left:
        todo = [left.pop()]
        comp = set(todo)
        while todo:
            a = todo.pop()
            nxt = {b for b in left if h[a][b] or h[b][a]}
            left -= nxt
            comp |= nxt
            todo.extend(nxt)
        ans.append(comp)
    return ans


def h2zero(h, objs):
    for comp in components(h, objs):
        if len(comp) == 1:
            if h[next(iter(comp))][next(iter(comp))] > 4:
                return False
            continue
        size = sum(h[i][j] for i in comp for j in comp)
        if size <= 2*len(comp)+1:
            continue  # New H2-cost lemma.
        if all(h[i][j] <= 1 for i in comp for j in comp if i != j):
            continue  # Singleton support; at most three objects in a block.
        if all(h[i][i] <= 2 for i in comp) and not any(
            h[a][b] and h[b][c] for a, b, c in itertools.permutations(comp, 3)
        ):
            continue  # Semisimple corners and support height at most one.
        return False
    return True


def reasons(h):
    ans = []
    corners = [h[i][i] for i in range(K)]
    edges = [(i,j) for i,j in PAIRS if h[i][j]]
    parallel = [(i,j) for i,j in edges if h[i][j] > 1]
    p_excess = sum(h[i][j]-1 for i,j in edges)
    if not parallel:
        ans.append('singleton_support')
    if max(corners) <= 2:
        ans.append('semisimple_height_three')
    if p_excess <= 2 and max(corners) <= 4:
        ans.append('two_parallel_excesses')
    # Every global H2 class vanishes on a corner incident with a singleton:
    # the endpoint inclusion factors through the corresponding join.
    vanished = [corners[i] <= 4 or any(
        i != j and (h[i][j] == 1 or h[j][i] == 1) for j in range(K)
    ) for i in range(K)]
    nonserial = not any(
        b == c or h[b][c] for a,b in parallel for c,d in parallel
    )
    if nonserial and all(vanished):
        ans.append('nonserial_parallel_cut')
    for mask in range(1, (1 << K)-1):
        a = [i for i in range(K) if mask >> i & 1]
        b = [i for i in range(K) if not (mask >> i & 1)]
        if any(h[j][i] for i in a for j in b):
            continue
        if all(h[i][j] == 1 for i in a for j in b):
            ans.append('full_singleton_join')
        if h2zero(h,a) and h2zero(h,b):
            ans.append('zero_H2_two_block')
        if len(b) == 1:
            v = b[0]
            if corners[v] <= 4 and all(1 <= h[i][v] <= 2 for i in a):
                ans.append('small_sink_binary_stalks')
            if h2zero(h,a) and any(h[i][v] == 1 for i in a):
                ans.append('fixed_incoming_arrow')
        if len(a) == 1:
            v = a[0]
            if corners[v] <= 4 and all(1 <= h[v][j] <= 2 for j in b):
                ans.append('small_source_binary_stalks')
            if h2zero(h,b) and any(h[v][j] == 1 for j in b):
                ans.append('fixed_outgoing_arrow')
    for x in range(K):
        incoming = [(y,h[y][x]) for y in range(K) if y != x and h[y][x]]
        outgoing = [(y,h[x][y]) for y in range(K) if y != x and h[x][y]]
        unique = (len(incoming) == 1 and incoming[0][1] == 1 and corners[incoming[0][0]] == 1)
        unique |= (len(outgoing) == 1 and outgoing[0][1] == 1 and corners[outgoing[0][0]] == 1)
        removed = corners[x]+sum(z for y,z in incoming+outgoing)
        # At n=17 the independently proved three-object bound<=13 needs >=4 removed.
        if unique and removed >= 4:
            ans.append('singleton_comma_to_three_objects_at_most13')
    if len(edges) == 3:
        degree = [sum(i in e for e in edges) for i in range(K)]
        internal = [i for i in range(K) if degree[i] > 1]
        # Tree nerves are an iterated union of edge nerves along corners.
        # Internal corner H>=3=0 makes all edges bounded and H4 restriction
        # injective; the following edge tests are then valid.
        if all(corners[i] <= 5 for i in internal):
            good = True
            for i,j in edges:
                a,b,s = corners[i],corners[j],h[i][j]
                edge_good = s <= 2 or max(a,b) <= 4 or a+b+s <= 11
                # Fresh bounded-nine-act theorem, with exact orbit quotient.
                edge_good |= min(a,b) <= 2 and max(a,b) <= 9
                edge_good |= sorted((a,b)) == [3,5]
                good &= edge_good
            if good:
                ans.append('tree_edges_with_acyclic_high_intersections')
        center = next((i for i in range(K) if degree[i] == 3), None)
        if center is not None and corners[center] <= 9 and all(
            corners[i] <= 2 for i in range(K) if i != center
        ):
            ans.append('star_to_bounded_order9_act')
    return sorted(set(ans))


def compositions(total, length, prefix=()):
    if length == 1:
        yield prefix+(total,)
        return
    for first in range(1,total-length+2):
        yield from compositions(total-first,length-1,prefix+(first,))


def main():
    raw = 0
    profiles = set()
    supports = 0
    for mask in range(1,1 << len(PAIRS)):
        edges = [e for b,e in enumerate(PAIRS) if mask >> b & 1]
        r = [[0]*K for _ in range(K)]
        for i,j in edges:r[i][j] = 1
        if len(components(r,range(K))) != 1:
            continue
        if any(r[a][b] and r[b][c] and not r[a][c]
               for a,b,c in itertools.permutations(range(K),3)):
            continue
        supports += 1
        positions = [(i,i) for i in range(K)]+edges
        for values in compositions(17,len(positions)):
            h = [[0]*K for _ in range(K)]
            for (i,j),v in zip(positions,values):h[i][j]=v
            raw += 1
            profiles.add(canonical(h))
    rows = []
    residual = []
    incidences = Counter()
    for p in sorted(profiles):
        h = [p[4*i:4*i+4] for i in range(4)]
        why = reasons(h)
        pairs = sum((sum(h[i][j] for i in range(4))-1)*(sum(h[j])-1)
                    for j in range(4))
        rows.append({'hom_matrix':p,'proof_reasons':why,'normalized_pairs':pairs})
        incidences.update(why)
        if not why:residual.append(p)
    out = {'scope':'Connected acyclic-support four-object categories with exactly17 arrows with every corner order allowed by the budget; object permutations and opposition quotiented',
           'status':'PROFILE_REDUCTION_ONLY_NOT_A_COMPLETED_CENSUS',
           'topologically_labeled_supports':supports,'topologically_labeled_decorations':raw,
           'canonical_profiles':len(rows),'proved_profiles':len(rows)-len(residual),
           'residual_profiles':len(residual),'proof_reason_incidence':dict(incidences),
           'max_residual_normalized_pairs':max((r['normalized_pairs'] for r in rows if not r['proof_reasons']),default=0),
           'residual_corner_max_histogram':dict(Counter(max(p[5*i] for i in range(4)) for p in residual)),
           'rows':rows}
    # Full raw ledger is reproducible and large; preserve it outside the crowded
    # deliverable volume.  Keep the exact small residual list alongside code.
    tmp=Path('/tmp/finmon_four17_acyclic')
    tmp.mkdir(exist_ok=True)
    (tmp/'scope.json').write_text(json.dumps(out,indent=2)+'\n')
    (HERE/'four17_profiles.tsv').write_text(''.join(' '.join(map(str,p))+'\n' for p in residual))
    summary={k:v for k,v in out.items() if k!='rows'}
    (HERE/'four17_scope_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))


if __name__ == '__main__':main()
