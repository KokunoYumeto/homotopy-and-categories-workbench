#!/usr/bin/env python3
"""Bind the proved profile-only v17 derivative and its closed v16 validation.

This never asserts that v17 was executed at31 arrows. The optional complete
receipt transfers validation of unchanged branches, after the separately
checked v16 run and actual27--30 v17 regressions have all completed.
"""
from pathlib import Path
import argparse
import datetime
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
V16 = Path('/workspace/library-files/FINMON_CP2_work/acyclic_v16')
V17 = Path('/workspace/library-files/FINMON_CP2_work/acyclic_v17')

def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1<<20), b''): h.update(b)
    return h.hexdigest()

def load(p): return json.loads(p.read_text())
def binding(p): return {'path':str(p), 'sha256':sha(p), 'bytes':p.stat().st_size}
def save(p,j):
    with p.open('x') as f: f.write(json.dumps(j,indent=2)+'\n')

def check_embedded_bindings(j):
    if isinstance(j,dict):
        if 'path' in j and 'sha256' in j:
            p=Path(j['path']); assert p.is_file() and sha(p)==j['sha256'],p
            if 'bytes' in j: assert p.stat().st_size==j['bytes'],p
        for v in j.values(): check_embedded_bindings(v)
    elif isinstance(j,list):
        for v in j: check_embedded_bindings(v)

def source_projection():
    oldp=ROOT/'acyclic/code/search_five_v16.cpp'
    newp=ROOT/'acyclic/code/search_five_v17.cpp'
    old,new=oldp.read_text(),newp.read_text()
    edits=[
      ('// V17: two binary source/sink stalks and at most five intermediate labels force a forest.\n',''),
      ('tree_profiles=0,binary_forest_profiles=0,adjacent_orbit_pruned=0;',
       'tree_profiles=0,adjacent_orbit_pruned=0;'),
      (' bool binary_forest_skip=(h[0]==2&&h[1]==2&&h[5]<=5)||(h[9]==2&&h[8]==2&&h[5]<=5);\n'
       ' binary_forest_profiles+=binary_forest_skip;\n'
       ' bool skip=doubles||short_skip||long_skip||graph_skip||binary_skip||tree_skip||binary_forest_skip;',
       ' bool skip=doubles||short_skip||long_skip||graph_skip||binary_skip||tree_skip;'),
      (r'<<",\"binary_forest_skip\":"<<(binary_forest_skip?"true":"false")',''),
      (r'<<",\"binary_forest_profiles\":"<<binary_forest_profiles','')]
    projected=new
    for before,after in edits:
        assert projected.count(before)==1,repr(before)
        projected=projected.replace(before,after)
    assert projected==old,'An executable change outside the exact profile-only gate remains'
    assert old.count('cacheU.clear();cacheV.clear();cacheW.clear();')==1
    sm=load(V17/'source_manifest.json');bm=load(V17/'build_manifest.json')
    assert sm['source_sha256']==bm['producer_source_sha256']==sha(newp)
    assert sm['parent_source_sha256']==sha(oldp)
    assert bm['source_manifest_sha256']==sha(V17/'source_manifest.json')
    assert sha(Path(bm['binary']))==bm['binary_sha256']
    proofs=[]
    for p,h in sm['proofs'].items():
        q=ROOT/p;assert sha(q)==h;proofs.append(binding(q))
    return {'status':'PASS_EXACT_V17_PROFILE_ONLY_SOURCE_PROJECTION',
      'parent_source':binding(oldp),'producer_source':binding(newp),
      'projected_source_sha256':hashlib.sha256(projected.encode()).hexdigest(),
      'source_manifest':binding(V17/'source_manifest.json'),
      'build_manifest':binding(V17/'build_manifest.json'),
      'actual_binary':binding(Path(bm['binary'])), 'proofs':proofs,
      'inverse_substitutions':[{'before':a,'after':b}for a,b in edits],
      'argument':'Deleting only the proved profile predicate, its aggregate/log fields and its explanatory comment restores the entire frozen v16 source byte-for-byte. Per-profile tables, simplices, domains, variables and all memoization caches are reset before DFS; global counters only count/log and are not branching inputs. Hence the same uncut profile follows exactly the same deterministic branches and emits exactly the same certificate bytes.'}

