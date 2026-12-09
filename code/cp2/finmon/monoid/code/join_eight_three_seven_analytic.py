#!/usr/bin/env python3
"""Bind all510 positive order-eight sources to complete analytic obstructions."""
from pathlib import Path
import collections,datetime,hashlib,itertools,json

ROOT=Path(__file__).resolve().parents[2]
RUNS=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented')
OUT=ROOT/'monoid/certificates/eight_three_seven_analytic_complete.json'
assert not OUT.exists()

def info(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):h.update(block)
    return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}

def read(p):return json.loads(p.read_text())

def resolve(s):
    p=Path(s)
    return p if p.is_absolute() else ROOT.parent/p if p.parts[0]==ROOT.name else ROOT/p

bound={}
def verify(value):
    if isinstance(value,dict):
        if 'path' in value and 'sha256' in value:
            p=resolve(value['path']);key=str(p)
            if key not in bound:bound[key]=info(p)
            assert bound[key]['sha256']==value['sha256'],p
            if 'bytes' in value:assert bound[key]['bytes']==value['bytes'],p
        for x in value.values():verify(x)
    elif isinstance(value,list):
        for x in value:verify(x)

def minimal_ideal(T):
    n=len(T)
    return set.intersection(*[{T[T[a][x]][b] for a in range(n) for b in range(n)} for x in range(n)])

def band_canonical(T):
    """All isomorphisms preserve the characteristic rectangular minimal ideal."""
    n=len(T);I=minimal_ideal(T);e=min(I)
    rows=sorted({T[x][e] for x in I});cols=sorted({T[e][x] for x in I})
    r,c=len(rows),len(cols);assert len(I)==r*c and 0 not in I
    assert {T[a][b] for a in rows for b in cols}==I
    outside=sorted(set(range(n))-I-{0});best=None
    for rr in itertools.permutations(rows):
        for cc in itertools.permutations(cols):
            for oo in itertools.permutations(outside):
                order=[0]+[T[a][b] for a in rr for b in cc]+list(oo)
                assert len(set(order))==n
                inv=[0]*n
                for i,a in enumerate(order):inv[a]=i
                word=''.join(str(inv[T[a][b]]) for a in order for b in order)
                if best is None or word<best:best=word
    return r,c,best

reviews=[ROOT/'outputs/eight_residual_families_root_review.json',
         ROOT/'outputs/extreme_idempotent_sources_root_review.json',
         ROOT/'outputs/idempotent_pair_sources_root_review.json',
         ROOT/'outputs/integral_idempotent_reductions_root_review.json',
         ROOT/'outputs/refined_engine_sources_root_review.json',
         ROOT/'monoid/certificates/eight_two_by_three_all_sources_hostile_review.json',
         ROOT/'converse/scope18/eight_two_by_three_all_sources_independent_review.json']
for p in reviews:
    d=read(p);assert str(d['status']).startswith('PASS');verify(d)
residual=read(reviews[0]);order8=next(x for x in residual['orders'] if x['order']==8)
assert residual['status']=='PASS_ROOT_SIX_TWO_BY_THREE_SOURCES_AND_TWO_COLUMN_TWO_OUTSIDE_FAMILY'
assert order8['all_rows']==510 and order8['remaining_after_adopted_cuts']==[]
source=Path(order8['source']['path']);assert info(source)==order8['source']
actor_root=ROOT/'outputs/actor_quotient_compression_root_review.json'
assert info(actor_root)['sha256']=='e03079919bc07321ff16f34c91fc77d937fdf5daf0177328fbc1abe842624ed1'
actor_proof=ROOT/'monoid/sections_actor_quotient_compression.tex'
assert info(actor_proof)['sha256']=='0a1e28862655a82fad8bd0b4b5295a20239f5ffd5d89cfe1c09bf7f7cc5e65f9'
six_path=Path(residual['six_source_literal_peer']['path']);six=read(six_path);verify(six)
assert six['source_indices']==[492,494,495,497,499,500]
six_rows={x['source_index']:x for x in six['records']}
two_path=Path(residual['two_column_scope']['path']);two=read(two_path);verify(two)
two8=next(x for x in two['orders'] if x['order']==8)
assert two8['qualifying_indices']==list(range(501,510))
two_rows={x['source_index']:x for x in two8['records']}
flags_path=RUNS/'refined_small_corners/proof_flags_verified.json'
flags=read(flags_path);verify(flags)
old=next(x for x in flags['orders'] if x['order']==8)
old_remaining=set(old['remaining_indices_before_other_theorems']);assert len(old_remaining)==69

