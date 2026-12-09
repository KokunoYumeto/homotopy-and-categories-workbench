#!/usr/bin/env python3
"""Independently check literal F(P,Q,R) homology for every recorded prune.

This imports no source-enumeration, graph-pruning or category-homology code.
Components are reconstructed by graph breadth-first search, all products
are written literally, every typed triple is checked, and the entire
normalized finite nerve is formed through degree four. Boundary ranks use
exact binary column elimination and every boundary-square equation is
checked. A receipt certifies every supplied record, not enumeration scope.
"""
from __future__ import annotations
from collections import Counter,deque
from pathlib import Path
import argparse,gzip,hashlib,json,time

PAIRS=[(i,j) for i in range(5) for j in range(i+1,5)]
def require(test,message):
 if not test:raise ValueError(message)

def components(vertices,edges):
 graph=[[] for _ in range(vertices)]
 for u,v in edges:
  require(0<=u<vertices and 0<=v<vertices,'graph vertex range')
  graph[u].append(v);graph[v].append(u)
 labels=[-1]*vertices;count=0
 for start in range(vertices):
  if labels[start]>=0:continue
  labels[start]=count;q=deque([start])
  while q:
   v=q.popleft()
   for w in graph[v]:
    if labels[w]<0:labels[w]=count;q.append(w)
  count+=1
 return labels,count

def rank(columns,rows):
 basis=[0]*rows;r=0
 for column in columns:
  require(column.bit_length()<=rows,'boundary row range')
  while column:
   j=column.bit_length()-1
   if basis[j]:column^=basis[j]
   else:basis[j]=column;r+=1;break
 return r

def construct_and_check(record):
 profile=record['profile'];p=record['p'];q=record['q'];r=record['r']
 require(len(profile)==10 and all(type(x) is int and x>0 for x in profile),'full linear profile')
 A,U,_,_,B,V,_,C,W,D=profile
 for data,size,bound,name in [(p,A*B,U,'P'),(q,B*C,V,'Q'),(r,C*D,W,'R')]:
  require(len(data)==size and all(type(x) is int and 0<=x<bound for x in data),name+' shape/range')
 X,nX=components(A*V+U*C,((a*V+q[b*C+c],A*V+p[a*B+b]*C+c) for a in range(A) for b in range(B) for c in range(C)))
 Y,nY=components(B*W+V*D,((b*W+r[c*D+d],B*W+q[b*C+c]*D+d) for b in range(B) for c in range(C) for d in range(D)))
 shape=[A,U,nX,1,B,V,nY,C,W,D]
 source=list(range(5));target=list(range(5));hom={};local={}
 for (i,j),count in zip(PAIRS,shape):
  hom[i,j]=[]
  for k in range(count):
   a=len(source);source.append(i);target.append(j);hom[i,j].append(a);local[a]=k
 n=len(source);T=[[-1]*n for _ in range(n)]
 for a in range(n):T[source[a]][a]=a;T[a][target[a]]=a
 for i in range(5):
  for j in range(i+1,5):
   for k in range(j+1,5):
    for a in hom[i,j]:
     for b in hom[j,k]:
      x,y=local[a],local[b]
      if (i,j,k)==(0,1,2):z=p[x*B+y]
      elif (i,j,k)==(1,2,3):z=q[x*C+y]
      elif (i,j,k)==(2,3,4):z=r[x*D+y]
      elif (i,j,k)==(0,1,3):z=X[x*V+y]
      elif (i,j,k)==(0,2,3):z=X[A*V+x*C+y]
      elif (i,j,k)==(1,2,4):z=Y[x*W+y]
      elif (i,j,k)==(1,3,4):z=Y[B*W+x*D+y]
      else:
       require(i==0 and k==4,'unclassified product');z=0
      T[a][b]=hom[i,k][z]
 out_all=[[a for a in range(n) if source[a]==v] for v in range(5)]
 out_nonidentity=[[a for a in range(5,n) if source[a]==v] for v in range(5)]
 for a in range(n):
  require(T[source[a]][a]==a and T[a][target[a]]==a,'identity law')
  for b in range(n):
   c=T[a][b]
   require((c>=0)==(target[a]==source[b]),'typed product domain')
   if c>=0:require(source[c]==source[a] and target[c]==target[b],'typed product output')
 associativity=0
 for a in range(n):
  for b in out_all[target[a]]:
   for c in out_all[target[b]]:
    require(T[T[a][b]][c]==T[a][T[b][c]],'literal associativity');associativity+=1
 chains=[[(v,) for v in range(5)],[(a,) for a in range(5,n)]]
 for degree in range(2,5):
  chains.append([chain+(a,) for chain in chains[-1] for a in out_nonidentity[target[chain[-1]]]])
 index=[{chain:i for i,chain in enumerate(level)} for level in chains]
 boundary=[[]]
 boundary.append([(1<<source[a])^(1<<target[a]) for a in range(5,n)])
 for degree in range(2,5):
  columns=[]
  for chain in chains[degree]:
   column=(1<<index[degree-1][chain[1:]])^(1<<index[degree-1][chain[:-1]])
   for j in range(degree-1):
    composite=T[chain[j]][chain[j+1]]
    require(composite>=5,'nondegenerate inner face')
    face=chain[:j]+(composite,)+chain[j+2:]
    column^=1<<index[degree-1][face]
   columns.append(column)
  boundary.append(columns)
 square_checks=0
 for degree in range(2,5):
  for column in boundary[degree]:
   result=0
   while column:
    bit=column&-column;result^=boundary[degree-1][bit.bit_length()-1];column^=bit
   require(result==0,'boundary squared');square_checks+=1
 f=[len(x) for x in chains]
 ranks=[0]+[rank(boundary[d],f[d-1]) for d in range(1,5)]+[0]
 betti=[f[d]-ranks[d]-ranks[d+1] for d in range(5)]
 require(all(b>=0 for b in betti),'negative Betti number')
 literal={'source':source,'target':target,'chronological_table':T}
 literal_hash=hashlib.sha256(json.dumps(literal,separators=(',',':')).encode()).hexdigest()
 return {'actual_hom_profile':shape,'f_vector':f,'boundary_ranks':ranks[1:5],'betti':betti,'associativity_equations':associativity,'boundary_square_equations':square_checks,'literal_category_sha256':literal_hash}

