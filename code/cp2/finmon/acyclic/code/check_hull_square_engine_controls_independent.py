#!/usr/bin/env python3
"""No-import exact source/input/control audit of the square-only hull engines."""
from pathlib import Path
import datetime, gzip, hashlib, itertools, json, resource, subprocess, time

ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
BASE=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/faithful_hull_square11')
OUT=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews/hull_square_controls_001')
OUT.mkdir(exist_ok=False); resource.setrlimit(resource.RLIMIT_CORE,(0,0))
bindings={}
def ref(p):
    p=Path(p); h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def bind(r):
    p=r['path']
    if p not in bindings:bindings[p]=ref(p)
    actual=bindings[p]
    for k in ('bytes','sha256'):
        if k in r:assert r[k]==actual[k],(p,k)
    return actual
def walk(x):
    if isinstance(x,dict):
        if 'path' in x and 'sha256' in x:bind(x)
        else:
            for v in x.values():walk(v)
    elif isinstance(x,list):
        for v in x:walk(v)
def read(name):
    p=BASE/name;bind(ref(p));return json.loads(p.read_text())
der=read('engine_derivations.json');inp=read('inputs_verified.json')
build=read('builds_verified.json');control=read('controls_verified.json')
for x in (der,inp,build,control):walk(x)
assert der['status']=='EXACT_SQUARE_ONLY_ENGINE_DERIVATIONS_CONTROLS_PENDING'
assert inp['status']=='PASS_LITERAL101_HULL_AND_COMPLETE_TWO_THROUGH_FIVE_STATE_INPUTS'
assert build['status']=='PASS_FRESH_REPRODUCIBLE_SQUARE_ONLY_BUILDS'
assert control['status']=='PASS_SQUARE_ONLY_EIGHT_POSITIVE_CONTROLS_AND_COMPLETE_SMALL_SCOPES'

# Every source byte is recovered in both directions, independently of its deriver.
edits=[]
for d in der['derivations']:
    original=Path(d['parent']['path']).read_text();s=original
    for e in d['edits']:
        assert s.count(e['old'])==1;s=s.replace(e['old'],e['new'])
    child=Path(d['child']['path']).read_text();assert s==child
    for e in reversed(d['edits']):
        assert s.count(e['new'])==1;s=s.replace(e['new'],e['old'])
    assert s==original
    edits.append({'child':d['child'],'exact_edits':len(d['edits'])})
assert [d['exact_edits'] for d in edits]==[1,11,16,4,3]
assert len(build['builds'])==8
for r in build['builds']:
    assert r['exit_code']==0
    assert '-O1' in r['command'] and '-DNDEBUG' not in r['command']
for name,pair in build['binaries'].items():assert len(pair)==2 and pair[0]['sha256']==pair[1]['sha256']