rows=[];assoc=0;canonical=set();quotient_equations=0
for line in source.read_text().splitlines():
    z=line.split('\t');sid,m,r,c=map(int,z[:4]);assert sid==len(rows) and m==8
    word=list(map(int,z[4]));T=[word[8*j:8*j+8] for j in range(8)]
    K=list(map(int,z[5]));assert len(K)==r*c and minimal_ideal(T)==set(K)
    for a in range(8):
        assert T[0][a]==T[a][0]==a
        for b in range(8):
            for d in range(8):
                assert T[T[a][b]][d]==T[a][T[b][d]];assoc+=1
    for i in range(r):
        for j in range(c):
            for k in range(r):
                for l in range(c):assert T[K[i*c+j]][K[k*c+l]]==K[i*c+l]
    rr,cc,best=band_canonical(T);assert (rr,cc)==(r,c) and best not in canonical
    canonical.add(best)
    if (r,c)==(2,2):
        lookup={a:divmod(i,c) for i,a in enumerate(K)}
        actors=[]
        for a in range(8):
            sig=tuple(lookup[T[a][K[i*c]]][0] for i in range(r))
            tau=tuple(lookup[T[K[j]][a]][1] for j in range(c))
            for i in range(r):
                for j in range(c):
                    assert T[a][K[i*c+j]]==K[sig[i]*c+j]
                    assert T[K[i*c+j]][a]==K[i*c+tau[j]]
            actors.append((sig,tau))
        constants=[((i,i),(j,j)) for i in range(2) for j in range(2)]
        base=[((0,1),(0,1))]+constants
        if ((1,0),(1,0)) in actors:base.append(((1,0),(1,0)))
        assert set(actors)==set(base)
        target=[]
        for sig,tau in base:
            row=[]
            for sig2,tau2 in base:
                row.append(base.index((tuple(sig[sig2[i]] for i in range(2)),tuple(tau2[tau[j]] for j in range(2)))))
            target.append(row)
        rho=[base.index(x) for x in actors]
        assert rho[0]==0 and set(rho)==set(range(len(base)))
        for a in range(8):
            for b in range(8):assert rho[T[a][b]]==target[rho[a]][rho[b]];quotient_equations+=1
        assert {rho[x] for x in K}=={1,2,3,4}
        e=K[0];assert len({rho[T[x][e]] for x in range(8)})==2
        gate='general_two_by_two_actor_quotient'
        witness={'target_order':len(base),'quotient_map':rho,'target_table':target}
    elif sid in six_rows:
        assert (r,c)==(2,3) and six_rows[sid]['literal_table']==T
        gate='six_two_by_three_all_state_sources';witness={'source_index':sid}
    elif sid in two_rows:
        assert (r,c)==(3,2) and two_rows[sid]['literal_table']==T and 8-r*c==2
        gate='two_column_two_outside_graph';witness={'rows':r,'columns':c,'outside':8-r*c}
    else:
        assert sid in [493,496,498] and (r,c)==(2,3)
        extreme=next((e for e in range(1,8) if T[e][e]==e and {T[x][e] for x in range(8)}=={T[T[e][x]][e] for x in range(8)}),None)
        if extreme is not None:
            gate='semicentral_retract';witness={'idempotent':extreme}
        else:
            a,e=7,1;assert sid==493 and T[a][a]==a and T[e][e]==e and T[a][e]==T[e][a]==e
            for x in range(8):
                for u,v in [(T[a][x],T[e][x]),(T[x][a],T[x][e])]:assert u==v or {u,v}=={a,e}
                coeff=collections.Counter([T[a][x],T[x][e]]);coeff.subtract([T[e][x],T[x][a]])
                assert not any(coeff.values())
            gate='integral_idempotent_pair';witness={'pair':[a,e]}
    rows.append({'source_index':sid,'rows':r,'columns':c,'canonical_band_table':best,'gate':gate,'witness':witness})
