#!/usr/bin/env python3
"""No-import join of exactly797 preserved V1 and2875 selected V2 profiles.

Bindings-only mode cannot claim a finite completion. Full mode requires the
observed V2 exit, its exact completed invocation, and every literal stream.
The stopped V1 run has no handler summary; only its individually closed frozen
receipts are adopted. Unclosed historical attempts are never mathematical input.
"""
from pathlib import Path
import argparse,datetime,gzip,hashlib,json
ROOT=Path('/workspace/scratch/6c8d362e23d7/FINMON_CP2')
BASE=Path('/workspace/library-files/FINMON_CP2_work/acyclic_reviews')
SCHEDULE=BASE/'scope19/engine_v2/switch_002/selected_schedule.json'
OLD=BASE/'scope19/engine_v1/objects4_production_001'
NEW=BASE/'scope19/engine_v2/objects4_production_001'
HEADER=b'source\ttarget\tcomposition\treason\talpha\tprimitive\n'
SEEN={}
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb')as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def ref(p):
 p=Path(p);return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
def verify(r):
 p=Path(r['path']);assert p.is_absolute(),r
 key=(str(p),r['sha256'],r.get('bytes'))
 if key not in SEEN:
  assert sha(p)==r['sha256']and('bytes'not in r or p.stat().st_size==r['bytes']),r
  SEEN[key]=True
 return p
def walk(x):
 if isinstance(x,dict):
  if 'path'in x and'sha256'in x:verify(x)
  for v in x.values():walk(v)
 elif isinstance(x,list):
  for v in x:walk(v)
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 with p.open('x')as f:json.dump(x,f,indent=2);f.write('\n')
def unique(directory,pattern):
 files=list(directory.glob(pattern));assert len(files)==1,(directory,pattern,len(files));return files[0]
def footer(p):
 lines=p.read_text().splitlines();assert lines and lines[-1].startswith('COMPLETE_PROFILE_RANGE ')
 values={}
 for token in lines[-1].split()[1:]:
  k,v=token.split('=');assert k not in values and v.isdecimal();values[k]=int(v)
 return values,lines

