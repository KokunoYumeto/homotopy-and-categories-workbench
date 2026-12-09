#!/usr/bin/env python3
"""Literal101-hull and all small-state inputs for a square-only frontier.

No finite search is executed. The complete state1 case is fixed-state and
zero-square; all no-fixed-state forms at sizes2..5 are written explicitly.
"""
from pathlib import Path
from itertools import product,permutations
from collections import Counter
import datetime,gzip,hashlib,json

ROOT=Path(__file__).resolve().parents[2]
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19')
OUT=BASE/'faithful_hull_square11';OUT.mkdir(exist_ok=False)
(OUT/'band_inputs').mkdir()
def read(p):return json.loads(Path(p).read_text())
def info(p):
    p=Path(p);h=hashlib.sha256()
    with p.open('rb')as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
scope_path=ROOT/'monoid/certificates/three_by_two_faithful_hulls11_scope.json'
scope=read(scope_path);assert scope['status']=='PASS_COMPLETE_POSITIVE_THREE_BY_TWO_FAITHFUL_HULL_SCOPE_THROUGH11'
data_path=Path(scope['complete_hull_data']['path']);assert info(data_path)==scope['complete_hull_data']
data=read(data_path);assert len(data)==101
peer=ROOT/'acyclic/outputs/three_by_two_faithful_hulls11_independent_review.json'
z=read(peer);assert z['status'].startswith('PASS')and info(scope_path)['sha256']in json.dumps(z)
source_refs=[];equations=0
for n,expected in [(7,1),(8,5),(9,16),(10,29),(11,50)]:
    records=[r for r in data if r['order']==n];assert len(records)==expected
    lines=[];mapping=[]
    for local,row in enumerate(records):
        T=row['table'];A=row['ordered_actors'];assert len(T)==len(A)==n
        assert row['minimal_rows']==3 and row['minimal_columns']==2
        K=list(range(1,7))
        for a in range(n):
            assert T[0][a]==T[a][0]==a
            for b in range(n):
                for c in range(n):assert T[T[a][b]][c]==T[a][T[b][c]];equations+=1
            sig=tuple((T[a][1+2*i]-1)//2 for i in range(3))
            tau=tuple((T[1+j][a]-1)%2 for j in range(2))
            assert sig+tau==tuple(A[a])
        assert len({tuple(a)for a in A})==n
        word=''.join(chr(48+x)for r in T for x in r)
        sigs=''.join(chr(48+x)for a in A for x in a[:3])
        taus=''.join(chr(48+x)for a in A for x in a[3:])
        line='\t'.join(map(str,[local,n,3,2,word,'123456',sigs,taus]))+'\n'
        lines.append(line);mapping.append({'local_index':local,'hull_index':row['index'],
            'old_faithful_catalog_class':row['old_faithful_catalog_class'],
            'line_sha256':hashlib.sha256(line.encode()).hexdigest()})
    p=OUT/f'sources_{n}.tsv';p.write_text(''.join(lines))
    flags=OUT/f'proof_flags_{n}.tsv';flags.write_text('source_index\tproof_mask\n'+''.join(f'{i}\t0\n'for i in range(expected)))
    source_refs.append({'order':n,'source_classes':expected,'sources':info(p),'zero_flags':info(flags),'local_to_hull':mapping})
assert equations==110117

def canonical(maps,s):
    best=None
    for p in permutations(range(s)):
        inv=[p.index(x)for x in range(s)]
        candidate=tuple(p[f[inv[x]]]for f in maps for x in range(s))
        if best is None or candidate<best:best=candidate
    return best
families=[];band_equations=0;old=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_inputs')
for s,expected in [(2,1),(3,1),(4,2),(5,5)]:
    representatives={}
    # One regular2-point core. Every outside state has its unique row-choice tuple.
    maps=[tuple(j for x in range(s))for i in range(3)for j in range(2)]
    representatives[canonical(maps,s)]=2
    if s>=4:
        tuples=[()]if s==4 else list(product(range(2),repeat=3))
        for choices in tuples:
            maps=[]
            for i in range(3):
                for j in range(2):
                    f=[2*(x//2)+j for x in range(4)]
                    if s==5:f.append(2*choices[i]+j)
                    maps.append(tuple(f))
            representatives[canonical(maps,s)]=4
    assert len(representatives)==expected
    lines=[]
    for index,(key,core)in enumerate(sorted(representatives.items())):
        maps=[key[s*i:s*i+s]for i in range(6)]
        assert len(set(x for f in maps for x in f))==core
        assert not any(all(f[x]==x for f in maps)for x in range(s))
        for i in range(3):
            for j in range(2):
                for k in range(3):
                    for l in range(2):
                        for x in range(s):
                            assert maps[2*k+l][maps[2*i+j][x]]==maps[2*i+l][x]
                            band_equations+=1
        lines.append(' '.join(map(str,[index,core,0]+list(key)))+'\n')
    p=OUT/'band_inputs'/f'band_r3_c2_s{s}.tsv';p.write_text(''.join(lines))
    oldpath=old/f'band_r3_c2_s{s}.tsv';control=None
    if oldpath.exists():
        keys=[]
        for line in oldpath.read_text().splitlines():
            numbers=list(map(int,line.split()));assert len(numbers)==3+6*s and numbers[2]==0
            keys.append(canonical([numbers[3+s*i:3+s*(i+1)]for i in range(6)],s))
        assert len(keys)==expected and set(keys)==set(representatives)
        control={'old_input':info(oldpath),'canonical_state_orbit_sets_equal':True}
    if s==5:assert control is not None
    families.append({'states':s,'normal_forms':expected,'input':info(p),'old_exact_orbit_control':control})

# These old reason3 records have nonzero square and positiveH3; a square-only
# derivative must retain all eight as reason4, not discard them by H3.
old_control=BASE/'m10_r3_v2/m10_n3_s6_nineteen_frontier.complete_verified.json'
old_receipt=read(old_control)
assert old_receipt['status']=='PASS_M10_R3_FIFTY_FIVE_S6_FINITE_SCOPE'
assert old_receipt['producer']['positive_H3']==8
old_prefix=Path(old_receipt['executions']['producer']['command'][-2])
old_stream=Path(str(old_prefix)+'.certificates.tsv.gz')
control_stream=OUT/'eight_positive_H3_square_controls.tsv.gz';selected=[];all_records=0
with gzip.open(old_stream,'rt')as f,gzip.open(control_stream,'wt')as g:
    header=next(f);assert header=='source\ttarget\tcomposition\treason\talpha\tprimitive\n';g.write(header)
    for line in f:
        z=line.rstrip('\n').split('\t');assert len(z)==6;all_records+=1
        if int(z[3])==3:
            assert z[5]=='-';g.write(line)
            selected.append({'old_record_index':all_records-1,'literal_record_sha256':hashlib.sha256(line.encode()).hexdigest()})
assert len(selected)==8 and all_records==40900
proofs=[ROOT/'monoid/sections_three_by_two_faithful_hulls11.tex',
        ROOT/'monoid/sections_faithful_hull_fixed_states.tex',
        ROOT/'monoid/sections_band_quotient_integral_low_degree.tex']
result={'status':'PASS_LITERAL101_HULL_AND_COMPLETE_TWO_THROUGH_FIVE_STATE_INPUTS',
        'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'program':info(Path(__file__)),
        'faithful_hull_scope':info(scope_path),'faithful_hull_data':info(data_path),'independent_hull_review':info(peer),
        'source_classes':101,'source_families':source_refs,'source_associativity_equations':equations,
        'band_families':families,'band_action_equations':band_equations,
        'one_state_scope':'Every nonempty one-state act is fixed and has unconditional zero-square by the actual section lemma.',
        'old_complete_six_state_receipt':info(old_control),'old_full_certificate_stream':info(old_stream),
        'positive_controls':{'input':info(control_stream),'records':selected,'expected_new_reason':4,
                             'status':'EXTRACTED_REQUIRES_NEW_SQUARE_ONLY_CLASSIFIER_AND_INDEPENDENT_SQUARE_CHECK'},
        'proofs':[info(p)for p in proofs],
        'scope':'Input and positive-control extraction only. No new finite action search, square-only engine control, or CP2 exclusion is claimed.'}
p=OUT/'inputs_verified.json';p.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'receipt':info(p),'sources':101,'band_form_counts':[x['normal_forms']for x in families],'positive_controls':8}),flush=True)
