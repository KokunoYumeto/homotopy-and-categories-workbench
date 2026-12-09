#!/usr/bin/env python3
"""No-import, fail-closed full five-object nineteen-arrow scope/stream join."""
from pathlib import Path
import datetime,gzip,hashlib,json,re
ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2');BASE=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
RUN=BASE/'scope19/engine_v1/objects5_production_001'
OUT=BASE/'scope19/engine_v1/five19_final_join_003'
HEADER=b'source\ttarget\tcomposition\treason\talpha\tprimitive\n'
SEEN={}
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb')as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def ref(p):p=Path(p);return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
def verify(r):
 p=Path(r['path']);assert p.is_absolute(),r;key=str(p)
 if key not in SEEN:SEEN[key]=ref(p)
 actual=SEEN[key];assert actual['sha256']==r['sha256']and('bytes'not in r or actual['bytes']==r['bytes']),r
 return p
def walk(x):
 if isinstance(x,dict):
  if 'path'in x and'sha256'in x:verify(x)
  for y in x.values():walk(y)
 elif isinstance(x,list):
  for y in x:walk(y)
def read(p):return json.loads(Path(p).read_text())
def unique(pattern):
 paths=list(RUN.glob(pattern));assert len(paths)==1,(pattern,len(paths));return paths[0]
def write(p,x):
 with p.open('x')as f:json.dump(x,f,indent=2);f.write('\n')
def scalar_footer(path):
 lines=path.read_text().splitlines();assert lines[-1].startswith('COMPLETE_PROFILE_RANGE ')
 tokens=lines[-1].split();values={}
 for token in tokens[1:]:
  key,value=token.split('=');assert key not in values and value.isdecimal();values[key]=int(value)
 return values,lines

