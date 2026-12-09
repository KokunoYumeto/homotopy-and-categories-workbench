#!/usr/bin/env python3
"""Fresh complete no-fixed C2-Rees ideal acts on4--6 states and source inputs.

Producer uses typed core components and all transient-label multisets.
An independent Burnside coefficient count verifies every core stratum;
full state permutations canonicalize literal maps and determine stabilizers.
The old independently labelled4/5-state lists are exact subset controls.
"""
from pathlib import Path
import collections,hashlib,itertools,json,math,time
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_c2');OUT.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def index(i,g,j):return 1+4*i+2*g+j
coords=list(itertools.product(range(2),repeat=3))
def table(b,m=9):
 T=[[0]*m for _ in range(m)]
 for x in range(m):T[0][x]=T[x][0]=x
 for i,g,j in coords:
  for k,h,l in coords:T[index(i,g,j)][index(k,h,l)]=index(i,(g+h+b*j*k)%2,l)
 return T
def templates(b):
 out=[('C',[0,0],[0],[0],[1],[0,0],1)]
 if b==0:
  out += [('G',[0,1],[0,1],[1,0],[0,1],[0,1],2),
          ('T',[0,1,1],[0,1],[1,0],[0,2],[0,1,1],1)]
 out += [('D',[0,1,0,1],[0,1],[1,0],[2,3],[0,1,b,1-b],2)]
 return out

