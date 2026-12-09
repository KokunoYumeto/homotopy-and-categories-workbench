#!/usr/bin/env python3
"""Exact retained-record partition plus a separately checked positive-H3 subset.

No enumeration, homology, or producer module is imported. The producer's H3
column is only a selection hint. The existing independent literal checker
must prove positive H3 for every selected table. All other reason4 records
remain unexcluded. A full-scope claim requires the separate closed census.
"""
from pathlib import Path
from datetime import datetime, timezone
import argparse, gzip, hashlib, json, resource, subprocess, time

ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
P9=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/p9_r3')
CHECKER=P9/'builds/check_literal_bisets19_p9_1'
CHECKER_SOURCE=ROOT/'monoid/code/check_literal_bisets19_p9.cpp'
CHECKER_SHA='3711b116f6fc479b81dfbd64ba73644774e37fa1487890afd0774136b4ae8361'
SOURCE_SHA='78da3de50b2e60e332a4d245d3238da0b054939b21c32c19c476bdd15d10438d'
HEADER=b'source\ttarget\tcomposition\treason\talpha\tprimitive\n'
RIGHT_HEADER=b'right_index\tsource_index\tband_index\tmaps_codes\tband_aut\tright_aut\torbit_weight\tgate\n'
LEFT_HEADERS=(b'right_index\ttarget_index\tmaps_codes\tstabilizer\treason\tH1\tH2\tH3\n',
              b'right_index\ttarget_index\tmaps_codes\tstabilizer\treason\tH1\tH2\tH3_or_retract_code\n')

def ref(path):
    path=Path(path); h=hashlib.sha256(); size=0
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b);size+=len(b)
    return {'path':str(path),'bytes':size,'sha256':h.hexdigest()}

def check_ref(r):
    actual=ref(r['path'])
    assert actual['sha256']==r['sha256'],r['path']
    if 'bytes' in r:assert actual['bytes']==r['bytes'],r['path']
    return actual

def references(x):
    if isinstance(x,dict):
        if isinstance(x.get('path'),str) and isinstance(x.get('sha256'),str):yield x
        else:
            for v in x.values():yield from references(v)
    elif isinstance(x,list):
        for v in x:yield from references(v)

def strict_fields(line,count):
    assert line.endswith(b'\n') and not line.endswith(b'\r\n')
    z=line[:-1].decode('ascii').split('\t'); assert len(z)==count
    return z

