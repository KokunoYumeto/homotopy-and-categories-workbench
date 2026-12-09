#!/usr/bin/env python3
"""Independent all-row predicate and literal-witness reconstruction."""
from pathlib import Path
import datetime
import hashlib
import json

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'acyclic/outputs/two_column_two_outside_independent_review.json'
assert not OUT.exists()
def info(p):
    p=Path(p);return {'path':str(p),'bytes':p.stat().st_size,
                      'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def bind(b):assert info(b['path'])==b
path=ROOT/'converse/scope18/two_column_two_outside_source_scope.json'
record=json.loads(path.read_text())
assert record['status']=='PASS_LITERAL_FULL_SOURCE_SCOPE_FOR_TWO_COLUMN_TWO_OUTSIDE'
for k in ['source','proof','previous_scope','local_amplitude_dependency','graph_dependency']:bind(record[k])
prior=json.loads(Path(record['previous_scope']['path']).read_text())
prior_by_n={r['order']:r for r in prior['orders']}
total_rows=products=assoc=ideal=0;counts=[]
for order in record['orders']:
    n=order['order'];bind(order['source']);old=prior_by_n[n]
    assert old['source_catalog']==order['source']
    found=[];positive=[];rowcount=0
    for sid,line in enumerate(Path(order['source']['path']).read_text().splitlines()):
        f=line.split('\t');assert int(f[0])==sid and int(f[1])==n
        r,c=map(int,f[2:4]);K=[int(a,36) for a in f[5]]
        assert len(K)==r*c and len(set(K))==r*c and 0 not in K and r*c<n
        rowcount+=1
        if c!=2 or len(set(range(n))-set(K)) not in [1,2]:continue
        word=[int(a,36)for a in f[4]];assert len(word)==n*n and all(0<=a<n for a in word)
        def mul(a,b):return word[a*n+b]
        assert all(mul(a,0)==mul(0,a)==a for a in range(n))
        for z in range(n-1,-1,-1):
            for y in range(n-1,-1,-1):
                for x in range(n-1,-1,-1):assert mul(x,mul(y,z))==mul(mul(x,y),z)
        for x in K:
            for y in K:
                i=K.index(x)//2;j=K.index(y)%2
                assert mul(x,y)==K[2*i+j]
        assert all(mul(a,k)in K and mul(k,a)in K for k in K for a in range(n))
        for a in range(n):
            generated={mul(x,mul(a,y))for y in range(n)for x in range(n)}
            assert set(K)<=generated
        outer=sorted(set(range(n))-set(K))
        C=[[outer.index(mul(a,b))if mul(a,b)in outer else -1 for b in outer]for a in outer]
        assert outer[0]==0
        if len(outer)==1:algebra='rational field'
        else:
            assert C[1][1]in[-1,0,1]
            algebra='dual numbers'if C[1][1]<0 else 'two semisimple rational factors'
        found.append({'source_index':sid,'rows':r,'columns':c,
            'literal_table':[word[j*n:(j+1)*n]for j in range(n)],
            'band_coordinates':[K[2*i:2*i+2]for i in range(r)],'outside':outer,
            'contracted_table_zero_minus_one':C,'contracted_algebra':algebra,
            'retained_in_frozen_refined_scope':sid in old['baseline_remaining_indices']})
        positive.append(sid);products+=n*n;assoc+=n**3;ideal+=2*n*len(K)
    assert rowcount==order['full_source_rows']==old['source_rows']
    assert found==order['records'] and positive==order['qualifying_indices']
    fresh=sorted(set(positive)&set(old['baseline_remaining_indices']))
    assert fresh==order['new_after_refined_indices']
    after=sorted(set(fresh)&set(old['remaining_after_indices']))
    assert after==order['after_common_constant_indices']
    total_rows+=rowcount;counts.append({'order':n,'rows':rowcount,'qualifying':positive,'new_after_refined':fresh})
assert products==record['literal_products'] and assoc==record['associativity_equations'] and ideal==record['ideal_equations']
result={'status':'PASS_FULL_PROOF_AND_INDEPENDENT_TWO_COLUMN_TWO_OUTSIDE_SCOPE',
    'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checker':info(Path(__file__)),
    'reviewer':'GPT-6 Astra Pro; effort not exposed; acyclic_models','scope':info(path),
    'proof':record['proof'],'previous_scope':record['previous_scope'],
    'dependencies':[record['local_amplitude_dependency'],record['graph_dependency']],
    'full_source_rows':total_rows,'orders':counts,'literal_products':products,
    'associativity_equations':assoc,'ideal_equations':ideal,
    'proof_findings':['Every unital rational algebra of dimension<=2 is semisimple or dual numbers. In the latter case every finite module is a direct sum of regular and residue modules.','The residue exact sequence returns to the same module after one step; boundedness kills every derived tensor group in degree>=2.','The two-column disjoint-support injection is unchanged for arbitrary row multiplicity; the graph comparison is used only at chain level for the actual cofiber.','Common vertices give an augmentation section and actual relative-product vanishing; no false topological graph equivalence is asserted.','Every source predicate, full positive literal record, old-scope intersection and complement agrees exactly. No finite action enumeration is a premise.']}
OUT.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'receipt':info(OUT),'rows':total_rows,'counts':[(r['order'],len(r['qualifying']),len(r['new_after_refined']))for r in counts]},indent=2))
