#!/usr/bin/env python3
"""Complete full source9/10 acts extending each proved no-fixed ideal act.

At order10 every S^S possible extra transformation is scanned. State orbits
are then canonicalized under the complete automorphism group of the ideal
act. No opposite action or homology condition is used in this input stage.
"""
from pathlib import Path
import hashlib,itertools,json,math,time
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_c2')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def compose(a,b):return tuple(a[x] for x in b)
initial=json.loads((OUT/'inputs_complete_verified.json').read_text())
assert initial['status']=='PASS_COMPLETE_C2_ORIENTED18_ACT_AND_SOURCE_INPUTS'
families=[];started=time.monotonic()
for m in [9,10]:
 source_input=OUT/f'sources_{m}.tsv';assert sha(source_input)==initial[f'source{m}']['sha256']
 for line in source_input.read_text().splitlines():
  z=line.split('\t');sid=int(z[0]);b=int(z[6]);word=z[4]
  T=[[int(x) for x in word[m*a:m*(a+1)]] for a in range(m)]
  source_word=OUT/f'source_m{m}_i{sid}.table.tsv';source_word.write_text(word+'\n')
  for s in ([4,5,6] if m==9 else [4,5]):
   old_path=OUT/f'ideal_b{b}_s{s}.json';base=json.loads(old_path.read_text())
   perms=list(itertools.permutations(range(s)));powers=[s**i for i in range(s)]
   encode=lambda f:sum(x*p for x,p in zip(f,powers))
   def rename(f,p):
    g=[0]*s
    for x in range(s):g[p[x]]=p[f[x]]
    return tuple(g)
   records=[];scopes=[];raw_total=0
   for rec in base['normal_forms']:
    R=[tuple(f) for f in rec['maps']]
    aut=[p for p in perms if all(compose(f,p)==compose(p,f) for f in R)]
    assert len(aut)==rec['automorphisms'];raw=0;orbits=0;weight=0
    options=[None] if m==9 else itertools.product(range(s),repeat=s)
    for A in options:
     if m==10:
      if any(compose(A,R[k])!=R[T[k][9]] or compose(R[k],A)!=R[T[9][k]] for k in range(1,9)):continue
      target=A if T[9][9]==9 else R[T[9][9]]
      if compose(A,A)!=target:continue
     raw+=1
     if m==10 and any(encode(rename(A,p))<encode(A) for p in aut):continue
     full=R if m==9 else R+[A]
     stabilizer=len(aut) if m==9 else sum(compose(A,p)==compose(p,A) for p in aut)
     assert stabilizer>0 and len(aut)%stabilizer==0
     weight+=len(aut)//stabilizer;orbits+=1
     assert all(compose(full[c],full[a])==full[T[a][c]] for a in range(m) for c in range(m))
     records.append({'ideal_index':rec['index'],'maps':full,'automorphisms':stabilizer,
      'ideal_automorphisms':len(aut),'extra_actor_orbit_weight':len(aut)//stabilizer})
    assert raw==weight
    raw_total+=raw;scopes.append({'ideal_index':rec['index'],'raw_extra_actors':raw,
     'state_orbits':orbits,'orbit_weight_sum':weight,'ideal_automorphisms':len(aut)})
   records.sort(key=lambda r:tuple(encode(f) for f in r['maps'][1:]))
   assert len({tuple(tuple(f) for f in r['maps']) for r in records})==len(records)
   for i,r in enumerate(records):r['index']=i
   stem=OUT/f'full_m{m}_i{sid}_s{s}';p=Path(str(stem)+'.rights.tsv')
   p.write_text(''.join(' '.join(str(x) for f in r['maps'][1:] for x in f)+'\n' for r in records))
   data={'order':m,'source_index':sid,'sandwich_bit':b,'states':s,'table':T,
    'normal_forms':records,'ideal_scopes':scopes}
   q=Path(str(stem)+'.json');q.write_text(json.dumps(data,separators=(',',':'))+'\n')
   receipt={'status':'PRODUCED_COMPLETE_SOURCE_ACT_EXTENSIONS','order':m,'source_index':sid,
    'sandwich_bit':b,'states':s,'raw_extra_actors_over_ideal_forms':raw_total,
    'state_isomorphism_classes':len(records),'source_word':info(source_word),
    'ideal_input':info(old_path),'right_input':info(p),'records':info(q)}
   Path(str(stem)+'.produced.json').write_text(json.dumps(receipt,indent=2)+'\n')
   families.append(receipt)
   print(json.dumps({k:receipt[k] for k in ['order','source_index','states','state_isomorphism_classes']}),flush=True)
result={'status':'PRODUCED_ALL_C2_FULL_SOURCE_ACT_INPUTS','families':families,
 'upstream':info(OUT/'inputs_complete_verified.json'),'program':info(Path(__file__)),
 'seconds':time.monotonic()-started,'scope_note':'Independent reverse-method extension checker still required. No finite biset exclusion follows from these act inputs.'}
(OUT/'full_source_acts_produced.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'families':len(families),'seconds':result['seconds']}))