def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('sources',nargs='+',type=Path)
 parser.add_argument('--out',type=Path,required=True)
 parser.add_argument('--expected-arrows',type=int)
 parser.add_argument('--records',type=Path,help='Optional gzip TSV of every independently checked record')
 args=parser.parse_args();started=time.monotonic()
 total=0;reasons=Counter();profiles=Counter();eq=Counter();inputs=[];rolling=hashlib.sha256()
 detailed=gzip.open(args.records,'wt') if args.records else None
 if detailed:detailed.write('source_index\tline\tf_vector\tboundary_ranks\tbetti\tliteral_sha256\treason\n')
 for source_id,path in enumerate(args.sources):
  count=0
  opener=gzip.open if path.suffix=='.gz' else open
  with opener(path,'rt') as f:
   for line_number,line in enumerate(f,1):
    require(line.endswith('\n'),'unterminated record')
    record=json.loads(line);actual=construct_and_check(record)
    if args.expected_arrows is not None:require(5+sum(record['profile'])==args.expected_arrows,'ambient arrow budget')
    require(record['f_vector']==actual['f_vector'],'recorded nerve f-vector')
    b=actual['betti'];require(record['b2']==b[2] and record['b3']==b[3],'recorded Betti numbers')
    require(b[0]==1 and b[1]==0 and b[4]==1,'source top-homology gate')
    reason=record['reason']
    require((b[3]>0 and reason=='H3_positive') or (b[3]==0 and b[2]==0 and reason=='H2_zero'),'pruning predicate or priority')
    for key in ['associativity_equations','boundary_square_equations']:eq[key]+=actual[key]
    reasons[reason]+=1;profiles[tuple(record['profile'])]+=1;count+=1;total+=1
    joined={'source_index':source_id,'line':line_number,'short_record':record,'independent':actual}
    rolling.update(json.dumps(joined,sort_keys=True,separators=(',',':')).encode()+b'\n')
    if detailed:detailed.write(f"{source_id}\t{line_number}\t{actual['f_vector']}\t{actual['boundary_ranks']}\t{b}\t{actual['literal_category_sha256']}\t{reason}\n")
  inputs.append({'path':str(path),'sha256':digest(path),'records':count})
 if detailed:detailed.close()
 result={'status':'PASS_EVERY_RECORDED_UNIVERSAL_SHORT_PRUNE','records':total,'reasons':dict(reasons),'profile_counts':[{'profile':list(p),'records':v} for p,v in sorted(profiles.items())],'equations':dict(eq),'inputs':inputs,'ordered_record_and_literal_comparison_sha256':rolling.hexdigest(),'checker_sha256':digest(Path(__file__)),'seconds':time.monotonic()-started,'scope_note':'Certifies each supplied prune and its exact recorded predicate. Completeness of PQR enumeration is a separate scope obligation.'}
 if args.records:result['per_record_receipt']={'path':str(args.records),'sha256':digest(args.records)}
 args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({'status':result['status'],'records':total,'reasons':dict(reasons),'seconds':result['seconds']}),flush=True)
if __name__=='__main__':main()