def bindings():
 assert sha(SCHEDULE)=='1a547f7857868a463f77a507197f4dc92491145bf27c2c0708b40816ea89aceb'
 s=read(SCHEDULE)
 assert s['total_profiles']==3672 and s['old_complete_count']==797 and s['remaining_count']==2875
 assert s['old_summary_absent']is True and s['old_run_lock_held_through_join']is True
 # The preserved inventory documents history; unadopted partial bytes are not
 # recursively promoted into a mathematical premise of this completion join.
 for name in ['source','root_review','observed_stop','old_manifest','new_manifest','old_invocation','ledger','scope_audit']:walk(s[name])
 old_indices=s['old_complete_indices'];new_indices=s['selected_indices']
 assert len(old_indices)==len(set(old_indices))==797 and len(new_indices)==len(set(new_indices))==2875
 assert not(set(old_indices)&set(new_indices))and set(old_indices)|set(new_indices)==set(range(3672))
 frozen={x['index']:x for x in s['old_complete_receipts']};assert set(frozen)==set(old_indices)
 assert all(x['producer_closed']is False and x['adopted']is False for x in s['unadopted_attempts'])
 assert {x['index']for x in s['unadopted_attempts']}=={127,131}and {127,131}<=set(new_indices)
 stop=read(verify(s['observed_stop']));walk(stop)
 assert stop['status']=='OBSERVED_FOUR19_V1_TOOL_EXIT_WITHOUT_HANDLER_SUMMARY'
 assert(stop['session_id'],stop['exit_code'],stop['requested_signal'],stop['tool_chunk'],stop['summary_files_observed'])==(67398,130,2,'5e4c65',0)
 assert not list(OLD.glob('summary_*.json'))
 switch_exit=BASE/'outputs/four19_v2_switch_observed_exit.json';sx=read(switch_exit);walk(sx)
 assert(sx['session_id'],sx['exit_code'],sx['tool_chunk'])==(95407,0,'bbc0b9')and sx['schedule']==ref(SCHEDULE)
 partition_review=ROOT/'outputs/four19_v2_selected_partition_root_review.json';r=read(partition_review);walk(r)
 assert sha(partition_review)=='d1848ee298c39c2d60220ad3c36baeb6f85c02fa35124376276a22670f7db554'
 assert r['status']=='PASS_ROOT_EXACT_FOUR19_V1_797_PLUS_V2_2875_PARTITION'and r['selected_schedule']==ref(SCHEDULE)
 assert(r['old_complete_profiles'],r['required_new_profiles'],r['old_literal_records'])==(797,2875,3524597)
 manifests={1:read(verify(s['old_manifest'])),2:read(verify(s['new_manifest']))}
 assert s['old_manifest']['path']==str(OLD/'run_manifest.json')and s['new_manifest']['path']==str(NEW/'run_manifest.json')
 for version,m in manifests.items():
  walk(m);assert(m['objects'],m['arrows'],m['profiles'])==(4,19,3672)
  assert m['status']==('FROZEN_MULTI19_ACYCLIC_RUN_SCOPE'if version==1 else'FROZEN_MULTI19_EXTREME_V2_ACYCLIC_RUN_SCOPE')
  assert m['bindings']['ledger']==s['ledger']and m['bindings']['full_scope_audit']==s['scope_audit']
 b1=manifests[1]['bindings'];b2=manifests[2]['bindings'];ledger=verify(s['ledger']);rows=[tuple(map(int,line.split()))for line in ledger.read_text().splitlines()]
 assert len(rows)==len(set(rows))==3672 and all(len(h)==16 and sum(h)==19 for h in rows)
 scope=read(verify(s['scope_audit']));walk(scope)
 assert scope['status']=='PASS_INDEPENDENT_COMPLETE_NINETEEN_PROFILE_SCOPE_AND_GRAPH_SUPPLEMENT'
 assert(scope['objects'],scope['arrows'],scope['canonical_profiles'],scope['original_proved_profiles'],scope['original_residual_profiles'],scope['graph_supplement_removed_profiles'],scope['proved_profiles'],scope['residual_profiles'])==(4,19,106561,102241,4320,648,102889,3672)
 assert scope['new_ledger']==ref(ledger)
 d1=read(verify(b1['engine_derivation']));walk(d1)
 assert d1['status']=='PASS_EXACT_MULTI19_GUARD_DERIVATION_AND_ALL_PROFILE_CAPACITIES'
 assert next(p for p in d1['profiles']if p['objects']==4)['ledger']==ref(ledger)
 for item in d1['derivatives']:
  text=Path(item['parent']['path']).read_text()
  for e in item['edits']:assert text.count(e['before'])==1;text=text.replace(e['before'],e['after'],1)
  assert text==Path(item['target']['path']).read_text()
 d2=read(verify(b2['engine_derivation']));walk(d2)
 assert d2['status']=='PASS_EXACT_MULTI19_EXTREME_CORNER_V2_DUAL_DERIVATION'and d2['nineteen_v1_derivation']==b1['engine_derivation']
 assert next(p for p in d2['unchanged_profiles_and_capacities']if p['objects']==4)['ledger']==ref(ledger)
 for parent,key in [('parent18','from18_edits'),('parent19','from19_edits')]:
  text=Path(d2[parent]['path']).read_text()
  for e in d2[key]:assert text.count(e['before'])==1;text=text.replace(e['before'],e['after'],1)
  assert text==Path(d2['target']['path']).read_text()
 build1=read(verify(b1['builds']));walk(build1)
 assert build1['status']=='PASS_SIX_ZERO_EXIT_REPRODUCIBLE_MULTI19_BUILDS'and len(build1['builds'])==6 and all(z['returncode']==0 for z in build1['builds'])
 for name in ['multiobject19_bisets','check_four19','check_five19']:
  pair=[x for x in build1['builds']if x['name']==name];assert len(pair)==2 and pair[0]['binary']['sha256']==pair[1]['binary']['sha256']
 build2=read(verify(b2['builds']));walk(build2)
 assert build2['status']=='PASS_TWO_REPRODUCIBLE_MULTI19_EXTREME_V2_BUILDS'and len(build2['builds'])==2 and all(z['returncode']==0 for z in build2['builds'])
 assert build2['builds'][0]['binary']['sha256']==build2['builds'][1]['binary']['sha256']and build2['derivation']==b2['engine_derivation']
 assert b2['parent_builds']==b1['builds']and b1['checker_binary']==b2['checker_binary']
 c1=read(verify(b1['closed18_controls']));walk(c1)
 assert c1['status']=='PASS_EXACT_MULTI19_ENGINE_CLOSED18_CONTROLS'and c1['records']==1012
 assert all(z['ordered_uncompressed_stream_identical']and z['all_footer_counts_identical']and z['entire_checker_json_identical']and z['generator']['returncode']==z['checker_run']['returncode']==0 for z in c1['cases'])
 c2=read(verify(b2['closed18_controls']));walk(c2)
 assert c2['status']=='PASS_MULTI19_EXTREME_V2_EXACT18_AND_LITERAL_FILTERED19_CONTROLS'
 assert c2['builds']==b2['builds']and c2['derivation']==b2['engine_derivation']and c2['unchanged_checker_builds']==b1['builds']
 assert [(z['arrows'],z['index'])for z in c2['cases']]==[(18,179),(18,196),(19,3651),(19,3534)]
 assert all(z['ordered_stream_equal_to_expected']and z['producer_execution']['returncode']==z['checker_execution']['returncode']==0 and z['generator']['surviving']==z['checker']['unexcluded_records']==0 for z in c2['cases'])
 assert all(z['all_old_counts_identical']for z in c2['cases']if z['arrows']==18)
 assert [(z['old_records'],z['removed'],z['retained'])for z in c2['cases']if z['arrows']==19]==[(726,638,88),(444,194,250)]
 inv1=read(verify(s['old_invocation']));walk(inv1)
 assert inv1['manifest']==s['old_manifest']and len(inv1['indices'])==3672 and set(inv1['indices'])==set(range(3672))
 invp=unique(NEW,'invocation_*.json');inv2=read(invp);walk(inv2)
 assert inv2['status']=='STARTED'and inv2['manifest']==s['new_manifest']and inv2['indices']==new_indices and inv2['workers']==2
 for inv,b in [(inv1,b1),(inv2,b2)]:
  rr=read(verify(inv['root_review']));walk(rr);assert rr['status'].startswith('PASS')
  for key,value in [('runner_source',b['runner_source']),('engine_derivation',b['engine_derivation']),('builds',b['builds']),('controls',b['closed18_controls'])]:assert rr[key]==value
 launch=BASE/'outputs/four19_v2_observed_launch.json';l=read(launch);walk(l)
 assert(l['session_id'],l['tool_chunk'])==(33236,'970331')and l['selected_schedule']==ref(SCHEDULE)
 files={int(p.name.split('.')[0].split('_')[1]):p for p in NEW.glob('profile_*.complete.json')}
 assert set(files)<=set(new_indices)
 missing=[i for i in new_indices if i not in files]
 return s,manifests,rows,frozen,files,missing,invp,inv2,partition_review,switch_exit,launch

