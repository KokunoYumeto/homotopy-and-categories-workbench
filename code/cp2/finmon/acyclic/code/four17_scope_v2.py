"""Exact join of fresh four17 cardinalities with two new proved reductions.

The base ledger was freshly enumerated by four17_scope.py. This continuation
retains every base row, adds named proof reasons, and freezes the new literal
residual ledger. It makes no composition-census completion claim.
"""
import collections, hashlib, itertools, json
from pathlib import Path

ROOT=Path('FINMON_CP2/acyclic')

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    source=ROOT/'outputs/four17_scope_full.json';old=json.loads(source.read_text())
    assert old['canonical_profiles']==34218 and old['residual_profiles']==1154
    eight=set()
    for a,b,c,s,t in itertools.product(range(8,10),range(1,3),range(1,3),range(2,5),range(2,5)):
        if a+b+c+s+t+2==17:eight.add((1,0,0,1,0,a,s,t,0,0,b,0,0,0,0,c))
    for b,s in ((2,1),(1,2)):eight.add((1,0,0,2,0,1,s,2,0,0,b,0,0,0,0,8))
    eight.add((1,0,1,1,0,8,0,3,0,0,1,1,0,0,0,1))
    assert len(eight)==8
    pending=[];newly=collections.Counter();previous=0;observed=set()
    for row in old['rows']:
        p=tuple(row['hom_matrix']);h=[p[4*i:4*i+4] for i in range(4)]
        reasons=list(row['proof_reasons']);before=bool(reasons)
        edges=[(i,j) for i in range(4) for j in range(i+1,4) if h[i][j]]
        height_one=not any(h[i][j] and h[j][k] for i in range(4) for j in range(i+1,4) for k in range(j+1,4))
        if height_one and len(edges)>3:
            reasons.append('CP2:A-height-one-support')
            if not before:newly['height_one_graph_retract']+=1
        if p in eight:
            observed.add(p);reasons.append('CP2:A-four17-large-corner-profiles')
            if not before:newly['eight_large_corner_matrices']+=1
        row['proof_reasons']=sorted(set(reasons))
        if not before:previous+=1
        if not reasons:pending.append(p)
    assert previous==1154 and observed==eight
    assert newly=={'height_one_graph_retract':65,'eight_large_corner_matrices':8}
    assert len(pending)==1081 and max(max(p[5*i] for i in range(4)) for p in pending)==7
    ledger=ROOT/'outputs/four17_profiles_v2.tsv'
    ledger.write_text(''.join(' '.join(map(str,p))+'\n' for p in pending))
    full=Path('/tmp/finmon_four17_acyclic/scope_v2.json')
    old.update(status='PROFILE_REDUCTION_ONLY_NOT_A_COMPLETED_CENSUS',proved_profiles=len(old['rows'])-len(pending),residual_profiles=len(pending),new_reductions=dict(newly),previous_scope_sha256=digest(source))
    old['residual_corner_max_histogram']=dict(collections.Counter(max(p[5*i] for i in range(4)) for p in pending))
    old['proof_reason_incidence']=dict(collections.Counter(r for row in old['rows'] for r in row['proof_reasons']))
    old['max_residual_normalized_pairs']=max(row['normalized_pairs'] for row in old['rows'] if not row['proof_reasons'])
    full.write_text(json.dumps(old,indent=2)+'\n')
    out={k:v for k,v in old.items() if k!='rows'}
    out.update(source_sha256=digest(Path(__file__)),proof_sha256=digest(ROOT/'notes/four17_scope_reductions.tex'),residual_ledger_sha256=digest(ledger),scope_sha256=digest(full))
    (ROOT/'outputs/four17_scope_v2_summary.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))

if __name__=='__main__':main()
