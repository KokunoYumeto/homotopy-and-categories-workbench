#!/usr/bin/env python3
"""Regenerate one closed V19 profile with V20; never a global census claim."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess,time
ROOT=Path(__file__).resolve().parents[2];OWN=ROOT/'acyclic'
WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v20/profile2378_probe')
WORK.mkdir();PARENT=OWN/'code/search_five_v20.cpp';SOURCE=OWN/'code/probe_v20_profile2378.cpp'
def info(p):
 b=p.read_bytes();return {'path':str(p),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def write(p,x):
 with p.open('x')as f:f.write(json.dumps(x,indent=2)+'\n')
assert info(PARENT)['sha256']=='17adde77cdf9fb7059b8552e5cf2d35a9408694d3d335cb4c5aee7e700932c8b'
prior=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v19/five_32_v19.profiles.jsonl')
lines=prior.read_bytes().splitlines(keepends=True);literal=lines[2378];row=json.loads(literal)
assert row['profile']==[2,3,2,1,4,4,2,4,3,2]and row['retained']==24 and row['tables']==32
with (WORK/'original_closed_profile.json').open('xb')as f:f.write(literal)
source=PARENT.read_text();changes=[]
def replace(before,after):
 global source
 assert source.count(before)==1,(before,source.count(before))
 source=source.replace(before,after);changes.append({'before':before,'after':after})
replace('int sync()override{return flush_buffer()?0:-1;}',
        'int sync()override{return flush_buffer()&&gzflush(fp,Z_SYNC_FLUSH)==Z_OK?0:-1;}')
replace(' cert<<"]}\\n";\n',' cert<<"]}\\n";cert.flush();\n')
main=source[source.index('int main(int argc,char**argv)'):]
new_main=r'''int main(int argc,char**argv){
 if(argc!=2)return 2;n=32;string stem=argv[1];
 auto start=chrono::steady_clock::now();
 cert.open(stem+".tables.jsonl.gz");universal.open(stem+".universal_prunes.jsonl.gz");
 partial.open(stem+".partial_long_prunes.jsonl.gz");profilelog.open(stem+".profiles.jsonl");
 for(int i=0;i<5;i++)for(int j=i+1;j<5;j++)hp.push_back({i,j});
 vector<int>h={2,3,2,1,4,4,2,4,3,2};run_profile(h);
 cert.close();universal.close();partial.close();profilelog.close();
 cout<<"{\"status\":\"ONE_PROFILE_PRODUCER_COMPLETE_ONLY\",\"arrows\":32,\"profiles\":"<<profiles
 <<",\"nodes\":"<<nodes<<",\"tables\":"<<tables<<",\"h1pass\":"<<h1pass<<",\"h2pass\":"<<h2pass
 <<",\"retained\":"<<retained<<",\"generated03\":"<<partial_generated03<<",\"generated14\":"<<partial_generated14
 <<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
}
'''
replace(main,new_main)
with SOURCE.open('x')as f:f.write(source)
derivation={'status':'ONE_PROFILE_V20_OBSERVATIONAL_REGENERATION_DERIVATION','utc':datetime.now(timezone.utc).isoformat(),
 'source':info(SOURCE),'parent':info(PARENT),'driver':info(Path(__file__)),'changes':changes,
 'original_closed_profile':info(WORK/'original_closed_profile.json'),'original_profile_index':2378,
 'original_profile_log':str(prior),'original_profile_log_observed_prefix_bytes':sum(map(len,lines)),
 'original_profile_log_observed_prefix_sha256':hashlib.sha256(b''.join(lines)).hexdigest(),
 'scope':'Exactly one specified profile. Two output-only changes force gzip synchronization after every retained table; the third replaces whole-census main with one call to unchanged run_profile. All mathematical enumeration code is byte-identical to V20. No global32 completion or old/new retained-table identity is asserted.'}
write(WORK/'derivation.json',derivation)
binary=WORK/'probe_v20_profile2378';argv=['g++','-std=c++17','-O2','-fno-inline',str(SOURCE),'-lz','-o',str(binary)]
write(WORK/'build_launch.json',{'argv':argv,'source':info(SOURCE),'derivation':info(WORK/'derivation.json')})
with (WORK/'build.stdout').open('xb')as out,(WORK/'build.stderr').open('xb')as err:rc=subprocess.run(argv,stdout=out,stderr=err).returncode
write(WORK/'build_exit.json',{'returncode':rc});assert rc==0
stem=WORK/'profile2378';command=[str(binary),str(stem)]
write(WORK/'launch.json',{'command':command,'binary':info(binary),'source':info(SOURCE),'derivation':info(WORK/'derivation.json'),
 'utc':datetime.now(timezone.utc).isoformat(),'scope':'One-profile regeneration and timing only; V19 production remains untouched.'})
with (WORK/'summary.json').open('xb')as out,(WORK/'stderr').open('xb')as err:rc=subprocess.run(command,cwd=ROOT,stdout=out,stderr=err).returncode
write(WORK/'exit.json',{'returncode':rc,'utc':datetime.now(timezone.utc).isoformat()});assert rc==0
summary=json.loads((WORK/'summary.json').read_text());assert summary['status']=='ONE_PROFILE_PRODUCER_COMPLETE_ONLY'and summary['profiles']==1
print(json.dumps(summary),flush=True)
