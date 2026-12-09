#!/usr/bin/env python3
"""No-import four19 join:744 pendant proofs plus756V1/1393V2/779continuation.

The frozen producer/checker and every per-profile literal validation are unchanged.
All exact779 continuation invocations and their observed exits are explicit;
individual closed receipts survive interruption, while partials never do.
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
 initial_v2_invocation=verify(read(BASE/'scope19/pendant_continuation_001/selected_schedule.json')['old_invocation'])
 inv2=read(initial_v2_invocation);walk(inv2)
 assert inv2['status']=='STARTED'and inv2['manifest']==s['new_manifest']and inv2['indices']==new_indices and inv2['workers']==2
 for inv,b in [(inv1,b1),(inv2,b2)]:
  rr=read(verify(inv['root_review']));walk(rr);assert rr['status'].startswith('PASS')
  for key,value in [('runner_source',b['runner_source']),('engine_derivation',b['engine_derivation']),('builds',b['builds']),('controls',b['closed18_controls'])]:assert rr[key]==value
 launch=BASE/'outputs/four19_v2_observed_launch.json';l=read(launch);walk(l)
 assert(l['session_id'],l['tool_chunk'])==(33236,'970331')and l['selected_schedule']==ref(SCHEDULE)
 context=pendant_bindings(s,manifests,rows,frozen,initial_v2_invocation)
 return s,manifests,rows,frozen,context,partition_review,switch_exit,launch


def pendant_bindings(s,manifests,rows,frozen,initial_v2_invocation):
 cpath=BASE/'scope19/pendant_continuation_001/selected_schedule.json'
 assert sha(cpath)=='ca9c81e7ddca48679eb5e19b18eb166ac3d2215371e4e30bc5064ca871267f62'
 c=read(cpath);walk(c)
 assert c['status']=='PASS_EXACT_FOUR19_PENDANT_CONTINUATION_PARTITION'
 assert (c['all_profiles'],c['proved_profiles'],c['finite_profiles'],c['preserved_V1_closed'],c['preserved_V2_closed'],c['remaining_count'])==(3672,744,2928,797,1856,779)
 assert c['prior_schedule']['sha256']==sha(SCHEDULE) and c['ledger']==s['ledger'] and c['manifest']==s['new_manifest']
 assert c['run_lock_held_through_freeze']is True and c['handler_summary']is None
 assert c['runner_source']==manifests[2]['bindings']['runner_source']
 assert c['old_invocation']==ref(initial_v2_invocation)
 observed=read(verify(c['observed_stop']));walk(observed)
 assert observed['status']=='OBSERVED_FOUR19_V2_TOOL_EXIT_WITHOUT_HANDLER_SUMMARY'
 assert (observed['session_id'],observed['exit_code'],observed['requested_signal'],observed['tool_chunk'])==(33236,130,2,'460de7')
 assert not (NEW/('summary_'+initial_v2_invocation.stem.removeprefix('invocation_')+'.json')).exists()
 freezer_exit=BASE/'scope19/pendant_continuation_001/observed_freezer_execution.json'
 ex=read(freezer_exit);walk(ex)
 assert(ex['session_id'],ex['exit_code'],ex['tool_chunk'])==(90695,0,'1e230c') and ex['receipt']==ref(cpath)
 review_path=ROOT/'outputs/four19_pendant_partition_root_review.json'
 assert sha(review_path)=='13c3a4b4768842245027b89f09d0c09debd2a379f0f137ff73f34cb75301da8d'
 review=read(review_path);walk(review)
 assert review['status']=='PASS_ROOT_EXACT_FOUR19_PENDANT_CONTINUATION_779'
 assert review['selected_schedule']==ref(cpath) and review['exact_selected_indices']==c['selected_indices']
 assert review['partition']=={'total':3672,'pendant_proof':744,'adopted_V1':756,'adopted_V2':1393,'remaining':779}
 for key,bkey in [('runner_source','runner_source'),('engine_derivation','engine_derivation'),('builds','builds'),('controls','closed18_controls')]:
  assert review[key]==manifests[2]['bindings'][bkey]
 assert review['manifest']==s['new_manifest'] and review['proof_review']==c['proof_review'] and review['observed_stop']==c['observed_stop']
 assert sha(verify(c['proof_review']))=='4f23302bb8fddcfa8eae433025310e5a0e4845c84172d398dbf1f3de1f69a82a'
 assert sha(verify(c['peer_scope']))=='ed8c6baf78358ea8d94a96de777c070425ffb5e669e4ae3d18e8380e9d811497'
 assert read(c['proof_review']['path'])['status'].startswith('PASS') and read(c['peer_scope']['path'])['status'].startswith('PASS')
 supplement=read(verify(c['supplement']));walk(supplement)
 assert c['supplement']['sha256']=='2ffcf85b762ffe66ecef85d7e6fdc1026c48d592963ec504f78b68f8f7460a1f'
 assert supplement['status']=='PASS_EXACT_ARBITRARY_STALK_PENDANT_NINETEEN_PREDICATE_SUPPLEMENT'
 assert supplement['proof']['sha256']=='ccab8f06558c2adeae324c3b58489a6839ef8c58caa6a77e8aef181140a60170'
 part=next(x for x in supplement['supports']if x['support']=='four');assert part['objects']==4 and part['original_ledger']==s['ledger']
 assert(part['original_profiles'],part['proved_profiles'],part['remaining_profiles'],part['predicate_count'])==(3672,744,2928,176256)
 graph=read(verify(part['previous_scope']));walk(graph)
 prior=next(x for x in graph['object_scopes']if x['objects']==4)
 assert prior['new_ledger']==s['ledger'] and len(prior['remaining_indices'])==3672
 bits=[];proof_rows=[];remaining=[];kept=[];raw=Path(s['ledger']['path']).read_bytes().splitlines(keepends=True)
 # Separate literal replay, including all negative predicates, every object
 # map, every deletion matrix, and the exact2928-line complement.
 for index,(h,oid,line)in enumerate(zip(rows,prior['remaining_indices'],raw)):
  witnesses=[]
  for p in range(4):
   neighbors={j for j in range(4)if j!=p and(h[4*p+j]or h[4*j+p])}
   for q in range(4):
    if q==p:continue
    for r in range(4):
     if r in(p,q):continue
     for source in(True,False):
      stalk=h[4*p+q]if source else h[4*q+p]
      wrong=h[4*q+p]if source else h[4*p+q]
      fixed=h[4*r+q]if source else h[4*q+r]
      hit=(h[5*p]<=4 and neighbors=={q}and stalk>0 and wrong==0 and fixed==1)
      bits.append('1'if hit else'0')
      if hit:
       retained=[j for j in range(4)if j!=p];smaller=[h[4*a+b]for a in retained for b in retained]
       size=sum(smaller);assert size==19-h[5*p]-stalk<=17
       mapping=[retained.index(r if j==p else j)for j in range(4)]
       witnesses.append({'pendant':p,'neighbor':q,'retained_arrow_endpoint':r,'direction':'source'if source else'sink','corner_order':h[5*p],'pendant_stalk':stalk,'retained_singleton_stalk':fixed,'deleted_arrows':19-size,'smaller_arrows':size,'retained_objects':retained,'object_retraction':mapping,'smaller_hom_matrix':smaller,'proof':'CP2:A-nineteen-pendant-arbitrary-stalk-fold'})
  if witnesses:proof_rows.append({'previous_index':index,'original_index':oid,'hom_matrix':list(h),'witnesses':witnesses})
  else:remaining.append(index);kept.append(line)
 assert ''.join(bits)==part['predicate_bits'] and proof_rows==part['proved_rows'] and remaining==part['remaining_previous_indices']
 assert [prior['remaining_indices'][i]for i in remaining]==part['remaining_original_indices']
 assert b''.join(kept)==verify(part['new_ledger']).read_bytes()
 proofs={x['previous_index']for x in proof_rows};assert len(proofs)==744
 frozen2={x['index']:x for x in c['closed_V2_receipts']}
 assert len(frozen2)==1856 and set(frozen2)<=set(s['selected_indices'])
 a1=set(frozen)-proofs;a2=set(frozen2)-proofs
 selected=set(range(3672))-proofs-a1-a2
 assert a1==set(c['adopted_V1_indices'])and a2==set(c['adopted_V2_indices'])and selected==set(c['selected_indices'])
 assert (len(a1),len(a2),len(selected))==(756,1393,779)
 assert not a1&a2 and not a1&selected and not a2&selected
 assert proofs|a1|a2|selected==set(range(3672))
 assert set(c['redundant_V1_proof_indices'])==set(frozen)&proofs and set(c['redundant_V2_proof_indices'])==set(frozen2)&proofs
 assert sum(x['records']for x in frozen2.values())==c['preserved_V2_records']==3755255
 for i,x in frozen2.items():
  assert x['receipt']['path']==str(NEW/f'profile_{i:04d}.complete.json')
  verify(x['receipt']);verify(x['certificate'])
 continuations=[]
 for invpath in sorted(NEW.glob('invocation_*.json')):
  if invpath==initial_v2_invocation:continue
  inv=read(invpath);walk(inv)
  assert inv['status']=='STARTED'and inv['indices']==c['selected_indices']and inv['workers'] in (1,2)
  assert inv['manifest']==s['new_manifest']and inv['runner_source']==c['runner_source']and inv['root_review']==ref(review_path)
  continuations.append((invpath,inv))
 assert continuations, 'No approved exact779 invocation exists'
 files={int(p.name.split('.')[0].split('_')[1]):p for p in NEW.glob('profile_*.complete.json')}
 assert set(files)<=set(s['selected_indices'])
 assert set(frozen2)<=set(files)
 missing=[i for i in c['selected_indices']if i not in files]
 return {'schedule_path':cpath,'schedule':c,'review_path':review_path,'freezer_exit':freezer_exit,'part':part,'proof_indices':proofs,'adopted_V1':a1,'adopted_V2':a2,'selected':selected,'frozen_V2':frozen2,'continuations':continuations,'files':files,'missing':missing}

def continuation_exits(context,paths,manifest):
 # Full-mode caller supplies the actually observed tool records. Every
 # exact779 invocation, including a temporary resource pause, is accounted for.
 invocations={str(p):(p,x)for p,x in context['continuations']};observed={};completed=[]
 assert paths and len(paths)==len(invocations)
 for path in paths:
  path=Path(path);assert path.is_absolute()and path.is_relative_to(BASE)
  x=read(path);walk(x)
  assert x['status']=='OBSERVED_FOUR19_PENDANT_CONTINUATION_EXIT'
  assert isinstance(x['session_id'],int)and isinstance(x['tool_chunk'],str)and x['tool_chunk']
  key=x['invocation']['path'];assert key in invocations and key not in observed
  invp,inv=invocations[key];assert x['invocation']==ref(invp)and x['manifest']==manifest
  assert x['selected_schedule']==ref(context['schedule_path'])and x['runner_source']==inv['runner_source']
  launch=read(verify(x['launch_observation']));walk(launch)
  assert launch['session_id']==x['session_id']and launch['invocation']==ref(invp)and launch['selected_schedule']==x['selected_schedule']
  assert launch['runner_source']==inv['runner_source']and launch['root_review']==inv['root_review']and launch['manifest']==manifest
  assert launch['selected_count']==779 and launch['workers']==inv['workers'] and launch['exit_code']is None
  sp=NEW/('summary_'+invp.stem.removeprefix('invocation_')+'.json')
  if x['exit_code']==0:
   assert x.get('requested_signal')in(None,0)and x['summary']==ref(sp)
   summary=read(sp);walk(summary)
   assert summary['status']=='COMPLETE_REQUESTED_PROFILES'and summary['requested']==summary['checked']==779
   assert summary['not_completed']==[]and summary['unexcluded_records']==summary['stop_signal']==0
   assert summary['manifest']==manifest and summary['root_review']==inv['root_review']and summary['invocation']==invp.stem.removeprefix('invocation_')
   completed.append((path,sp,summary))
  else:
   assert x['exit_code']==130 and x['requested_signal']==2
   if x['summary']is None:assert not sp.exists()
   else:
    assert x['summary']==ref(sp);summary=read(sp);walk(summary)
    assert summary['status']=='INTENTIONALLY_STOPPED_INCOMPLETE'and summary['stop_signal']==2
    assert summary['manifest']==manifest and summary['root_review']==inv['root_review']and summary['invocation']==invp.stem.removeprefix('invocation_')
  observed[key]=ref(path)
 assert set(observed)==set(invocations)and completed, 'No actual completed779 invocation observed'
 return list(observed.values()),completed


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
 ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--bindings-only',action='store_true');ap.add_argument('--continuation-exit',type=Path,action='append',default=[]);args=ap.parse_args()
 assert args.out.is_absolute()and args.out.is_relative_to(BASE)and not args.out.exists();args.out.mkdir(parents=True)
 s,manifests,rows,frozen,context,partition_review,switch_exit,launch=bindings()
 c=context['schedule']
 base={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'program':ref(Path(__file__)),'initial_schedule':ref(SCHEDULE),'continuation_schedule':ref(context['schedule_path']),'old_manifest':s['old_manifest'],'new_manifest':s['new_manifest'],'scope_audit':s['scope_audit'],'initial_root_partition_review':ref(partition_review),'root_continuation_partition_review':ref(context['review_path']),'initial_switch_observed_exit':ref(switch_exit),'V1_stop_observation':s['observed_stop'],'initial_V2_launch_observation':ref(launch),'initial_V2_stop_observation':c['observed_stop'],'continuation_freezer_observed_exit':ref(context['freezer_exit']),'pendant_supplement':c['supplement'],'pendant_root_proof_scope_review':c['proof_review'],'pendant_peer_scope_review':c['peer_scope'],'continuation_invocations':[ref(p)for p,x in context['continuations']],'proved_pendant_profiles':744,'adopted_frozen_V1_profiles':756,'adopted_frozen_V2_profiles':1393,'continuation_required_profiles':779,'total_finite_profiles':2928,'unadopted_historical_attempts':c['unadopted_attempts']}
 if args.bindings_only:
  result={**base,'status':'PASS_FROZEN_FOUR19_PENDANT_MULTI_INVOCATION_BINDINGS_ONLY','continuation_complete_receipts_present':779-len(context['missing']),'missing_continuation_indices':context['missing'],'bindings_rehashed':len(SEEN),'scope':'Only proof/source/partition/run bindings and literal predicate reconstruction. No full finite stream join or whole four-object exclusion is claimed.'}
  p=args.out/'bindings_verified.json';write(p,result);print(json.dumps({'status':result['status'],'receipt':ref(p),'missing':len(context['missing'])}),flush=True);return
 assert not context['missing'],('INCOMPLETE_REQUIRED_PROFILES',context['missing'])
 observations,completed=continuation_exits(context,args.continuation_exit,s['new_manifest'])
 totals=CounterLike();by_phase={1:CounterLike(),2:CounterLike(),3:CounterLike()};profiles=[];digest=hashlib.sha256()
 detail=args.out/'profiles_verified.tsv'
 with detail.open('x')as log:
  log.write('index\tphase\tversion\trecords\tsquare_zero\tpositive_H3\tgzip_sha256\tuncompressed_sha256\n')
  for index in range(3672):
   if index in context['proof_indices']:continue
   phase=1 if index in context['adopted_V1']else 2 if index in context['adopted_V2']else 3
   version=1 if phase==1 else 2
   old=frozen[index]if phase==1 else context['frozen_V2'][index]if phase==2 else None
   p=verify(old['receipt'])if old else context['files'][index]
   row,checked,g=verify_profile(index,version,p,manifests[version],rows[index],old);row['phase']=phase;profiles.append(row)
   for key in ['records','square_zero','positive_H3','unexcluded_records','associativity_equations','cocycle_equations','primitive_equations']:
    totals.add(key,checked[key]);by_phase[phase].add(key,checked[key])
   for key,source in [('weighted_associative_tables','corner_representative_tables'),('normalized_associative_tables','normalized_associative_tables'),('biset_arrays','biset_arrays'),('weighted_H1zero_H2one_candidates','H1zero_H2one_candidates')]:totals.add(key,g[source]);by_phase[phase].add(key,g[source])
   digest.update(f'{index}\t{phase}\t{version}\t{row["records"]}\t{row["uncompressed_sha256"]}\n'.encode())
   log.write(f'{index}\t{phase}\t{version}\t{row["records"]}\t{checked["square_zero"]}\t{checked["positive_H3"]}\t{row["certificate"]["sha256"]}\t{row["uncompressed_sha256"]}\n')
   if len(profiles)%100==0:print(json.dumps({'verified_profiles':len(profiles),'records':totals['records']}),flush=True)
 assert len(profiles)==2928 and totals['unexcluded_records']==0
 assert by_phase[1]['records']==sum(frozen[i]['records']for i in context['adopted_V1'])
 assert by_phase[2]['records']==sum(context['frozen_V2'][i]['records']for i in context['adopted_V2'])
 assert all(by_phase[3]['records']==summary['records']for observation,summaryp,summary in completed)
 result={**base,'status':'PASS_COMPLETE_FOUR_OBJECT_NINETEEN_PENDANT_MULTI_INVOCATION_SCOPE_AND_LITERALS','continuation_observed_exits':observations,'completed_continuation_summaries':[ref(p)for o,p,su in completed],'full_profile_partition':{'canonical':106561,'proved_structurally':103633,'previous_structural':102889,'new_pendant_proofs':744,'required_finite':2928,'checked_finite':2928,'adopted_V1':756,'adopted_frozen_V2':1393,'continuation_V2':779,'missing':0},'totals':dict(totals),'totals_by_phase':{str(k):dict(v)for k,v in by_phase.items()},'ordered_profile_stream_digest':digest.hexdigest(),'profile_detail':ref(detail),'profiles':profiles,'bindings_rehashed':len(SEEN),'scope':'Complete connected four-object acyclic-support nineteen-arrow exclusion, using the independently reviewed structural profile proofs. Every2928 residual profile has its exact closed independently checked zero-square or positive-H3 stream. Only individually closed frozen receipts are adopted from stopped invocations; all779 continuation indices are checked and at least one actual completed779 invocation is required. Temporary stops and absent handler summaries remain explicit historical facts. Smaller arrow counts use the separately proved global<=18 exclusion.'}
 p=args.out/'complete_verified.json';write(p,result);print(json.dumps({'status':result['status'],'receipt':ref(p),'totals':dict(totals)}),flush=True)


class CounterLike(dict):
 def add(self,key,value):self[key]=self.get(key,0)+value

if __name__=='__main__':main()
