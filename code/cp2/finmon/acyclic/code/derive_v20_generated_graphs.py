#!/usr/bin/env python3
"""Freeze only generated-subcategory connectivity gates after the V19 winners."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];OWN=ROOT/'acyclic'
WORK=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v20')
PARENT=OWN/'code/search_five_v19.cpp';DEST=OWN/'code/search_five_v20.cpp'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def info(p):return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
assert sha(PARENT)=='cafccfe39b9fb4cf032e4360ca9649308ab6032d3065c6beacab4474baef684e'
source=PARENT.read_text();changes=[]
def replace(before,after):
 global source
 assert source.count(before)==1,(before,source.count(before))
 source=source.replace(before,after);changes.append({'before':before,'after':after})
replace('// V19: every short two-cycle explicitly filled by known consecutive three-boundaries.',
        '// V20: connected generated long-product graphs with a fixed complete-map base.\n// V19: every short two-cycle explicitly filled by known consecutive three-boundaries.')
replace('partial_restriction03=0,partial_restriction14=0;',
        'partial_restriction03=0,partial_restriction14=0,partial_generated03=0,partial_generated14=0;')
fragment=OWN/'code/generated_graph_producer_fragment.cpp'
marker='// Exact finite cochain calculation for the universal category only.'
replace(marker,fragment.read_text()+'\n'+marker)
replace('  if(short_restriction(comp,h))return;',
        '  if(short_restriction(comp,h))return;\n  if(generated_long_graph(comp,h))return;')
replace('array<unsigned long long,19>{nodes,tables,h1pass,h2pass,retained,top_pruned,cup_pruned,adjacent_orbit_pruned,universal_h3,universal_h2,universal_square,partial03,partial14,partial_tree03,partial_tree14,partial_forest03,partial_forest14,partial_restriction03,partial_restriction14}',
        'array<unsigned long long,21>{nodes,tables,h1pass,h2pass,retained,top_pruned,cup_pruned,adjacent_orbit_pruned,universal_h3,universal_h2,universal_square,partial03,partial14,partial_tree03,partial_tree14,partial_forest03,partial_forest14,partial_restriction03,partial_restriction14,partial_generated03,partial_generated14}')
replace(r'<<partial_restriction14-before[18]<<",\"partial_raw_short_completions\":\""',
        r'<<partial_restriction14-before[18]<<",\"generated_long03_pruned\":"<<partial_generated03-before[19]<<",\"generated_long14_pruned\":"<<partial_generated14-before[20]<<",\"partial_raw_short_completions\":\""')
replace(r'<<partial_restriction14<<",\"partial_raw_short_completions\":\""',
        r'<<partial_restriction14<<",\"generated_long03_pruned\":"<<partial_generated03<<",\"generated_long14_pruned\":"<<partial_generated14<<",\"partial_raw_short_completions\":\""')
with DEST.open('x')as f:f.write(source)
old_path=Path('/workspace/library-files/FINMON_CP2_work/acyclic_v19/source_manifest.json');old=json.loads(old_path.read_text())
WORK.mkdir(parents=True,exist_ok=True)
out={'status':'FROZEN_V20_GENERATED_LONG_GRAPH_DERIVATIVE','utc':datetime.now(timezone.utc).isoformat(),
 'source':str(DEST),'source_sha256':sha(DEST),'parent_source':info(PARENT),'parent_source_manifest':info(old_path),
 'derivation_source':info(Path(__file__)),'fragment':info(fragment),
 'proofs':old['proofs']+[info(OWN/'notes/generated_subcategory_graphs.tex')],
 'schema':info(OWN/'notes/generated_graph_schema_v20.md'),'changes':changes,
 'scope':'Only the two new connected generated-graph winners, their record fields and counters are added after all eight V19 winners. No cache, canonicalization, older gate, profile predicate or finite cochain algorithm changes. All fixed raw hom-set labels remain in suffix counts.'}
p=WORK/'source_manifest.json'
with p.open('x')as f:f.write(json.dumps(out,indent=2)+'\n')
print(json.dumps({'source_sha256':sha(DEST),'manifest_sha256':sha(p),'changes':len(changes)}))