def main():
 assert not OUT.exists();OUT.mkdir(parents=True)
 observation=BASE/'outputs/five19_production_observed_exit.json';obs=read(observation);assert obs['session_id']==24256 and obs['exit_code']==0 and obs['tool_chunk']=='7a15e0'
 mp=RUN/'run_manifest.json';m=read(mp);walk(m);assert m['status']=='FROZEN_MULTI19_ACYCLIC_RUN_SCOPE'and(m['objects'],m['arrows'],m['profiles'])==(5,19,944)
 b=m['bindings'];ledger=verify(b['ledger']);rows=[tuple(map(int,line.split()))for line in ledger.read_text().splitlines()]
 assert len(rows)==len(set(rows))==944
 scope=read(verify(b['full_scope_audit']));walk(scope)
 assert scope['status']=='PASS_INDEPENDENT_COMPLETE_NINETEEN_PROFILE_SCOPE_AND_GRAPH_SUPPLEMENT'
 assert(scope['objects'],scope['arrows'],scope['canonical_profiles'],scope['original_proved_profiles'],scope['original_residual_profiles'],scope['graph_supplement_removed_profiles'],scope['proved_profiles'],scope['residual_profiles'])==(5,19,445562,444413,1149,205,444618,944)
 assert scope['new_ledger']==ref(ledger)and scope['proved_profiles']+scope['residual_profiles']==scope['canonical_profiles']
 d=read(verify(b['engine_derivation']));walk(d);assert d['status']=='PASS_EXACT_MULTI19_GUARD_DERIVATION_AND_ALL_PROFILE_CAPACITIES'
 assert next(p for p in d['profiles']if p['objects']==5)['ledger']==ref(ledger)
 for item in d['derivatives']:
  old=Path(item['parent']['path']).read_text();new=Path(item['target']['path']).read_text();text=old
  for edit in item['edits']:assert text.count(edit['before'])==1;text=text.replace(edit['before'],edit['after'],1)
  assert text==new
 build=read(verify(b['builds']));walk(build);assert build['status']=='PASS_SIX_ZERO_EXIT_REPRODUCIBLE_MULTI19_BUILDS'and build['derivation']==b['engine_derivation']and len(build['builds'])==6
 assert all(z['returncode']==0 for z in build['builds'])
 for name in ('multiobject19_bisets','check_four19','check_five19'):
  pair=[z for z in build['builds']if z['name']==name];assert len(pair)==2 and pair[0]['binary']['sha256']==pair[1]['binary']['sha256']
 controls=read(verify(b['closed18_controls']));walk(controls);assert controls['status']=='PASS_EXACT_MULTI19_ENGINE_CLOSED18_CONTROLS'and controls['build']==b['builds']and controls['derivation']==b['engine_derivation']
 assert controls['records']==1012 and all(z['ordered_uncompressed_stream_identical']and z['all_footer_counts_identical']and z['entire_checker_json_identical']and z['generator']['returncode']==z['checker_run']['returncode']==0 for z in controls['cases'])
 invocation_path=unique('invocation_*.json');inv=read(invocation_path);walk(inv);assert inv['status']=='STARTED'and inv['manifest']==ref(mp)and set(inv['indices'])==set(range(944))and len(inv['indices'])==944
 root_review=read(verify(inv['root_review']));walk(root_review);assert root_review['status'].startswith('PASS')
 for key,expected in [('runner_source',b['runner_source']),('engine_derivation',b['engine_derivation']),('builds',b['builds']),('controls',b['closed18_controls'])]:assert root_review[key]==expected
 summary_path=unique('summary_*.json');summary=read(summary_path);walk(summary)
 assert summary['status']=='COMPLETE_REQUESTED_PROFILES'and summary['requested']==summary['checked']==944 and summary['not_completed']==[]and summary['unexcluded_records']==summary['stop_signal']==0
 assert summary['manifest']==ref(mp)and summary['root_review']==inv['root_review']
 actual={int(p.name.split('.')[0].split('_')[1]):p for p in RUN.glob('profile_*.complete.json')};assert set(actual)==set(range(944))
 assert not list((RUN/'failures').glob('*.json'))
 totals={'records':0,'square_zero':0,'positive_H3':0,'unexcluded_records':0,'weighted_associative_tables':0,'normalized_associative_tables':0,'biset_arrays':0,'weighted_H1zero_H2one_candidates':0,'associativity_equations':0,'cocycle_equations':0,'primitive_equations':0}
 profiles=[];all_digests=hashlib.sha256()
 details=OUT/'profiles_verified.tsv'
 with details.open('x')as log:
  log.write('index\trecords\tsquare_zero\tpositive_H3\tgzip_sha256\tuncompressed_sha256\n')
  for i in range(944):
   p=actual[i];x=read(p);walk(x);assert x['status']=='CHECKED_COMPLETE'and(x['index'],x['objects'],x['arrows'])==(i,5,19)and tuple(x['profile'])==rows[i]
   assert x['manifest']==ref(mp)and x['manifest_sha256']==sha(mp)
   marker=verify(x['producer_marker']);prod=read(marker);walk(prod);assert prod['status']=='PRODUCER_CLOSED_EXIT_ZERO'and prod['index']==i and tuple(prod['profile'])==rows[i]and prod['manifest_sha256']==sha(mp)
   launch=read(marker.parent/'launch.json');assert launch['index']==i and tuple(launch['profile'])==rows[i]and launch['manifest_sha256']==sha(mp)
   assert launch['command']==[b['producer_binary']['path'],'/dev/stdout',str(ROOT/'outputs/monoid_census'),str(ledger),str(i),str(i+1),'19','5']
   pe=read(verify(prod['exit']));assert pe['returncode']==0 and pe['stream_error']is None
   g,lines=scalar_footer(verify(prod['stderr']));assert g==prod['generator']==x['generator']
   assert(g['first'],g['last'],g['source_profiles'],g['arrows'],g['objects'],g['distributions'],g['proved_corner_choices'],g['surviving'])==(i,i+1,944,19,5,1,0,0)
   assert lines.count(f'SELECTED_PROFILE index={i}')==1
   assert x['certificate']==prod['certificate'];cert=verify(prod['certificate']);h=hashlib.sha256();size=count=0;reason={2:0,3:0,4:0}
   with gzip.open(cert,'rb')as f:
    head=f.readline();assert head==HEADER;h.update(head);size+=len(head)
    for line in f:
     assert line.endswith(b'\n');v=line[:-1].split(b'\t');assert len(v)==6 and len(v[0])==len(v[1])==19 and len(v[2])==361
     histogram=[0]*25
     for a,c in zip(v[0],v[1]):
      a-=48;c-=48;assert 0<=a<5 and 0<=c<5;histogram[5*a+c]+=1
     assert tuple(histogram)==rows[i]
     code=int(v[3]);assert code in reason;reason[code]+=1;h.update(line);size+=len(line);count+=1
   info={'uncompressed_sha256':h.hexdigest(),'uncompressed_bytes':size,'records':count,'reason_counts':{str(a):c for a,c in reason.items()}}
   assert info==prod['stream_info']==x['stream_info']and count==g['hom_orbit_candidates_written']and reason[2]==g['square_zero']and reason[3]==g['third_positive']and reason[4]==0
   ce=read(verify(x['checker_exit']));assert ce['returncode']==0 and ce['command']==[b['checker_binary']['path'],str(cert)]and ce['input']==prod['certificate']and ce['checker_binary']==b['checker_binary']
   checked=read(verify(x['checker_stdout']));verify(x['checker_stderr']);assert checked==x['checker']and checked['status']=='PASS'and checked['records']==count and checked['square_zero']==reason[2]and checked['positive_H3']==reason[3]and checked['unexcluded_records']==0
   for key in ('records','square_zero','positive_H3','unexcluded_records','associativity_equations','cocycle_equations','primitive_equations'):totals[key]+=checked[key]
   for key,source in [('weighted_associative_tables','corner_representative_tables'),('normalized_associative_tables','normalized_associative_tables'),('biset_arrays','biset_arrays'),('weighted_H1zero_H2one_candidates','H1zero_H2one_candidates')]:totals[key]+=g[source]
   pr={'index':i,'complete_receipt':ref(p),'producer_marker':ref(marker),'producer_exit':prod['exit'],'checker_exit':x['checker_exit'],'certificate':prod['certificate'],'records':count,'uncompressed_sha256':h.hexdigest()};profiles.append(pr)
   all_digests.update(f'{i}\t{count}\t{h.hexdigest()}\n'.encode());log.write(f'{i}\t{count}\t{reason[2]}\t{reason[3]}\t{prod["certificate"]["sha256"]}\t{h.hexdigest()}\n')
   if (i+1)%100==0:print(json.dumps({'verified_profiles':i+1,'records':totals['records']}),flush=True)
 assert totals['records']==summary['records']==1167390 and totals['unexcluded_records']==0
 console=RUN/'console_001.stdout';messages=[json.loads(s)for s in console.read_text().splitlines()];assert len(messages)==945 and messages[-1]==summary
 assert {x['complete']for x in messages[:-1]}==set(range(944))and all(x['objects']==5 and x['unexcluded']==0 for x in messages[:-1])
 assert sum(x['records']for x in messages[:-1])==totals['records']and (RUN/'console_001.stderr').stat().st_size==0
 result={'status':'PASS_COMPLETE_FIVE_OBJECT_NINETEEN_ACYCLIC_SCOPE_AND_LITERALS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'program':ref(Path(__file__)),'manifest':ref(mp),'scope_audit':b['full_scope_audit'],'root_review':inv['root_review'],'production_observed_exit':ref(observation),'invocation':ref(invocation_path),'summary':ref(summary_path),'console_stdout':ref(console),'console_stderr':ref(RUN/'console_001.stderr'),'full_profile_partition':{'canonical':445562,'proved_structurally':444618,'required_finite':944,'checked_finite':944,'missing':0},'totals':totals,'ordered_profile_stream_digest':all_digests.hexdigest(),'profile_detail':ref(details),'profiles':profiles,'verified_binding_count':len(SEEN),'scope':'Complete connected five-object acyclic-support nineteen-arrow exclusion: all structural profiles and every944 residual profile are joined to literal independent zero-square or positive-H3 certificates, with no unexcluded record. Smaller arrow counts use the separately proved global eighteen-arrow exclusion.'}
 p=OUT/'complete_verified.json';write(p,result);logical=ROOT/'acyclic/outputs/five19_complete_independent_join.json';assert not logical.exists();logical.symlink_to(p)
 print(json.dumps({'status':result['status'],'receipt':ref(p),'totals':totals}),flush=True)
if __name__=='__main__':main()
