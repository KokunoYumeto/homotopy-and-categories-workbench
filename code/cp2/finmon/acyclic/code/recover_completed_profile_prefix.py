"""Recover only fully closed profiles from a killed compressed search.

Each profile row is emitted after its entire DFS returns. The exact number
and order of its retained tables are recorded there. This program copies
only that independently counted table prefix into a newly closed gzip file;
it neither modifies nor claims a complete footer for the interrupted input.
"""
import argparse, gzip, hashlib, json, shutil, time, zlib
from pathlib import Path

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        while b:=f.read(1<<20):h.update(b)
    return h.hexdigest()

def lines_from_prefix(path):
    decoder=zlib.decompressobj(16+zlib.MAX_WBITS);tail=b'';piece=b''
    with path.open('rb') as f:
        while True:
            if not piece:piece=f.read(65536)
            if not piece:break
            data=decoder.decompress(piece,4<<20);piece=decoder.unconsumed_tail
            parts=(tail+data).split(b'\n');tail=parts.pop()
            for line in parts:yield line+b'\n'
        if tail:raise RuntimeError('Interrupted JSON line reached before the completed-profile count')

def main():
    p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('target');p.add_argument('--arrows',type=int,required=True);a=p.parse_args();start=time.monotonic()
    src=Path(a.source);dst=Path(a.target);log=Path(str(src)+'.profiles.jsonl');original=Path(str(src)+'.tables.jsonl.gz')
    rows=[json.loads(line) for line in log.read_text().splitlines()];profiles=[tuple(r['profile']) for r in rows]
    assert profiles==sorted(set(profiles)) and all(sum(h)+5==a.arrows for h in profiles)
    expected=[(b'{"profile":'+json.dumps(r['profile'],separators=(',',':')).encode()+b',"products":[',r['retained']) for r in rows if r['retained']]
    count=sum(r['retained'] for r in rows);assert count>0
    output=Path(str(dst)+'.tables.jsonl.gz');assert not output.exists()
    data_sha=hashlib.sha256();done=0;group=0;within=0
    with output.open('wb') as raw,gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0,compresslevel=3) as out:
        buffer=[];size=0
        for line in lines_from_prefix(original):
            assert line.startswith(expected[group][0]),(done,group,line[:80])
            buffer.append(line);size+=len(line);data_sha.update(line);done+=1;within+=1
            if within==expected[group][1]:group+=1;within=0
            if size>=4<<20:out.write(b''.join(buffer));buffer=[];size=0
            if done%1000000==0:print(json.dumps({'copied_records':done,'of':count}),flush=True)
            if done==count:break
        if buffer:out.write(b''.join(buffer))
    assert done==count and group==len(expected) and within==0
    target_log=Path(str(dst)+'.profiles.jsonl');shutil.copyfile(log,target_log)
    mapping={'nodes':'nodes','tables':'normalized_associative_tables','h1pass':'h1pass','h2pass':'h2pass','retained':'retained','top_pruned_branches':'top_pruned_branches','cup_pruned_branches':'cup_pruned_branches','adjacent_orbit_pruned_branches':'adjacent_orbit_pruned_branches','binary_act_skip':'binary_act_profiles','short_composite_skip':'short_composite_profiles','long_composite_skip':'long_composite_profiles','two_double_graph_skip':'two_double_graph_profiles','four_double_skip':'four_double_profiles'}
    summary={'status':'COMPLETE_PROFILE_PREFIX','arrows':a.arrows,'profiles':len(rows)}
    for before,after in mapping.items():summary[after]=sum(r[before] for r in rows)
    Path(str(dst)+'.summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    receipt={'status':'PASS_COMPLETED_PROFILE_PREFIX_RECOVERED','profiles':len(rows),'retained_records':count,'source_log_sha256':sha(log),'source_interrupted_stream_sha256':sha(original),'copied_log_sha256':sha(target_log),'output_uncompressed_sha256':data_sha.hexdigest(),'output_gzip_sha256':sha(output),'original_stream_footer_not_claimed':True,'source_file':str(original),'output_file':str(output),'seconds':time.monotonic()-start}
    Path(str(dst)+'.recovery.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True)

if __name__=='__main__':main()
