#!/usr/bin/env python3
"""Reject malformed source flags and a record at a proved-omitted source."""
from pathlib import Path
import gzip, hashlib, json, resource, subprocess, time
ROOT = Path(__file__).resolve().parents[2]
BASE = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/graph_source_r3')
OUT = BASE/'negative_controls'; OUT.mkdir(exist_ok=False)
def info(p):
    data=p.read_bytes()
    return {'path':str(p),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
pre_path=BASE/'control_m7_n3_s7.prelaunch.json';pre=json.loads(pre_path.read_text())
assert pre['status']=='PASS_COMPLETE_GRAPH_SOURCE_CONTROL_PRELAUNCH'
binary=Path(pre['builds'][2]['binary']['path'])
assert info(binary)==pre['builds'][2]['binary']
meta_path=BASE/'inputs_and_engine_derivations.json';meta=json.loads(meta_path.read_text())
row=next(x for x in meta['orders'] if x['order']==7)
source=Path(row['source']['path']);flags=Path(row['flags']['path'])
assert info(source)==row['source'] and info(flags)==row['flags']
lines=flags.read_text().splitlines(keepends=True)
original=BASE/'control_m7_n3_s7'
target=ROOT/'outputs/monoid_census/monoids_3_ordinary.tsv'
inputs=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_inputs')
cases=[]
def run(name,changed,expected,prefix=original):
    fp=OUT/(name+'.flags.tsv');fp.write_text(''.join(changed))
    command=[str(binary),'7','3','7',str(source),str(inputs),str(target),str(prefix),str(fp)]
    start=time.monotonic()
    def no_core():resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    result=subprocess.run(command,cwd=ROOT,capture_output=True,preexec_fn=no_core)
    out,err=OUT/(name+'.stdout'),OUT/(name+'.stderr')
    out.write_bytes(result.stdout);err.write_bytes(result.stderr)
    assert result.returncode!=0 and expected.encode() in result.stderr,(name,result.returncode,result.stderr)
    cases.append({'name':name,'command':command,'observed_exit_code':result.returncode,
        'expected_diagnostic':expected,'seconds':time.monotonic()-start,
        'flags':info(fp),'stdout':info(out),'stderr':info(err)})
run('missing_flag',lines[:-1],'complete source flag row')
bad=lines.copy();bad[2]=bad[1];run('duplicate_source_index',bad,'ordered binary source flags')
bad=lines.copy();bad[1]='0\t2\n';run('nonbinary_flag',bad,'ordered binary source flags')
source_rows=[line.split('\t') for line in source.read_text().splitlines()]
sid=next(int(z[0]) for z in source_rows if (int(z[2]),int(z[3]))!=(2,2))
bad=lines.copy();bad[sid+1]=f'{sid}\t1\n';run('wrong_minimal_shape',bad,'graph-source minimal shape')
run('extra_flag_suffix',lines+['43\t0\n'],'source flag suffix')
old=Path('/tmp/FINMON_CP2_triangular17_runs/m7_n3_s7_full_retract.right_actions.tsv.gz')
omit={int(line.split()[0]) for line in lines[1:] if line.split()[1]=='1'}
injected=OUT/'omitted_source_record'
with gzip.open(old,'rt') as f:
    header=next(f)
    first=next(line for line in f if int(line.split('\t')[1]) in omit)
z=first.rstrip('\n').split('\t');z[0]='0'
with gzip.open(str(injected)+'.right_actions.tsv.gz','wt') as f:f.write(header+'\t'.join(z)+'\n')
with gzip.open(str(injected)+'.left_actions.tsv.gz','wt') as f:
    f.write('right_index\ttarget_index\tmaps_codes\tstabilizer\treason\tH1\tH2\tH3_or_retract_code\n')
run('omitted_source_record',lines,'omitted graph source has right records',injected)
result={'status':'PASS_SIX_GRAPH_SOURCE_NEGATIVE_CONTROLS','binary':info(binary),
    'controlled_prelaunch':info(pre_path),'input_derivation':info(meta_path),'cases':cases,
    'injected_streams':[info(Path(str(injected)+suffix)) for suffix in ['.right_actions.tsv.gz','.left_actions.tsv.gz']],
    'program':info(Path(__file__))}
(OUT/'complete_verified.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'cases':len(cases)}),flush=True)