assert len(rows)==510 and assoc==261120 and quotient_equations==31488
partition=dict(collections.Counter(x['gate'] for x in rows))
assert partition=={'general_two_by_two_actor_quotient':492,'six_two_by_three_all_state_sources':6,
                  'integral_idempotent_pair':1,'semicentral_retract':2,'two_column_two_outside_graph':9}
new_partition=dict(collections.Counter(x['gate'] for x in rows if x['source_index'] in old_remaining))
assert new_partition=={'general_two_by_two_actor_quotient':56,'six_two_by_three_all_state_sources':6,'two_column_two_outside_graph':7}

canonical_path=ROOT/'outputs/positive_corners/checked_canonical.tsv';checked=set()
for line in canonical_path.read_text().splitlines()[1:]:
    z=line.split('\t')
    if int(z[0])==8 and int(z[3])>0:
        w=list(map(int,z[4]));T=[w[8*j:8*j+8] for j in range(8)]
        r,c,canonical_word=band_canonical(T);assert [r,c]==list(map(int,z[1:3]))
        assert canonical_word not in checked;checked.add(canonical_word)
assert canonical==checked and len(checked)==510
census_path=ROOT/'outputs/positive_corners/independent_check.json';census=read(census_path)
assert census['status']=='PASS' and census['exact_positive_H2_Q_counts']==[1,5,43,510]
target_path=ROOT/'outputs/monoid_census/monoids_3_ordinary.tsv';required=[]
for tid,line in enumerate(target_path.read_text().splitlines()[1:]):
    w=list(map(int,line.split('\t')[0]));T=[w[3*j:3*j+3] for j in range(3)]
    I=minimal_ideal(T);columns={frozenset(T[a][x] for a in range(3)) for x in I}
    if len(columns)>1:
        assert I=={1,2} and all(T[a][b]==b for a in I for b in I)
        required.append({'target_index':tid,'table':T,'minimal_ideal':sorted(I)})
assert tid+1==7 and len(required)==1
result={'status':'PASS_COMPLETE_ORIENTED_EIGHT_THREE_SEVEN_ANALYTIC_SOURCE_PARTITION',
 'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'profile':[8,3,7],
 'source_catalog':info(source),'positive_source_classes':510,'all_source_associativity_equations':assoc,
 'canonical_positive_catalog':info(canonical_path),'canonical_positive_set_exact_equality':True,
 'canonicalization':'All row, column and remaining-outside permutations of the characteristic minimal rectangular ideal; identity fixed. Exact comparison with the independently complete positive-H2 catalog.',
 'positive_census_review':info(census_path),'nontrivial_minimal_group_source_classes':0,
 'complete_ordinary_target_catalog':info(target_path),'ordinary_target_classes':7,'required_opposite_classes':required,
 'source_class_partition':partition,'source_rows':rows,'remaining_source_indices':[],
 'frozen_refined_scope':info(flags_path),'previous_remaining_source_indices':sorted(old_remaining),
 'new_cuts_on_frozen_complement':new_partition,'two_by_two_quotient_multiplication_equations':quotient_equations,
 'dependencies':[info(p) for p in reviews+[actor_root,actor_proof,six_path,two_path]],
 'distinct_file_bindings_rehashed':len(bound),'program':info(Path(__file__)),
 'scope_note':'Complete(8,3,7) piece of the proved joint orientation. The three actual arrow-reducing cases use the proved<=17baseline; all other cases have all-state product or bounded graph obstructions. No finite action search, stopped run or partial certificate is a premise.'}
OUT.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'receipt':info(OUT),'partition':partition,'previous69':new_partition,'remaining':[]}))