# Reconstruct all source rows and zero flag bytes from the separately checked hull data.
data=json.loads(Path(inp['faithful_hull_data']['path']).read_text());assert len(data)==101
associativity=0
for fam in inp['source_families']:
    n=fam['order']; rows=[d for d in data if d['order']==n]
    expected=[];mapping=[]
    for i,r in enumerate(rows):
        T=r['table'];actors=r['ordered_actors'];assert len(T)==n
        for a,b,c in itertools.product(range(n),repeat=3):
            assert T[T[a][b]][c]==T[a][T[b][c]];associativity+=1
        assert all(T[0][i]==i==T[i][0] for i in range(n))
        sig=[];tau=[]
        for a in range(n):
            sr=[(T[a][1+2*i]-1)//2 for i in range(3)]
            tc=[(T[1+j][a]-1)%2 for j in range(2)]
            assert sr+tc==actors[a];sig+=sr;tau+=tc
        word=''.join(chr(48+x) for row in T for x in row)
        line='\t'.join([str(i),str(n),'3','2',word,'123456',''.join(chr(48+x)for x in sig),''.join(chr(48+x)for x in tau)])+'\n'
        expected.append(line)
        mapping.append({'local_index':i,'hull_index':r['index'],'old_faithful_catalog_class':r['old_faithful_catalog_class'],'line_sha256':hashlib.sha256(line.encode()).hexdigest()})
    assert ''.join(expected).encode()==Path(fam['sources']['path']).read_bytes()
    assert mapping==fam['local_to_hull'] and len(rows)==fam['source_classes']
    assert ('source_index\tproof_mask\n'+''.join(f'{i}\t0\n'for i in range(len(rows)))).encode()==Path(fam['zero_flags']['path']).read_bytes()
assert associativity==inp['source_associativity_equations']==110117

# Complete no-fixed-state band acts, generated from regular two-point core orbits.
# Every transient has one chosen core orbit for each of the three rows.
def canonical(fs,s):
    ans=[]
    for p in itertools.permutations(range(s)):
        q=[p.index(x) for x in range(s)]
        ans.append(tuple(p[f[q[x]]] for f in fs for x in range(s)))
    return min(ans)
band_counts=[0];band_equations=0
for fam in inp['band_families']:
    s=fam['states'];reps={}
    for cores in range(1,s//2+1):
        if cores>2:continue
        transient=list(range(2*cores,s))
        for choices in itertools.product(range(cores),repeat=3*len(transient)):
            fs=[]
            for row in range(3):
                for col in range(2):
                    f=[2*(x//2)+col for x in range(2*cores)]
                    f += [2*choices[3*j+row]+col for j in range(len(transient))]
                    fs.append(f)
            reps[canonical(fs,s)]=2*cores
    lines=[]
    for i,(key,core) in enumerate(sorted(reps.items())):
        fs=[key[s*j:s*(j+1)]for j in range(6)]
        for a,b,x in itertools.product(range(6),range(6),range(s)):
            wanted=2*(a//2)+(b%2)
            assert fs[b][fs[a][x]]==fs[wanted][x];band_equations+=1
        assert not any(all(f[x]==x for f in fs)for x in range(s))
        lines.append(' '.join(map(str,[i,core,0,*key]))+'\n')
    assert ''.join(lines).encode()==Path(fam['input']['path']).read_bytes()
    assert len(reps)==fam['normal_forms'];band_counts.append(len(reps))
    old=fam['old_exact_orbit_control']
    if old:
        oldkeys=[]
        for line in Path(old['old_input']['path']).read_text().splitlines():
            z=list(map(int,line.split()));oldkeys.append(canonical([z[3+s*j:3+s*(j+1)]for j in range(6)],s))
        assert len(oldkeys)==len(set(oldkeys))==len(reps) and set(oldkeys)==set(reps)
assert band_counts==[0,1,1,2,5] and band_equations==1368

# All twenty typed size profiles fit the actual machine-word capacities.
caps=[]
for m,s in itertools.product(range(7,12),range(2,6)):
    h=[[m-1,s],[0,2]];row=[1,1];counts=[]
    for degree in range(1,5):
        row=[sum(row[i]*h[i][j] for i in range(2)) for j in range(2)]
        counts.append(sum(row))
    assert m+3+s<=19 and counts[0]<=128 and counts[1]<=256 and counts[2]<=2048
    caps.append({'profile':[m,3,s],'normalized_chains_1_to4':counts})
assert max(x['normalized_chains_1_to4'][1]for x in caps)==164
assert max(x['normalized_chains_1_to4'][2]for x in caps)==1628

HEADER='source\ttarget\tcomposition\treason\talpha\tprimitive\n'
with gzip.open(inp['old_full_certificate_stream']['path'],'rt')as f:
    assert next(f)==HEADER;oldlines=list(f)
assert len(oldlines)==40900
positives=[(i,line)for i,line in enumerate(oldlines)if line.split('\t')[3]=='3']
assert len(positives)==8
with gzip.open(inp['positive_controls']['input']['path'],'rt')as f:assert f.read()==HEADER+''.join(l for i,l in positives)
assert [{'old_record_index':i,'literal_record_sha256':hashlib.sha256(l.encode()).hexdigest()}for i,l in positives]==inp['positive_controls']['records']
zeros=[(i,l)for i,l in enumerate(oldlines)if l.split('\t')[3]=='2'][:16]
with gzip.open(control['zero_controls']['old']['path'],'rt')as f:assert f.read()==HEADER+''.join(l for i,l in zeros)
assert [{'old_record_index':i,'sha256':hashlib.sha256(l.encode()).hexdigest()}for i,l in zeros]==control['zero_controls']['selection']

# Re-execute the closed controls into a separate immutable directory. All original
# outputs are compared literally or fieldwise; no original file is rewritten.
fresh=[];prefix_pairs=[]
for stage in control['observed_stages']:
    tag=stage['tag'];cmd=list(stage['command'])
    expected_success=tag not in {r['name']for r in control['negative_controls']}
    assert (stage['exit_code']==0)==expected_success
    original_stdout=Path(stage['stdout']['path']).read_text()
    if tag.endswith('_produce'):
        old=cmd[-2];new=str(OUT/Path(old).name);cmd[-2]=new;prefix_pairs.append((old,new))
    elif tag.endswith('_scope'):
        cmd[-2]=str(OUT/Path(cmd[-2]).name)
    elif tag.endswith('_link'):
        for key in ('--right-actions','--left-actions','--certificates','--out'):
            k=cmd.index(key)+1;cmd[k]=str(OUT/Path(cmd[k]).name)
    elif tag.endswith('_replay'):
        cmd[-1]=str(OUT/Path(cmd[-1]).name)
    elif tag.endswith('_literal'):
        cmd[-1]=str(OUT/Path(cmd[-1]).name)
    pstdout=OUT/(tag+'.stdout');pstderr=OUT/(tag+'.stderr');started=time.monotonic()
    with pstdout.open('wb')as f,pstderr.open('wb')as g:
        p=subprocess.run(cmd,stdout=f,stderr=g)
    observation={'tag':tag,'command':cmd,'exit_code':p.returncode,'seconds':time.monotonic()-started,'stdout':ref(pstdout),'stderr':ref(pstderr)}
    (OUT/(tag+'.observed.json')).write_text(json.dumps(observation,indent=2)+'\n')
    fresh.append(observation);assert (p.returncode==0)==expected_success,observation
    if expected_success:
        a=json.loads(original_stdout);b=json.loads(pstdout.read_text())
        assert {k:v for k,v in a.items()if k!='seconds'}=={k:v for k,v in b.items()if k!='seconds'},tag
    else:
        assert pstderr.read_bytes()==Path(stage['stderr']['path']).read_bytes(),tag
    print(json.dumps({'tag':tag,'exit_code':p.returncode}),flush=True)
assert len(fresh)==20
stream_refs=[]
for old,new in prefix_pairs:
    for suffix in ('.right_actions.tsv.gz','.left_actions.tsv.gz','.right_scopes.tsv.gz','.left_scopes.tsv.gz','.certificates.tsv.gz'):
        with gzip.open(old+suffix,'rb')as f,gzip.open(new+suffix,'rb')as g:
            a=f.read();b=g.read();assert a==b,(old,suffix)
        stream_refs.append({'old':ref(old+suffix),'fresh':ref(new+suffix),'uncompressed_bytes':len(a),'uncompressed_sha256':hashlib.sha256(a).hexdigest()})
    assert Path(old+'.potentials.tsv').read_bytes()==Path(new+'.potentials.tsv').read_bytes()
for k in ('positive_controls','zero_controls'):
    old=Path(control[k]['new']['path']);new=OUT/old.name
    with gzip.open(old,'rb')as f,gzip.open(new,'rb')as g:assert f.read()==g.read()

# Each complete control joins every action orbit, scope weight and reason.
groups=[]
for group in control['small_complete_controls']:
    m,n,s=group['profile'];stem=f'm{m}_n3_s{s}_control'
    prod=json.loads((OUT/(stem+'_produce.stdout')).read_text())
    scope=json.loads((OUT/(stem+'_scope.stdout')).read_text())
    lit=json.loads((OUT/(stem+'_literal.stdout')).read_text())
    for key in ('raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes','raw_left_actions','biset_state_orbits','wrong_H1','wrong_H2','square_zero','positive_H3','proper_biset_retracts','unexcluded'):
        assert prod[key]==scope[key]
    assert prod['analytic_scope_gates']==scope['analytic_scope_gates']=={}
    assert prod['proper_biset_retracts']==prod['positive_H3']==0
    assert prod['retained']==lit['records'] and prod['unexcluded']==lit['unexcluded_records']
    groups.append({'profile':[m,n,s],'producer':prod,'scope':scope,'literal':lit})
assert [(x['producer']['retained'],x['producer']['unexcluded'])for x in groups]==[(0,0),(0,0),(284,21)]

receipt={
 'status':'PASS_SQUARE_ONLY_ENGINE_INPUT_BUILD_AND_CLOSED_CONTROLS_INDEPENDENT_REVIEW',
 'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'reviewer':'GPT-6 Astra Pro; effort not exposed; acyclic_models',
 'source':ref(Path(__file__)),'engine_derivations':ref(BASE/'engine_derivations.json'),
 'input_manifest':ref(BASE/'inputs_verified.json'),'builds':ref(BASE/'builds_verified.json'),
 'closed_controls':ref(BASE/'controls_verified.json'),'exact_derivatives':edits,
 'source_classes':101,'source_associativity_equations':associativity,
 'complete_no_fixed_state_forms_1_to5':band_counts,'band_action_equations':band_equations,
 'all20_capacity_profiles':caps,'observed_fresh_stages':fresh,'exact_stream_comparisons':stream_refs,
 'complete_small_controls':groups,'fresh_binding_count':len(bindings),'fresh_bindings':list(bindings.values()),
 'full_source_review':[
  'All five exact source derivatives, complete producer/header/literal/linker/control/build/input sources and independent fixed-order scope were fully read.',
  'Whole-source, target, row-sign, central-actor, centralizer and biset-retract omissions are disabled; all flags and all corresponding counters must be zero.',
  'The target catalog selection is exactly R3; the inherited N4 nilpotent-action condition is unreachable under the N=3 guard.',
  'Only H1!=0 or H2!=1 filters remain before the square calculation; these are valid for an integral H1/H2 quotient of CP2 by the reviewed theorem.',
  'Every inconsistent square system has reason4, independent of H3. The separate literal checker proves augmented rank is coefficient rank plus one.',
  'All reasons2 retain and check the complete primitive; reason3 and reason-1 are forbidden. The streaming linker binds every retained full multiplication table and reason to every action record.',
  'The source and target action search/canonical stabilizers retain the frozen algorithms; the independent checker scans fixed-order domains and verifies full orbit weights.',
  'Four separate negative controls reject forbidden H3 reason, false primitive, zero generator and false nonzero-square claim.'
 ],
 'scope':'These are source/input/control checks, not a full101-hull census or an exclusion. The complete M11/R3/S3 control retains21 independently verified nonzero-square frontiers, all explicitly unexcluded.'
}
p=OUT/'independent_review.json';p.write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'receipt':ref(p),'frontiers':21,'fresh_stages':len(fresh)}),flush=True)