def verify_profile(index,version,p,m,row,old=None):
 b=m['bindings'];mp=(OLD if version==1 else NEW)/'run_manifest.json';x=read(p);walk(x)
 assert x['status']=='CHECKED_COMPLETE'and(x['index'],x['objects'],x['arrows'])==(index,4,19)and tuple(x['profile'])==row
 assert x['manifest']==ref(mp)and x['manifest_sha256']==sha(mp)
 marker=verify(x['producer_marker']);prod=read(marker);walk(prod)
 assert prod['status']=='PRODUCER_CLOSED_EXIT_ZERO'and prod['index']==index and tuple(prod['profile'])==row and prod['manifest_sha256']==sha(mp)
 launch=read(marker.parent/'launch.json');assert launch['index']==index and tuple(launch['profile'])==row and launch['manifest_sha256']==sha(mp)
 assert launch['command']==[b['producer_binary']['path'],'/dev/stdout',str(ROOT/'outputs/monoid_census'),b['ledger']['path'],str(index),str(index+1),'19','4']
 pe=read(verify(prod['exit']));assert pe['returncode']==0 and pe['stream_error']is None
 g,lines=footer(verify(prod['stderr']));assert g==prod['generator']==x['generator']
 assert(g['first'],g['last'],g['source_profiles'],g['arrows'],g['objects'],g['distributions'],g['surviving'])==(index,index+1,3672,19,4,1,0)
 assert g['proved_corner_choices']==0 if version==1 else g['proved_corner_choices']>=0
 assert lines.count(f'SELECTED_PROFILE index={index}')==1 and x['certificate']==prod['certificate']
 cert=verify(prod['certificate']);digest=hashlib.sha256();size=count=0;reasons={2:0,3:0,4:0}
 with gzip.open(cert,'rb')as f:
  header=f.readline();assert header==HEADER;digest.update(header);size+=len(header)
  for line in f:
   assert line.endswith(b'\n');v=line[:-1].split(b'\t');assert len(v)==6 and len(v[0])==len(v[1])==19 and len(v[2])==361
   hist=[0]*16
   for a,c in zip(v[0],v[1]):
    a-=48;c-=48;assert 0<=a<4 and 0<=c<4;hist[4*a+c]+=1
   assert tuple(hist)==row;reason=int(v[3]);assert reason in reasons;reasons[reason]+=1;digest.update(line);size+=len(line);count+=1
 stream={'uncompressed_sha256':digest.hexdigest(),'uncompressed_bytes':size,'records':count,'reason_counts':{str(a):b for a,b in reasons.items()}}
 assert stream==prod['stream_info']==x['stream_info']and count==g['hom_orbit_candidates_written']
 assert reasons[2]==g['square_zero']and reasons[3]==g['third_positive']and reasons[4]==0
 ce=read(verify(x['checker_exit']));assert ce['returncode']==0 and ce['command']==[b['checker_binary']['path'],str(cert)]and ce['input']==prod['certificate']and ce['checker_binary']==b['checker_binary']
 checked=read(verify(x['checker_stdout']));verify(x['checker_stderr'])
 assert checked==x['checker']and checked['status']=='PASS'and checked['records']==count and checked['square_zero']==reasons[2]and checked['positive_H3']==reasons[3]and checked['unexcluded_records']==0
 if old is not None:
  assert old['receipt']==ref(p)and old['certificate']==prod['certificate']and old['records']==count and old['uncompressed_sha256']==digest.hexdigest()
 return {'index':index,'version':version,'complete_receipt':ref(p),'producer_marker':ref(marker),'producer_exit':prod['exit'],'checker_exit':x['checker_exit'],'certificate':prod['certificate'],'records':count,'uncompressed_sha256':digest.hexdigest()},checked,g

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--bindings-only',action='store_true');ap.add_argument('--observed-exit',type=Path);args=ap.parse_args()
 assert args.out.is_absolute()and args.out.is_relative_to(BASE)and not args.out.exists();args.out.mkdir(parents=True)
 s,manifests,rows,frozen,files,missing,invp,inv2,partition_review,switch_exit,launch=bindings()
 base={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'program':ref(Path(__file__)),'schedule':ref(SCHEDULE),'old_manifest':s['old_manifest'],'new_manifest':s['new_manifest'],'scope_audit':s['scope_audit'],'root_partition_review':ref(partition_review),'switch_observed_exit':ref(switch_exit),'old_stop_observation':s['observed_stop'],'new_launch_observation':ref(launch),'new_invocation':ref(invp),'old_complete_profiles':797,'new_required_profiles':2875,'total_finite_profiles':3672,'unadopted_historical_attempts':s['unadopted_attempts']}
 if args.bindings_only:
  result={**base,'status':'PASS_FROZEN_FOUR19_MIXED_ENGINE_BINDINGS_ONLY','new_complete_receipts_present':len(files),'missing_new_indices':missing,'bindings_rehashed':len(SEEN),'scope':'Only source/proof/partition/run bindings and an observed receipt inventory. No closed-profile stream has been adopted by this bindings-only run and no complete four-object exclusion is asserted.'}
  p=args.out/'bindings_verified.json';write(p,result);print(json.dumps({'status':result['status'],'receipt':ref(p),'missing':len(missing)}),flush=True);return
 assert not missing,('INCOMPLETE_REQUIRED_PROFILES',missing)
 assert args.observed_exit and args.observed_exit.is_relative_to(BASE)
 observed=read(args.observed_exit);walk(observed)
 assert observed['session_id']==33236 and observed['exit_code']==0 and isinstance(observed['tool_chunk'],str)and observed['tool_chunk']
 assert observed['manifest']==s['new_manifest']and observed['invocation']==ref(invp)
 summaryp=unique(NEW,'summary_*.json');summary=read(summaryp);walk(summary)
 assert summary['status']=='COMPLETE_REQUESTED_PROFILES'and summary['requested']==summary['checked']==2875 and summary['not_completed']==[]and summary['unexcluded_records']==summary['stop_signal']==0
 assert summary['manifest']==s['new_manifest']and summary['root_review']==inv2['root_review']and summary['invocation']==invp.stem.removeprefix('invocation_')
 totals=CounterLike();by_version={1:CounterLike(),2:CounterLike()};profiles=[];digest=hashlib.sha256()
 detail=args.out/'profiles_verified.tsv'
 with detail.open('x')as log:
  log.write('index\tversion\trecords\tsquare_zero\tpositive_H3\tgzip_sha256\tuncompressed_sha256\n')
  for index in range(3672):
   version=1 if index in frozen else 2;p=verify(frozen[index]['receipt'])if version==1 else files[index]
   row,checked,g=verify_profile(index,version,p,manifests[version],rows[index],frozen.get(index));profiles.append(row)
   for key in ['records','square_zero','positive_H3','unexcluded_records','associativity_equations','cocycle_equations','primitive_equations']:
    totals.add(key,checked[key]);by_version[version].add(key,checked[key])
   for key,source in [('weighted_associative_tables','corner_representative_tables'),('normalized_associative_tables','normalized_associative_tables'),('biset_arrays','biset_arrays'),('weighted_H1zero_H2one_candidates','H1zero_H2one_candidates')]:totals.add(key,g[source]);by_version[version].add(key,g[source])
   digest.update(f'{index}\t{version}\t{row["records"]}\t{row["uncompressed_sha256"]}\n'.encode())
   log.write(f'{index}\t{version}\t{row["records"]}\t{checked["square_zero"]}\t{checked["positive_H3"]}\t{row["certificate"]["sha256"]}\t{row["uncompressed_sha256"]}\n')
   if(index+1)%100==0:print(json.dumps({'verified_profiles':index+1,'records':totals['records']}),flush=True)
 assert by_version[1]['records']==s['old_literal_records']==3524597 and by_version[2]['records']==summary['records']and totals['unexcluded_records']==0
 console=NEW/'console_001.stdout';messages=[json.loads(line)for line in console.read_text().splitlines()]
 assert len(messages)==2876 and messages[-1]==summary and {x['complete']for x in messages[:-1]}==set(s['selected_indices'])
 assert all(x['objects']==4 and x['unexcluded']==0 for x in messages[:-1])and sum(x['records']for x in messages[:-1])==by_version[2]['records']
 assert(NEW/'console_001.stderr').stat().st_size==0
 result={**base,'status':'PASS_COMPLETE_FOUR_OBJECT_NINETEEN_MIXED_SCOPE_AND_LITERALS','production_observed_exit':ref(args.observed_exit),'new_summary':ref(summaryp),'console_stdout':ref(console),'console_stderr':ref(NEW/'console_001.stderr'),'full_profile_partition':{'canonical':106561,'proved_structurally':102889,'required_finite':3672,'checked_finite':3672,'old_V1':797,'new_V2':2875,'missing':0},'totals':dict(totals),'totals_by_version':{str(k):dict(v)for k,v in by_version.items()},'ordered_profile_stream_digest':digest.hexdigest(),'profile_detail':ref(detail),'profiles':profiles,'bindings_rehashed':len(SEEN),'scope':'Complete connected four-object acyclic-support nineteen-arrow exclusion, conditional on the separately reviewed structural profile proofs. Every3672 residual profile is joined to its exact independently checked zero-square or positive-H3 certificates. Only individually closed frozen797 V1 receipts are used from the interrupted run; no V1 summary or unclosed historical attempt is invented or adopted. Smaller arrow counts use the separately proved global<=18 exclusion.'}
 p=args.out/'complete_verified.json';write(p,result);print(json.dumps({'status':result['status'],'receipt':ref(p),'totals':dict(totals)}),flush=True)

class CounterLike(dict):
 def add(self,key,value):self[key]=self.get(key,0)+value

if __name__=='__main__':main()
