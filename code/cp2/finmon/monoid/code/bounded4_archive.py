#!/usr/bin/env python3
"""Archive the complete newly generated streams with counts and digests."""
from pathlib import Path
import gzip,hashlib,json,shutil

ROOT=Path(__file__).resolve().parents[1]
records=[]
for no in (216,217,221):
    for suffix in ('scope.tsv','homology.tsv'):
        source=Path(f'/tmp/FINMON_CP2_bounded4_{no}_{suffix}');target=ROOT/'certificates'/f'bounded4_{no}_{suffix}.gz'
        digest=hashlib.sha256();lines=0
        with source.open('rb') as inp,gzip.open(target,'wb') as out:
            for line in inp:digest.update(line);lines+=1;out.write(line)
        records.append({'file':target.name,'uncompressed_sha256':digest.hexdigest(),'compressed_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),
          'uncompressed_bytes':source.stat().st_size,'compressed_bytes':target.stat().st_size,'data_rows':lines-1})
    for suffix in ('.out','_check.out'):
        source=Path(f'/tmp/FINMON_CP2_bounded4_{no}{suffix}')
        shutil.copyfile(source,ROOT/'certificates'/f'bounded4_{no}{suffix}')
shutil.copyfile('/tmp/FINMON_CP2_bounded4_residual_cups.out',ROOT/'certificates/bounded4_residual_cups.out')
out=ROOT/'certificates/bounded4_stream_manifest.json';out.write_text(json.dumps(records,indent=2)+'\n')
print(json.dumps(records,indent=2))
