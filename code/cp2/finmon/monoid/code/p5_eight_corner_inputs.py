#!/usr/bin/env python3
"""Derive the complete order-eight two-sided-minimal-band target catalog.
This includes every table, including zero-H2 ones, from the separately
complete 2x2,2x3,3x2 Rees-coordinate catalogs.
"""
from pathlib import Path
from itertools import product
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/tmp/FINMON_CP2_p5_seventeen');OUT.mkdir(exist_ok=True)
rows=[];sources=[]
for r,c,count in [(2,2,1181),(2,3,12),(3,2,12)]:
 p=ROOT/f'outputs/positive_corners/r{r}_c{c}_n8.all.tsv';lines=p.read_text().splitlines();assert len(lines)==count
 sources.append({'path':str(p.relative_to(ROOT)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'count':count})
 for line in lines:
  z=line.split('\t');assert z[:3]==['8',str(r),str(c)];word=z[-1];assert len(word)==64
  T=[[int(x) for x in word[8*a:8*(a+1)]] for a in range(8)]
  assert all(T[T[a][b]][d]==T[a][T[b][d]] for a,b,d in product(range(8),repeat=3))
  assert T[0]==list(range(8)) and [q[0] for q in T]==list(range(8))
  K=set(range(8))
  for x in range(8):K&={T[T[a][x]][b] for a,b in product(range(8),repeat=2)}
  R={tuple(sorted({T[x][y] for y in range(8)})) for x in K};C={tuple(sorted({T[y][x] for y in range(8)})) for x in K}
  assert (len(R),len(C),len(K))==(r,c,r*c)
  rows.append(word)
assert len(rows)==len(set(rows))==1205
p=OUT/'all_two_sided_band_monoids_8.tsv';p.write_text('table\tstructural_scope\n'+''.join(w+'\ttwo_sided_band\n' for w in rows))
receipt={'status':'PASS','scope':'All order-eight monoids with at least two minimal rows and two minimal columns, including zero-H2 tables','count':len(rows),'input_complete_catalogs':sources,'output_sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
(OUT/'all_two_sided_band_monoids_8_verified.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
