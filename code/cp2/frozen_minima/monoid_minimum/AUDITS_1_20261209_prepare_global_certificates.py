#!/usr/bin/env python3
"""Deterministic packaging of generated finite-search certificates."""
import argparse,json
from pathlib import Path
ROOT=Path(__file__).parent
P='AUDITS_1_20261209_'

def jsonl(name):return [json.loads(s)for s in (ROOT/(P+name)).read_text().splitlines()]
def line(i,z):return ' '.join(map(str,[i,z['ambient_index'],len(z['nonideal_indices'])]+z['nonideal_indices']))

def prepare(stage):
 candidates=jsonl('pair_census_candidates.jsonl');ambient_results=jsonl('ambient_square_result.jsonl')
 exact={z['ambient_index']for z in ambient_results if z['square_exact']}
 if stage=='square_inputs':
  all_lines=[line(i,z)for i,z in enumerate(candidates)];remaining=[line(i,z)for i,z in enumerate(candidates)if z['ambient_index']not in exact]
  for name,lines in [('pair_all_candidates_input.txt',all_lines),('pair_square_census_input.txt',remaining)]:
   (ROOT/(P+name)).write_text(str(len(lines))+'\n'+'\n'.join(lines)+'\n')
  return {'all_candidates':len(all_lines),'remaining':len(remaining)}
 amb=json.loads((ROOT/(P+'mod3_ambient_pairs_result.json')).read_text())['ambients'];maps=json.loads((ROOT/(P+'pair_census_maps.json')).read_text())
 lines=[]
 for z in ambient_results:
  if z['square_exact']:
   n=len(maps[z['ambient_index']]['extra_labels']);digits=''.join(map(str,z['primitive']));assert len(digits)==n*(amb[z['ambient_index']]['p']-1)*(amb[z['ambient_index']]['q']-1)
   lines.append(' '.join(map(str,[-1-z['ambient_index'],z['ambient_index'],n]+list(range(n))))+' '+digits)
 seen=set();survivors=[]
 for z in jsonl('pair_square_census_result.jsonl'):
  i=z['candidate_index'];assert i not in seen;seen.add(i);c=candidates[i]
  assert z['ambient_index']==c['ambient_index']and z['size']==c['size']and z['ambient_index']not in exact
  if z['square_exact']:lines.append(line(i,c)+' '+z['primitive'])
  else:survivors.append(z)
 assert seen=={i for i,c in enumerate(candidates)if c['ambient_index']not in exact}
 (ROOT/(P+'square_primitive_certificates.txt')).write_text(str(len(lines))+'\n'+'\n'.join(lines)+'\n')
 (ROOT/(P+'pair_square_survivors.json')).write_text(json.dumps(survivors,indent=2)+'\n')
 return {'individual_cases':len(seen),'primitives':len(lines),'survivors':len(survivors)}

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['square_inputs','primitive_input']);args=parser.parse_args();print(json.dumps(prepare(args.stage)),flush=True)
