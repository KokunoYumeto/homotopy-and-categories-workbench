"""Complete per-profile canonical-biset runs with an independent checker.

Closed outputs are reused only after their completion marker, source and
input digests are verified. An unfinished output is never overwritten.
"""
import argparse, concurrent.futures, gzip, hashlib, json, re, subprocess, time, traceback
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
A=ROOT/'acyclic';PROFILES=A/'outputs/four17_profiles_v2.tsv'
INPUT_SHA='8edc37f1188fa7bb200e5010f502058c926164622e71105deef7ede6c060edad'
OUT=Path('/tmp/finmon_four17_bisets');BINARY=OUT/'four17_bisets';CHECK=Path('/tmp/finmon_four17/check_four17')

def sha(path):
    d=hashlib.sha256()
    with path.open('rb') as f:
        while b:=f.read(1<<20):d.update(b)
    return d.hexdigest()

SOURCES=[A/'code/four17_bisets.cpp',ROOT/'code/linear17_cup_producer.hpp',ROOT/'code/linear17_elementary_prunes.hpp',ROOT/'converse/scope17/check_four17.cpp']

def write(path,obj):
    tmp=Path(str(path)+'.tmp');tmp.write_text(json.dumps(obj,indent=2)+'\n');tmp.replace(path)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--workers',type=int,default=2);parser.add_argument('--indices');args=parser.parse_args()
    assert sha(PROFILES)==INPUT_SHA;rows=[list(map(int,line.split())) for line in PROFILES.read_text().splitlines()]
    assert len(rows)==1081 and all(len(h)==16 and sum(h)==17 for h in rows)
    order=sorted(range(len(rows)),key=lambda i:(max(rows[i][::5]),i))
    indices=[int(i) for i in args.indices.split(',')] if args.indices else order
    assert len(indices)==len(set(indices)) and all(0<=i<len(rows) for i in indices)
    source_sha={str(p.relative_to(ROOT)):sha(p) for p in SOURCES}
    manifest={'status':'RUNNING','profiles':indices,'profile_input_sha256':INPUT_SHA,'source_sha256':source_sha,'binary_sha256':sha(BINARY),'checker_binary_sha256':sha(CHECK),'proof_sha256':sha(A/'notes/four17_biset_scope.md')}
    write(OUT/'run_manifest.json',manifest)

    def one(index):
        start=time.monotonic();stem=OUT/f'profile_{index:04d}';final=Path(str(stem)+'.complete.json')
        if final.exists():
            r=json.loads(final.read_text());assert r['status']=='CHECKED_COMPLETE' and r['profile_ledger_sha256']==INPUT_SHA and r['source_sha256']==source_sha
            assert sha(Path(r['certificate_file']))==r['certificate_gzip_sha256']
            return r
        cert=Path(str(stem)+'.certificates.tsv.gz');partial=Path(str(stem)+'.partial.tsv.gz');serr=Path(str(stem)+'.generator.stderr')
        recovered=False
        if cert.exists():
            assert serr.exists() and serr.read_text().strip().splitlines()[-1].startswith('COMPLETE_PROFILE_RANGE ')
            recovered=True
        else:
            assert not partial.exists(),str(partial)+' is an unfinished preserved stream'
            assert not serr.exists(),str(serr)+' is an unfinished preserved log'
            with serr.open('w') as err, partial.open('wb') as dest:
                proc=subprocess.Popen([str(BINARY),'/dev/stdout',str(ROOT/'outputs/monoid_census'),str(PROFILES),str(index),str(index+1)],stdout=subprocess.PIPE,stderr=err)
                with gzip.GzipFile(filename='',mode='wb',fileobj=dest,mtime=0,compresslevel=3) as compressed:
                    while chunk:=proc.stdout.read(1<<20):compressed.write(chunk)
                proc.stdout.close();code=proc.wait()
            if code:raise RuntimeError(('generator',index,code))
            partial.rename(cert)
        summary=serr.read_text().strip().splitlines()[-1]
        assert summary.startswith('COMPLETE_PROFILE_RANGE ')
        counts={k:int(v) for k,v in re.findall(r'(\w+)=(\d+)',summary)}
        assert counts['first']==index and counts['last']==index+1 and counts['source_profiles']==1081 and counts['distributions']==1
        Path(str(stem)+'.generator.stdout').write_text(summary+'\n')
        chk=subprocess.run([str(CHECK),str(cert)],capture_output=True,text=True)
        Path(str(stem)+'.checker.stdout').write_text(chk.stdout);Path(str(stem)+'.checker.stderr').write_text(chk.stderr)
        if chk.returncode:raise RuntimeError(('independent checker',index,chk.returncode,chk.stderr))
        checked=json.loads(chk.stdout);assert checked['status']=='PASS' and checked['records']==counts['hom_orbit_candidates_written']
        for a,b in [('square_zero','square_zero'),('positive_H3','third_positive'),('unexcluded_records','surviving')]:assert checked[a]==counts[b]
        uncompressed=hashlib.sha256();lines=0;size=0
        with gzip.open(cert,'rb') as f:
            while data:=f.read(1<<20):uncompressed.update(data);size+=len(data);lines+=data.count(b'\n')
        assert lines==checked['records']+1
        rec={'status':'CHECKED_COMPLETE','index':index,'profile':rows[index],'scope':'All canonical independent biset arrays and every compatible cross-composition table; full labelled counts restored by action-orbit weights; unchanged baseline corner cuts',
             'generator':counts,'checker':checked,'certificate_file':str(cert),'certificate_gzip_sha256':sha(cert),'uncompressed_sha256':uncompressed.hexdigest(),'uncompressed_bytes':size,
             'profile_ledger_sha256':INPUT_SHA,'source_sha256':source_sha,'binary_sha256':manifest['binary_sha256'],'checker_binary_sha256':manifest['checker_binary_sha256'],'proof_sha256':manifest['proof_sha256'],
             'elapsed_seconds_current_run_or_check':time.monotonic()-start,'recovered_closed_stream':recovered}
        write(final,rec)
        print(json.dumps({'complete':index,'weighted_tables':counts['corner_representative_tables'],'normalized_tables':counts['normalized_associative_tables'],'weighted_candidates':counts['H1zero_H2one_candidates'],'literal_records':checked['records'],'unexcluded':checked['unexcluded_records'],'seconds':rec['elapsed_seconds_current_run_or_check']}),flush=True)
        return rec

    def guarded(index):
        try:return one(index)
        except Exception as e:
            failure={'status':'FAILED_NOT_COMPLETE','index':index,'error':repr(e),'traceback':traceback.format_exc()};write(OUT/f'profile_{index:04d}.failure.json',failure);print(json.dumps(failure),flush=True);return failure

    start=time.monotonic();done=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures=[pool.submit(guarded,index) for index in indices]
        for future in concurrent.futures.as_completed(futures):done.append(future.result())
    complete=[x for x in done if x['status']=='CHECKED_COMPLETE'];failed=[x['index'] for x in done if x['status']!='CHECKED_COMPLETE']
    report={'status':'COMPLETE_SELECTED_PROFILES' if not failed else 'INCOMPLETE','requested_profiles':len(indices),'checked_profiles':len(complete),'failed_profiles':failed,'weighted_tables':sum(x['generator']['corner_representative_tables'] for x in complete),'literal_records':sum(x['checker']['records'] for x in complete),'unexcluded_records':sum(x['checker']['unexcluded_records'] for x in complete),'elapsed_seconds':time.monotonic()-start}
    write(OUT/'run_summary.json',report);print(json.dumps(report),flush=True)

if __name__=='__main__':main()