def deterministic_gzip(path):
    return gzip.GzipFile(filename=str(path),mode='wb',mtime=0)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--closed-receipt',type=Path,required=True)
    parser.add_argument('--profile',type=int,nargs=3,required=True)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args(); m,n,s=args.profile
    assert m==11 and n==3 and s==5
    N=m+n+s; assert N<=19
    args.out.mkdir(parents=True,exist_ok=False)
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    closed_ref=ref(args.closed_receipt); closed=json.loads(args.closed_receipt.read_text())
    assert closed['status']=='COMPLETE_EQUAL_ORDER151_UNPRUNED_S5_SQUARE_SCOPE'
    assert closed['mode']=='actual' and closed['source_classes']==151 and closed['profiles']==[[11,3,5]]
    candidates=[]
    for key in ('small_complete_controls','pieces'):
        candidates.extend((key,i,r) for i,r in enumerate(closed.get(key,[])) if r.get('profile')==args.profile)
    assert len(candidates)==1,'exactly one complete profile row required'
    collection,position,row=candidates[0]
    prod,scope,literal=row['producer'],row['scope'],row['literal']
    link=row.get('stream_join',row.get('link'))
    assert prod['status']=='COMPLETE' and scope['status']==literal['status']==link['status']=='PASS'
    assert prod['profile']==scope['profile']==link['profile']==args.profile
    assert prod['scope_mode']==scope['scope_mode']=='faithful_hull_square_only_no_higher_homology_or_retract_prunes'
    assert prod['source_monoids']==151
    count_keys=('raw_right_actions_over_band_forms','right_action_state_orbits','left_action_scopes',
                'raw_left_actions','biset_state_orbits','wrong_H1','wrong_H2','square_zero','positive_H3',
                'proper_biset_retracts','unexcluded')
    assert all(prod[k]==scope[k] for k in count_keys)
    assert prod['positive_H3']==prod['proper_biset_retracts']==0
    assert prod['analytic_scope_gates']==scope['analytic_scope_gates']=={}
    assert prod['retained']==literal['records']==link['retained_literal_categories_matched']
    assert prod['square_zero']==literal['square_zero'] and prod['unexcluded']==literal['unexcluded_records']
    assert literal['positive_H3']==0
    # Rehash every file already recorded in the closed profile and its four
    # execution records. No parent completion is inferred from a filename.
    bound={}
    for r in references(row):bound[r['path']]=check_ref(r)
    stages=closed.get('observed_stages',[])
    expected=(prod,scope,literal,link); matched=[]
    for value in expected:
        hits=[]
        for stage in stages:
            out=stage.get('stdout')
            if not out:continue
            try:parsed=json.loads(Path(out['path']).read_text())
            except (ValueError,OSError):continue
            if value is link and '--out' in stage.get('command',[]):
                command=stage['command']; result_path=Path(command[command.index('--out')+1])
                if json.loads(result_path.read_text())==value:
                    assert parsed=={k:v for k,v in value.items() if k!='inputs'}
                    bound[str(result_path)]=ref(result_path)
                    parsed=value
            if parsed==value:
                assert stage.get('observed_exit_code',stage.get('exit_code'))==0
                for r in references(stage):bound[r['path']]=check_ref(r)
                hits.append(stage)
        assert len(hits)==1,'one observed zero-exit stage per complete result'
        matched.append(hits[0])
    inputs=link['inputs']
    for name in ('sources','target_catalog','right_actions','left_actions','certificates'):
        bound[inputs[name]['path']]=check_ref(inputs[name])
    checker_ref=ref(CHECKER); source_ref=ref(CHECKER_SOURCE)
    assert checker_ref['sha256']==CHECKER_SHA and source_ref['sha256']==SOURCE_SHA
    build_path=P9/'builds_verified.json'; build=json.loads(build_path.read_text())
    builds=[r for r in build['builds'] if r['source']['sha256']==SOURCE_SHA]
    assert len(builds)==2 and all(r['binary']['sha256']==CHECKER_SHA for r in builds)
    assert any(r['binary']['path']==str(CHECKER) for r in builds)
    for r in builds:
        assert r['execution']['observed_exit_code']==0
        for v in references(r):bound[v['path']]=check_ref(v)

    def table(word,k):
        assert len(word)==k*k
        vals=[ord(c)-48 for c in word];assert all(0<=x<k for x in vals)
        return [vals[i*k:(i+1)*k] for i in range(k)]
    sources={}; shape_counts={}
    for raw in Path(inputs['sources']['path']).read_bytes().splitlines(keepends=True):
        z=strict_fields(raw,8); sid=int(z[0]);assert sid not in sources
        shape=(int(z[2]),int(z[3])); assert int(z[1])==m and shape in ((4,2),(3,3))
        shape_counts[shape]=shape_counts.get(shape,0)+1
        sources[sid]=table(z[4],m)
    assert len(sources)==151 and set(sources)==set(range(151))
    assert shape_counts=={(4,2):140,(3,3):11}
    target_lines=Path(inputs['target_catalog']['path']).read_text().splitlines()
    targets=[table(line.split('\t')[0],n) for line in target_lines[1:]]
    def decode(code):
        assert code>=0;v=[]
        for _ in range(s):v.append(code%s);code//=s
        assert code==0;return v
    src=[0,1]+[0]*(m-1)+[1]*(n-1)+[0]*s
    dst=[0,1]+[0]*(m-1)+[1]*(n-1)+[1]*s
    srcword=''.join(map(str,src));dstword=''.join(map(str,dst))
    ma=[0]+list(range(2,m+1));na=[1]+list(range(m+1,m+n));cross=m+n
    def literal_word(A,B,R,L):
        T=[[-1]*N for _ in range(N)]
        for a in range(N):T[a][src[a]]=a;T[dst[a]][a]=a
        for a in range(m):
            for b in range(m):T[ma[a]][ma[b]]=ma[A[a][b]]
        for a in range(n):
            for b in range(n):T[na[a]][na[b]]=na[B[a][b]]
        for x in range(s):
            for a in range(1,m):T[cross+x][ma[a]]=cross+R[a][x]
            for a in range(1,n):T[na[a]][cross+x]=cross+L[a][x]
        return ''.join('.' if v<0 else chr(48+v) for row0 in T for v in row0)

    paths={k:args.out/(k+'.tsv.gz') for k in ('square_zero_original','selected_original','selected_H3','unexcluded_original')}
    writers={k:deterministic_gzip(p) for k,p in paths.items()}
    for f in writers.values():f.write(HEADER)
    ledger_path=args.out/'record_partition.jsonl.gz'; ledger=deterministic_gzip(ledger_path)
    counts={'square_zero_original':0,'selected_original':0,'unexcluded_original':0}
    original_hash=hashlib.sha256(HEADER);prefix_hash=hashlib.sha256()
    right_count=left_count=cert_count=0;last_left=-1;current=-1;current_source=None;R=None
    try:
        with gzip.open(inputs['right_actions']['path'],'rb') as rights, gzip.open(inputs['left_actions']['path'],'rb') as lefts, gzip.open(inputs['certificates']['path'],'rb') as certs:
            assert next(rights)==RIGHT_HEADER and next(lefts) in LEFT_HEADERS and next(certs)==HEADER
            def advance():
                nonlocal right_count,current,current_source,R
                z=strict_fields(next(rights),8)
                current=int(z[0]);assert current==right_count;right_count+=1
                current_source=int(z[1]);assert current_source in sources and z[7]=='enumerate'
                R=[decode(int(c)) for c in z[3].split(',')];assert len(R)==m
            for left_line in lefts:
                z=strict_fields(left_line,8);rid,tid,reason=int(z[0]),int(z[1]),int(z[4])
                assert rid>=last_left and 0<=tid<len(targets) and reason in (0,1,2,4)
                last_left=rid;left_index=left_count;left_count+=1
                while current<rid:advance()
                assert current==rid
                if reason<2:continue
                line=next(certs);c=strict_fields(line,6)
                L=[list(range(s))]+[decode(int(v)) for v in z[2].split(',')];assert len(L)==n
                assert c[:4]==[srcword,dstword,literal_word(sources[current_source],targets[tid],R,L),str(reason)]
                original_hash.update(line);prefix_hash.update(('\t'.join(c[:4])+'\n').encode())
                hint=int(z[7]);assert hint>=0
                classification='square_zero_original' if reason==2 else ('selected_original' if hint>0 else 'unexcluded_original')
                writers[classification].write(line);counts[classification]+=1
                record={'record_index':cert_count,'physical_line':cert_count+2,'original_line_sha256':hashlib.sha256(line).hexdigest(),
                        'classification':classification,'original_reason':reason,'left_record_index':left_index,
                        'right_index':rid,'source_index':current_source,'target_index':tid,'H3_selection_hint':hint}
                if classification=='selected_original':
                    assert c[5]=='-';c[3]='3';adapted=('\t'.join(c)+'\n').encode()
                    writers['selected_H3'].write(adapted);record['adapted_line_sha256']=hashlib.sha256(adapted).hexdigest()
                ledger.write((json.dumps(record,separators=(',',':'))+'\n').encode());cert_count+=1
            assert next(certs,None) is None
            while True:
                try:advance()
                except StopIteration:break
    finally:
        for f in writers.values():f.close()
        ledger.close()
    assert right_count==prod['right_action_state_orbits'] and left_count==prod['biset_state_orbits']
    assert cert_count==prod['retained'] and sum(counts.values())==cert_count
    assert counts['square_zero_original']==prod['square_zero']
    assert counts['selected_original']+counts['unexcluded_original']==prod['unexcluded']
    assert prefix_hash.hexdigest()==link['ordered_literal_prefix_sha256']
    # A second pass reconstructs the complete original stream from the three
    # disjoint subsequences, and checks that adaptation changed only reason.
    with gzip.open(inputs['certificates']['path'],'rb') as original, gzip.open(ledger_path,'rb') as records:
        assert next(original)==HEADER
        files={k:gzip.open(paths[k],'rb') for k in counts};changed=gzip.open(paths['selected_H3'],'rb')
        try:
            for f in list(files.values())+[changed]:assert next(f)==HEADER
            for index,raw in enumerate(records):
                rec=json.loads(raw);assert rec['record_index']==index and rec['physical_line']==index+2
                line=next(original);piece=next(files[rec['classification']]);assert line==piece
                assert hashlib.sha256(line).hexdigest()==rec['original_line_sha256']
                if rec['classification']=='selected_original':
                    altered=next(changed);a=strict_fields(line,6);b=strict_fields(altered,6)
                    assert a[3]=='4' and b[3]=='3' and a[:3]==b[:3] and a[4:]==b[4:]
                    assert hashlib.sha256(altered).hexdigest()==rec['adapted_line_sha256']
            assert next(original,None) is None
            for f in list(files.values())+[changed]:assert next(f,None) is None
        finally:
            for f in files.values():f.close()
            changed.close()

    command=[str(CHECKER),str(paths['selected_H3'])];start=time.monotonic()
    stdout=args.out/'independent_H3.stdout';stderr=args.out/'independent_H3.stderr'
    with stdout.open('wb') as f,stderr.open('wb') as g:
        process=subprocess.run(command,stdout=f,stderr=g)
    observed={'command':command,'exit_code':process.returncode,'seconds':time.monotonic()-start,'stdout':ref(stdout),'stderr':ref(stderr)}
    (args.out/'independent_H3.observed.json').write_text(json.dumps(observed,indent=2)+'\n')
    assert process.returncode==0,'independent literal H3 check failed'
    result=json.loads(stdout.read_text())
    assert result['status']=='PASS' and result['records']==result['positive_H3']==counts['selected_original']
    assert result['square_zero']==result['unexcluded_records']==0
    assert ref(args.closed_receipt)==closed_ref
    for r in bound.values():check_ref(r)
    check_ref(checker_ref);check_ref(source_ref)
    answer={'status':'PASS_EXACT_H3_SUBSET_AND_LITERAL_RECORD_PARTITION','utc':datetime.now(timezone.utc).isoformat(),
       'program':ref(__file__),'closed_receipt':closed_ref,'profile':args.profile,
       'closed_profile_locator':[collection,position],'closed_stage_executions':matched,
       'input_bindings':list(bound.values()),'checker_build':ref(build_path),'checker_source':source_ref,'checker_binary':checker_ref,
       'original_retained_records':cert_count,'original_uncompressed_sha256':original_hash.hexdigest(),
       'counts':counts,'streams':{k:ref(v) for k,v in paths.items()},'partition_ledger':ref(ledger_path),
       'independent_H3_execution':observed,'independent_H3_result':result,
       'remaining_unexcluded_records':counts['unexcluded_original'],
       'scope':'Exact retained-record partition and positive-H3 certificate verification only. The H3 hint is not evidence. Other frontiers remain unexcluded; whole-profile completeness and applicability are separate premises.'}
    output=args.out/'complete_verified.json';output.write_text(json.dumps(answer,indent=2)+'\n')
    print(json.dumps({'output':ref(output),'counts':counts,'positive_H3_checked':result['positive_H3']}),flush=True)

if __name__=='__main__':main()
