#!/usr/bin/env python3
"""Closed18 exact controls plus independent literal filtering of closed19 rows."""
from pathlib import Path
import datetime,gzip,hashlib,json,subprocess,time
ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
BASE=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
OLD=Path('/workspace/library-files/FINMON_CP2_work/multiobject18')
OUT=BASE/'scope19/engine_v2/controls_001'
def ref(p):p=Path(p);return {'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
def verify(x):p=Path(x['path']);assert ref(p)==x;return p
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 with p.open('x')as f:json.dump(x,f,indent=2);f.write('\n')
def observe(cmd,name):
 out=OUT/(name+'.stdout');err=OUT/(name+'.stderr');start=time.monotonic()
 with out.open('xb')as a,err.open('xb')as b:rc=subprocess.run(cmd,stdout=a,stderr=b).returncode
 x={'command':cmd,'returncode':rc,'seconds':time.monotonic()-start,'stdout':ref(out),'stderr':ref(err)}
 write(OUT/(name+'.exit.json'),x);assert rc==0;return x
def footer(p):
 line=Path(p).read_text().splitlines()[-1];assert line.startswith('COMPLETE_PROFILE_RANGE ')
 ans={}
 for field in line.split()[1:]:
  k,v=field.split('=');assert k not in ans and v.isdecimal();ans[k]=int(v)
 return ans
def reducible(line):
 # Reconstruct each actual typed corner and try every idempotent. This
 # imports no minimal-ideal, projectivity, search or producer helper.
 f=line.rstrip(b'\n').split(b'\t');s=[x-48 for x in f[0]];t=[x-48 for x in f[1]];w=f[2];n=len(s)
 assert len(f)==6 and len(t)==n and len(w)==n*n
 for v in range(4):
  source=not any(a!=v and b==v for a,b in zip(s,t));sink=not any(a==v and b!=v for a,b in zip(s,t))
  if not(source or sink):continue
  ids=[i for i,(a,b)in enumerate(zip(s,t))if a==b==v];loc={a:i for i,a in enumerate(ids)};q=len(ids)
  T=[[loc[w[a*n+b]-48]for b in ids]for a in ids]
  for e in range(q):
   if T[e][e]!=e:continue
   G={T[T[e][a]][e]for a in range(q)}
   if len(G)==q or not all(any(T[a][b]==T[b][a]==e for b in G)for a in G):continue
   if source and {T[a][e]for a in range(q)}==G:return {'object':v,'side':'source','idempotent':e,'corner_order':q,'group_order':len(G)}
   if sink and {T[e][a]for a in range(q)}==G:return {'object':v,'side':'sink','idempotent':e,'corner_order':q,'group_order':len(G)}
 return None
def main():
 assert not OUT.exists();OUT.mkdir(parents=True)
 dp=BASE/'scope19/engine_v2/derivation_verified.json';d=read(dp)
 bp=BASE/'scope19/engine_v2/builds_001/builds_verified.json';b=read(bp)
 assert b['status']=='PASS_TWO_REPRODUCIBLE_MULTI19_EXTREME_V2_BUILDS'and b['derivation']==ref(dp)
 assert all(x['returncode']==0 for x in b['builds'])and b['builds'][0]['binary']['sha256']==b['builds'][1]['binary']['sha256']
 producer=verify(b['builds'][0]['binary']);verify(d['target'])
 old_build=BASE/'scope19/engine_v1/builds_001/builds_verified.json';ob=read(old_build)
 cb=next(x for x in ob['builds']if x['name']=='check_four19'and x['trial']==1);checker=verify(cb['binary']);assert cb['returncode']==0
 assert cb['source']==d['unchanged_checkers'][0]
 old_reg=OLD/'v2_regression/verified.json';reg=read(old_reg);assert reg['status']=='PASS_EXACT17_AND_LITERAL_FILTERED18_V2_REGRESSIONS'
 ledger18=Path('/workspace/library-files/FINMON_CP2_work/four18_scope_v1/residual_profiles_v2.tsv')
 run19=BASE/'scope19/engine_v1/objects4_production_001';mp=run19/'run_manifest.json';m=read(mp);ledger19=verify(m['bindings']['ledger'])
 records=[]
 for n,i in [(18,179),(18,196),(19,3651),(19,3534)]:
  label=f'n{n}_profile_{i:04d}';ledger=ledger18 if n==18 else ledger19
  witnesses=[]
  if n==18:
   prior=next(x for x in reg['profiles']if x['arrows']==18 and x['index']==i)
   oldgz=OLD/f'v2_regression/n18_profile_{i:04d}.tsv.gz';assert ref(oldgz)['sha256']==prior['gzip_sha256']
   oldbytes=gzip.decompress(oldgz.read_bytes());expected=oldbytes;prior_ref=ref(old_reg)
  else:
   receipt=run19/f'profile_{i:04d}.complete.json';prior=read(receipt);assert prior['status']=='CHECKED_COMPLETE'and prior['manifest']==ref(mp)
   assert prior['generator']['orbit_cache_resets']==0
   oldgz=verify(prior['certificate']);oldbytes=gzip.decompress(oldgz.read_bytes());assert hashlib.sha256(oldbytes).hexdigest()==prior['stream_info']['uncompressed_sha256']
   lines=oldbytes.splitlines(keepends=True);keep=[lines[0]]
   for j,line in enumerate(lines[1:]):
    witness=reducible(line)
    if witness:witnesses.append({'record':j,**witness})
    else:keep.append(line)
   expected=b''.join(keep);assert 0<len(witnesses)<len(lines)-1;prior_ref=ref(receipt)
  raw=OUT/(label+'.tsv');cmd=[str(producer),str(raw),str(ROOT/'outputs/monoid_census'),str(ledger),str(i),str(i+1),str(n),'4']
  ge=observe(cmd,label+'_producer');fresh=raw.read_bytes();assert fresh==expected
  g=footer(ge['stderr']['path']);assert g['first']==i and g['last']==i+1 and g['arrows']==n and g['objects']==4 and g['proved_corner_choices']>0 and g['orbit_cache_resets']==0 and g['surviving']==0
  gz=OUT/(label+'.tsv.gz')
  with gz.open('xb')as f:
   with gzip.GzipFile(filename='',fileobj=f,mode='wb',mtime=0)as z:z.write(fresh)
  ce=observe([str(checker),str(gz)],label+'_checker');checked=read(ce['stdout']['path'])
  assert checked['status']=='PASS'and checked['records']==g['hom_orbit_candidates_written']==len(fresh.splitlines())-1 and checked['unexcluded_records']==0
  assert checked['square_zero']==g['square_zero']and checked['positive_H3']==g['third_positive']
  if n==18:assert g==prior['new_generator']and checked==prior['checker']
  else:
   for key in ['corner_representative_tables','normalized_associative_tables','biset_arrays','H1zero_H2one_candidates']:assert g[key]<=prior['generator'][key]
  record={'arrows':n,'index':i,'ledger':ref(ledger),'prior':prior_ref,'old_certificate':ref(oldgz),'new_certificate':ref(gz),'ordered_stream_equal_to_expected':True,'expected_uncompressed_sha256':hashlib.sha256(expected).hexdigest(),'old_records':len(oldbytes.splitlines())-1,'removed':len(witnesses),'retained':checked['records'],'independent_removed_witnesses':witnesses,'generator':g,'checker':checked,'producer_execution':ge,'checker_execution':ce,'all_old_counts_identical':n==18}
  records.append(record);print(json.dumps({'arrows':n,'index':i,'retained':checked['records'],'removed':len(witnesses),'status':'PASS'}),flush=True)
 x={'status':'PASS_MULTI19_EXTREME_V2_EXACT18_AND_LITERAL_FILTERED19_CONTROLS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':ref(Path(__file__)),'derivation':ref(dp),'builds':ref(bp),'unchanged_checker_builds':ref(old_build),'old18_regression':ref(old_reg),'cases':records,'scope':'Both old eighteen-arrow V2 streams, complete footers and independent checker JSON match exactly. Two closed nineteen V1 streams are independently filtered by explicit actual group-corner witnesses; surviving bytes match V2 exactly. No whole nineteen-arrow completion is inferred.'}
 p=OUT/'controls_verified.json';write(p,x);logical=ROOT/'acyclic/outputs/multiobject19_v2_controls_verified.json';assert not logical.exists();logical.symlink_to(p)
 print(json.dumps({'status':x['status'],'receipt':ref(p)}),flush=True)
if __name__=='__main__':main()