def make_family(b,s):
 perms=list(itertools.permutations(range(s)));powers=[s**i for i in range(s)]
 def key(maps):return tuple(sum(x*p for x,p in zip(f,powers)) for f in maps)
 def canonical(maps):
  best=None;out=None
  for p in perms:
   changed=[]
   for f in maps:
    g=[0]*s
    for x in range(s):g[p[x]]=p[f[x]]
    changed.append(tuple(g))
   k=key(changed)
   if best is None or k<best:best,out=k,tuple(changed)
  return best,out
 typ=templates(b);normals={};strata=[];generated=0
 for multiplicities in itertools.product(*(range(s//len(t[1])+1) for t in typ)):
  size=sum(n*len(t[1]) for n,t in zip(multiplicities,typ));trans=s-size
  if not 0<size<=s:continue
  E=[];A=[];sigma={};section={};U=[];blocks=[];types=[]
  for j,(number,t) in enumerate(zip(multiplicities,typ)):
   name,e,u,h,sec,a,aut=t
   for _ in range(number):
    offset=len(E);E.extend(offset+x for x in e);A.extend(offset+x for x in a)
    vertices=[offset+x for x in u];U.extend(vertices);blocks.append(vertices);types.append(j)
    for x,y,z in zip(u,h,sec):sigma[offset+x]=offset+y;section[offset+x]=offset+z
  labels=list(itertools.product(U,repeat=2));local=set()
  for multiset in itertools.combinations_with_replacement(labels,trans):
   ef=E+[x[0] for x in multiset];af=A+[x[1] for x in multiset]
   hf=[sigma[x] for x in ef];bf=[section[x] for x in ef]
   maps=[]
   for i,g,j in coords:
    f=af if i else ef;h=hf if g else ef;q=bf if j else ef
    maps.append(tuple(q[h[f[x]]] for x in range(s)))
   k,R=canonical(maps);generated+=1;local.add(k)
   if k in normals:assert normals[k][1]==multiplicities,'different core strata collided'
   else:normals[k]=(R,multiplicities)
  # Independent orbit count on U^2: typed core permutations and internal flips.
  groups=[[i for i,t in enumerate(types) if t==j] for j in range(len(typ))]
  fixed_sum=group_order=0
  label_index={z:i for i,z in enumerate(labels)}
  for block_permutations in itertools.product(*(itertools.permutations(g) for g in groups)):
   block_map={}
   for old,new in zip(groups,block_permutations):block_map.update(zip(old,new))
   for shifts in itertools.product(*(range(typ[t][-1]) for t in types)):
    up={}
    for i,vertices in enumerate(blocks):
     dest=blocks[block_map[i]]
     for j,u in enumerate(vertices):up[u]=dest[(j+shifts[i])%len(dest)]
    act=[label_index[up[x],up[y]] for x,y in labels];seen=set();lengths=[]
    for start in range(len(labels)):
     if start in seen:continue
     at=start;length=0
     while at not in seen:seen.add(at);at=act[at];length+=1
     lengths.append(length)
    coefficient=[1]+[0]*trans
    for length in lengths:
     for degree in range(length,trans+1):coefficient[degree]+=coefficient[degree-length]
    fixed_sum+=coefficient[trans];group_order+=1
  assert fixed_sum%group_order==0
  count=fixed_sum//group_order;assert count==len(local),(b,s,multiplicities,count,len(local))
  strata.append({'core_types':[t[0] for t in typ],'multiplicities':multiplicities,
   'core_states':size,'transient_states':trans,'normal_forms':len(local),
   'independent_Burnside_count':count,'core_automorphism_group_order':group_order})
 T=table(b);records=[];equations=0
 for k,(R,multiplicities) in sorted(normals.items()):
  assert not any(all(f[x]==x for f in R) for x in range(s))
  full=[tuple(range(s))]+list(R)
  for a in range(9):
   for c in range(9):
    for x in range(s):assert full[c][full[a][x]]==full[T[a][c]][x];equations+=1
  aut=sum(all(f[p[x]]==p[f[x]] for f in R for x in range(s)) for p in perms)
  assert aut>0 and math.factorial(s)%aut==0
  records.append({'index':len(records),'maps':full,'automorphisms':aut,
   'labelled_orbit_size':math.factorial(s)//aut,'core_multiplicities':multiplicities})
 assert len(records)==sum(z['independent_Burnside_count'] for z in strata)
 control=None
 if s<=5:
  oldpath=Path(f'/tmp/FINMON_CP2_positive_nine/c2_rees_{b}_s{s}.json')
  old=json.loads(oldpath.read_text());selected=[]
  for z in old['normal_forms']:
   R=z['maps'][1:]
   if any(all(f[x]==x for f in R) for x in range(s)):continue
   selected.append((z['index'],key(R)))
  assert {k for _,k in selected}==set(normals)
  lookup={key(z['maps'][1:]):z['index'] for z in records}
  control={'status':'PASS_EXACT_OLD_NO_FIXED_LITERAL_SUBSET','old_input':info(oldpath),
   'old_to_new_indices':[[i,lookup[k]] for i,k in selected]}
 stem=OUT/f'ideal_b{b}_s{s}';tsv=Path(str(stem)+'.rights.tsv')
 tsv.write_text(''.join(' '.join(str(x) for f in z['maps'][1:] for x in f)+'\n' for z in records))
 payload={'sandwich_bit':b,'states':s,'ideal_table_with_identity':T,'normal_forms':records}
 Path(str(stem)+'.json').write_text(json.dumps(payload,separators=(',',':'))+'\n')
 receipt={'status':'PASS_COMPLETE_NO_FIXED_C2_IDEAL_ACTS','sandwich_bit':b,'states':s,
  'normal_forms':len(records),'literal_action_equations':equations,
  'labelled_no_fixed_right_actions':sum(z['labelled_orbit_size'] for z in records),
  'generated_transient_multisets':generated,'independent_core_strata':strata,
  'old_subset_control':control,'right_input':info(tsv)}
 Path(str(stem)+'.verified.json').write_text(json.dumps(receipt,indent=2)+'\n')
 print(json.dumps({'b':b,'s':s,'normal_forms':len(records),'literal_equations':equations}),flush=True)
 return receipt

started=time.monotonic();families=[make_family(b,s) for b in [0,1] for s in [4,5,6]]
sources9=[]
for b in [0,1]:
 T=table(b);sources9.append('\t'.join([str(b),'9','2','2',''.join(str(x) for row in T for x in row),'12345678',str(b),'C2_Rees'])+'\n')
(OUT/'sources_9.tsv').write_text(''.join(sources9))
classes_path=ROOT/'monoid/certificates/source10_c2_rees.json'
checked_path=ROOT/'monoid/certificates/source10_c2_rees_verified.json'
classes=json.loads(classes_path.read_text());checked=json.loads(checked_path.read_text())
assert checked['input_sha256']==sha(classes_path)
selected=sorted((z for z in classes['classes'] if z['H2_Q']>0),key=lambda z:(z['sandwich_bit'],z['canonical_table']))
assert len(selected)==14
sources10=[]
for i,z in enumerate(selected):
 b=z['sandwich_bit'];word=z['representative_table'];T=[[int(x) for x in word[10*a:10*(a+1)]] for a in range(10)]
 base=table(b)
 for a in range(9):
  for c in range(9):assert T[a][c]==base[a][c]
 assert all(T[T[a][c]][d]==T[a][T[c][d]] for a,c,d in itertools.product(range(10),repeat=3))
 sources10.append('\t'.join([str(i),'10','2','2',word,'12345678',str(b),'C2_Rees'])+'\n')
(OUT/'sources_10.tsv').write_text(''.join(sources10))
receipt={'status':'PASS_COMPLETE_C2_ORIENTED18_ACT_AND_SOURCE_INPUTS',
 'families':families,'source9':info(OUT/'sources_9.tsv'),'source10':info(OUT/'sources_10.tsv'),
 'source10_classification_input':info(classes_path),'source10_independent_check':info(checked_path),
 'source10_representatives':[{'source_index':i,'sandwich_bit':z['sandwich_bit'],'canonical_table':z['canonical_table'],
  'representative_table':z['representative_table']} for i,z in enumerate(selected)],
 'program':info(Path(__file__)),'seconds':time.monotonic()-started,
 'scope_note':'Complete no-global-fixed-state ideal acts only. Order10 needs every compatible extra actor; complete commuting opposite actions remain to be enumerated. No18-arrow exclusion is claimed by these inputs.'}
(OUT/'inputs_complete_verified.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'status':receipt['status'],'families':len(families),'sources9':2,'sources10':14,'seconds':receipt['seconds']}))
