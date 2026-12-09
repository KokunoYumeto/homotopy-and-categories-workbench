#!/usr/bin/env python3
"""Bind the 109 literal row sections to every frozen 165-cover input line."""
from pathlib import Path
from datetime import datetime,timezone
import collections,hashlib,json

ROOT=Path(__file__).resolve().parents[2]
WORK=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19')
HULLS=WORK/'remaining_faithful_hulls11'
INPUTS=WORK/'remaining_faithful_hull_square11'
OUT=HULLS/'four_row_projectivity_input_scope_join.json'
assert not OUT.exists()
def ref(p):
    b=p.read_bytes()
    return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
bindings={}
def verify(value):
    if isinstance(value,dict):
        if 'path' in value and 'sha256' in value:
            p=Path(value['path']);p=p if p.is_absolute() else ROOT/p
            r=ref(p);assert r['sha256']==value['sha256']
            if 'bytes' in value:assert r['bytes']==value['bytes']
            bindings[str(p)]=r
        for v in value.values():verify(v)
    elif isinstance(value,list):
        for v in value:verify(v)
data_path=HULLS/'faithful_hulls.json'
data=json.loads(data_path.read_text())['records']
assert len(data)==165 and {h['global_index'] for h in data}==set(range(165))
by_id={h['global_index']:h for h in data}
input_path=INPUTS/'inputs_verified.json';inputs=json.loads(input_path.read_text());verify(inputs)
checked_path=HULLS/'four_row_projectivity_verified.json'
checked=json.loads(checked_path.read_text());verify(checked)
assert checked['status']=='PASS_LITERAL_FULL_THREE_DIMENSIONAL_ROW_SECTIONS_TWO_COLUMNS_ONLY'
assert checked['hull_data']==ref(data_path) and checked['coverage']==153
assert checked['literal_coefficient_equations']==20079
assert checked['projective_counts_by_order']=={'9':1,'10':10,'11':98}
sections_path=HULLS/'four_row_projectivity_sections.json'
sections=json.loads(sections_path.read_text());verify(sections)
assert checked['certificate']==ref(sections_path)
sections_by_id={x['hull_index']:x for x in sections['records']}
positive={x['hull_index'] for x in checked['projective_hulls']}
assert len(positive)==109
assert positive=={x['hull_index'] for x in sections['records'] if x['projective_section_found']}

rows=[];seen=set();shapes=collections.Counter();branch_counts=collections.Counter()
for family in inputs['source_families']:
    m=family['order'];path=Path(family['sources']['path']);lines=path.read_bytes().splitlines(keepends=True)
    assert len(lines)==family['source_classes']==len(family['local_to_hull'])
    flags=Path(family['zero_flags']['path']).read_text()
    assert flags=='source_index\tproof_mask\n'+''.join(f'{i}\t0\n' for i in range(len(lines)))
    for i,(line,link) in enumerate(zip(lines,family['local_to_hull'])):
        assert link['local_index']==i and hashlib.sha256(line).hexdigest()==link['line_sha256']
        h=by_id[link['hull_index']];assert h['global_index'] not in seen;seen.add(h['global_index'])
        z=line.decode().rstrip('\n').split('\t')
        assert len(z)==8 and list(map(int,z[:4]))==[i,m,*h['shape']]
        assert h['order']==m and h['shape']==link['shape']
        assert z[4]==''.join(chr(48+x) for row in h['table'] for x in row)
        assert list(map(int,z[5].split(',')))==h['minimal_band']
        proved=h['global_index'] in positive
        if proved:
            s=sections_by_id[h['global_index']]
            assert h['shape']==[4,2] and s['order']==m and s['full_row_dimension']==3
            assert s['literal_table_sha256']==hashlib.sha256(json.dumps(h['table'],separators=(',',':')).encode()).hexdigest()
        branch='proper14' if m<11 else 'actual151'
        gate='unconditional_rational_projective_row' if proved else 'not_excluded_by_this_supplement'
        record={'order':m,'local_index':i,'hull_index':h['global_index'],'shape':h['shape'],
                'source_line_sha256':link['line_sha256'],'branch':branch,'gate':gate}
        rows.append(record);branch_counts[branch,proved]+=1;shapes[m,tuple(h['shape']),proved]+=1
assert seen==set(range(165))
assert branch_counts=={('proper14',True):11,('proper14',False):3,('actual151',True):98,('actual151',False):53}
proper_remaining=[r for r in rows if r['branch']=='proper14' and r['hull_index'] not in positive]
assert [(r['order'],r['local_index'],r['hull_index'],r['shape']) for r in proper_remaining]==[
    (10,0,1,[4,2]),(10,3,4,[4,2]),(10,12,153,[3,3])]
proof=ROOT/'monoid/sections_remaining_four_row_projective.tex'
result={'status':'PASS_EXACT109_PROJECTIVE_HULL_TO_FROZEN165_INPUT_LINE_JOIN',
        'utc':datetime.now(timezone.utc).isoformat(),'program':ref(Path(__file__)),
        'input_manifest':ref(input_path),'verified_sections':ref(checked_path),'section_candidates':ref(sections_path),
        'hull_data':ref(data_path),'proof':ref(proof),
        'counts':[{'branch':b,'unconditionally_excluded':yes,'hulls':n} for (b,yes),n in sorted(branch_counts.items())],
        'rows':rows,'proper_image_remaining':proper_remaining,
        'actual_equal_order_remaining':[r for r in rows if r['branch']=='actual151' and r['hull_index'] not in positive],
        'file_bindings':list(bindings.values()),
        'scope':'An unconditional rational cup obstruction for the exact109 supplied fullrow sections. No original input, flag, engine or finite receipt was changed. The other3 proper and53 equal-order hulls remain open here; this is not a finite collage completion.'}
OUT.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(ref(OUT)));print(json.dumps(result['counts']),flush=True)