def main():
    p=argparse.ArgumentParser();p.add_argument('--complete',action='store_true');a=p.parse_args()
    projection=source_projection()
    projection['utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    projection['derivation_source']=binding(Path(__file__).resolve())
    if not a.complete:
        out=V17/'source_projection.json';save(out,projection)
        print(json.dumps({'status':projection['status'],'receipt':str(out)}));return
    prior=load(V17/'source_projection.json')
    assert prior['status']==projection['status']
    for key in ['parent_source','producer_source','actual_binary','source_manifest','build_manifest','proofs','inverse_substitutions','derivation_source']:
        assert prior[key]==projection[key],key
    regressions=[]
    for n in [27,28,29,30]:
        stem=V17/f'five_{n}_v17'
        files={s:Path(str(stem)+'.'+s)for s in ['scope.json','provenance.json','v16_regression.json']}
        s,pr,r=(load(files[x])for x in ['scope.json','provenance.json','v16_regression.json'])
        assert s['status']=='PASS' and s['arrows']==n
        assert pr['status']=='PASS_COMPLETE_V17_SCOPE_AND_PROVENANCE' and pr['arrows']==n
        assert r['status']=='PASS_V16_V17_EXACT_PROFILE_AND_STREAM_REGRESSION' and r['arrows']==n
        check_embedded_bindings(pr)
        assert pr['scope_receipt']==binding(files['scope.json'])
        assert pr['exact_closed_v16_regression']==binding(files['v16_regression.json'])
        regressions.append({'arrows':n,**{k:binding(v)for k,v in files.items()}})
    stem=V16/'five_31_v16'
    files={s:Path(str(stem)+'.'+s)for s in ['scope.json','provenance.json','v15_regression.json','summary.json','profiles.jsonl']}
    s,pr,r,summary=(load(files[x])for x in ['scope.json','provenance.json','v15_regression.json','summary.json'])
    assert s['status']=='PASS' and s['arrows']==31
    assert pr['status']=='PASS_COMPLETE_V16_SCOPE_AND_PROVENANCE' and pr['arrows']==31
    assert r['status']=='PASS_EXACT_V15_V16_SUBTREE_REGRESSION' and r['arrows']==31
    assert summary['status']=='COMPLETE' and summary['skipped_profiles']==0 and summary['arrows']==31
    assert s['search_summary']==summary and s['profile_sha256']==sha(files['profiles.jsonl'])
    check_embedded_bindings(pr)
    assert pr['scope_receipt']==binding(files['scope.json'])
    rows=[json.loads(x)for x in files['profiles.jsonl'].read_text().splitlines()]
    assert len(rows)==summary['profiles']==8567
    oldcuts=[];newcuts=[];unchanged=[]
    for row in rows:
        h=row['profile']
        forest=(h[0]==h[1]==2 and h[5]<=5)or(h[9]==h[8]==2 and h[5]<=5)
        if any(v for k,v in row.items()if k.endswith('_skip')):oldcuts.append(h)
        elif forest:newcuts.append(h)
        else:unchanged.append(row)
    assert (len(oldcuts),len(newcuts),len(unchanged))==(8457,34,76)
    counts={k:sum(int(x[k])for x in unchanged)for k in ['nodes','tables','retained','universal_H3_pruned','universal_H2zero_pruned','universal_square_pruned','partial_long03_pruned','partial_long14_pruned','tree_stalk03_pruned','tree_stalk14_pruned']}
    out={'status':'PASS_V17_VALIDATION_TRANSFER_FROM_COMPLETE_V16_31',
      'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
      'source_projection':binding(V17/'source_projection.json'),
      'actual_v17_executions':regressions,
      'complete_v16_31_dependencies':{k:binding(v)for k,v in files.items()},
      'all31_profiles':8567,'previously_proved_profiles':8457,
      'newly_forest_proved_profiles':34,'unchanged_residual_profiles':76,
      'newly_forest_proved_profile_list':newcuts,
      'unchanged_profile_list':[x['profile']for x in unchanged],
      'inherited_checked_work_counts_for_unchanged_profiles':counts,
      'v17_was_executed_at31':False,
      'scope':'This is source-level validation transfer for a proved profile-only derivative, supported by complete actual27--30 v17 exact regressions and a fully independently checked31 v16 run. It is not a claim of a new31 v17 producer execution, nor any completed32-arrow exclusion. New32+ runs require their own complete producer, certificate checks, scope and provenance.',
      'derivation_source':binding(Path(__file__).resolve())}
    target=V17/'validation_transfer31.json';save(target,out)
    print(json.dumps({k:v for k,v in out.items()if k in ['status','all31_profiles','previously_proved_profiles','newly_forest_proved_profiles','unchanged_residual_profiles','v17_was_executed_at31']}))

if __name__=='__main__':main()
