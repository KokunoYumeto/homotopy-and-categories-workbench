"""Join every v9 profile, structural gate, normalized table, and independent certificate."""
import argparse,gzip,hashlib,json
from pathlib import Path
from profile_gates import profiles,flags as old_flags
def flags(h):
 out=old_flags(h)
 out["long_composite_skip"]=h[2]==1 or h[6]==1
 out["binary_act_skip"]=all(h[j]<=2 for j in (0,1,2,3)) or all(h[j]<=2 for j in (3,6,8,9))
 return out
def sha(path,compressed=False):
 h=hashlib.sha256()
 with (gzip.open(path,'rb') if compressed else path.open('rb')) as f:
  while b:=f.read(1048576):h.update(b)
 return h.hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('stem');p.add_argument('n',type=int);a=p.parse_args();stem=Path(a.stem)
 def file(ext):return Path(str(stem)+'.'+ext)
 s=json.loads(file('summary.json').read_text());assert s['status']=='COMPLETE' and s['arrows']==a.n
 expected=profiles(a.n);actual=[json.loads(x) for x in file('profiles.jsonl').read_text().splitlines()]
 assert len(expected)==len(actual)==s['profiles'] and {tuple(r['profile']) for r in actual}==set(expected)
 for r in actual:
  h=tuple(r['profile']);assert r['f_vector']==expected[h]
  for k,v in flags(h).items():assert r[k]==v
  if any(flags(h).values()):assert all(r[k]==0 for k in ('nodes','tables','h1pass','h2pass','retained','top_pruned_branches','cup_pruned_branches','adjacent_orbit_pruned_branches'))
 for k,v in {'adjacent_orbit_pruned_branches':'adjacent_orbit_pruned_branches','nodes':'nodes','tables':'normalized_associative_tables','h1pass':'h1pass','h2pass':'h2pass','retained':'retained','top_pruned_branches':'top_pruned_branches','cup_pruned_branches':'cup_pruned_branches','binary_act_skip':'binary_act_profiles','four_double_skip':'four_double_profiles','short_composite_skip':'short_composite_profiles','long_composite_skip':'long_composite_profiles','two_double_graph_skip':'two_double_graph_profiles'}.items():assert sum(r[k] for r in actual)==s[v]
 remaining={h for h in expected if not any(flags(h).values())}
 out={'search_coverage':'Every category represented up to hom-set relabelling, by output_label_normalization.md; counts are normalized tables, not isomorphism classes; successive adjacent-map prefix stabilizers are justified in adjacent_prefix_normalization.md; longest-arrow-collapse gate requires both h03 and h14 >= 2.','status':'PASS','arrows':a.n,'all_euler_profiles':len(expected),'profiles_after_theorems':len(remaining),'search_summary':s,'profile_sha256':sha(file('profiles.jsonl')),'table_sha256':sha(file('tables.jsonl.gz'),True),'table_gzip_sha256':sha(file('tables.jsonl.gz'))}
 if s['retained']:
  producer=json.loads(file('cpp_certify_summary.json').read_text());checker=json.loads(file('cpp_verify_summary.json').read_text());join=json.loads(file('stream_join.json').read_text())
  assert producer['status']=='COMPLETE' and checker['status']==join['status']=='PASS'
  assert producer['records']==checker['records']==join['records']==s['retained']
  assert producer['square_zero']==checker['square_zero']==s['retained'] and producer['unexcluded']==checker['unexcluded_records']==0
  for k in ('associativity_equations','cocycle_equations','primitive_equations'):assert producer[k]==checker[k]
  assert {tuple(r['profile']):r['records'] for r in join['profile_records']}=={tuple(r['profile']):r['retained'] for r in actual if r['retained']}
  assert join['tables_sha256']==out['table_sha256'] and join['certificate_sha256']==sha(file('certificates.tsv.gz'),True)
  out.update(certificate_sha256=join['certificate_sha256'],certificate_gzip_sha256=sha(file('certificates.tsv.gz')),verified_square_zero=checker['square_zero'],checker=checker)
 else:
  assert out['table_sha256']==hashlib.sha256(b'').hexdigest()
  adjacent=stem.parent/('five_'+str(a.n)+'.adjacent_map_check.json')
  if adjacent.exists():
   c=json.loads(adjacent.read_text());assert c['status']=='COMPLETE' and c['rank_one_maps']==0 and c['profile_count']==len(remaining)
   assert {tuple(r['profile']) for r in c['profiles']}==remaining
   for r in c['profiles']:
    h=r['profile'];allmaps=h[1]**(h[0]*h[4])*h[5]**(h[4]*h[7])*h[8]**(h[7]*h[9]);assert r['all_adjacent_maps']==allmaps
    assert r['H4_histogram'].get('1',0)==0 and sum(r['H4_histogram'].values())+r['explicit_zero_product']==allmaps
   for k in ('all_adjacent_maps','explicit_zero_product'):assert sum(r[k] for r in c['profiles'])==c[k]
   out.update(independent_adjacent_check=c,independent_adjacent_sha256=sha(adjacent))
 file('scope.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
