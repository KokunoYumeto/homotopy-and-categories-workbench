#!/usr/bin/env python3
"""Construction probe of the first source graph with a genuine triangle.

No census/minimality claim. Source forest theorem exploration suggests this
six-label family; test every64 binary R maps with exact finite nerves.
"""
from pathlib import Path
import itertools,json,sys,time,hashlib,importlib.util
from probe_universal_squares import universal,analyze
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('independent_literal_universal',ROOT/'monoid/code/check_universal_short_prunes.py');checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
P=[0,0,1,1,0,1];Q=[3,4,5,0,1,2,1,2,0]
records=[];positives=[];start=time.monotonic()
for r in itertools.product(range(2),repeat=6):
 short={'profile':[2,2,3,1,3,6,3,3,2,2],'p':P,'q':Q,'r':list(r)}
 table=universal(short);result=analyze(table);ind=checker.construct_and_check(short)
 assert result['betti']==ind['betti']and result['f_vector']==ind['f_vector']and table['profile']==ind['actual_hom_profile']
 row={'short':short,'table':table,'analysis':result,'independent':ind};records.append(row)
 if result['nonzero_square']:positives.append(row)
out=ROOT/'acyclic/outputs/six_label_triangle_probe.json'
report={'status':'COMPLETE64_CONSTRUCTION_PROBE_ONLY','source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'records':records,'nonzero_square_count':len(positives),'seconds':time.monotonic()-start};out.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'status':report['status'],'seconds':report['seconds'],'positive_models':[{k:r['analysis'][k]for k in ['arrows','betti','nonzero_square']}for r in positives],'homology_histogram':{str(b):sum(tuple(r['analysis']['betti'])==b for r in records)for b in sorted({tuple(r['analysis']['betti'])for r in records})}}))
for i,row in enumerate(positives):
 (ROOT/f'acyclic/outputs/six_label_triangle_positive_{i:03d}.json').write_text(json.dumps(row,indent=2)+'\n')
