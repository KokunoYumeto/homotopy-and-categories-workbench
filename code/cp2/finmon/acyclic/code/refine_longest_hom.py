"""Split longest composites to remove independent zero-square H2 classes.
A construction tool only. Every proposed category is rebuilt and checked.
"""
import collections,copy
from certify_five import build,basis,reduce,transpose

def refine(data):
 arrows,T,ch,ix,bd,checks=build(data['table']);ranks={d:len(basis(bd[d])) for d in bd};betti=[len(ch[d])-ranks.get(d,0)-ranks.get(d+1,0) for d in range(5)]
 if betti[1]!=0 or betti[3]!=0 or betti[4]!=1 or betti[2]<=1:return None
 pairs=[w for w in ch[2] if arrows[w[0]][0]==0 and arrows[w[1]][1]==4];par={p:p for p in pairs}
 def find(p):
  while par[p]!=p:par[p]=par[par[p]];p=par[p]
  return p
 def join(x,y):
  x,y=find(x),find(y)
  if x!=y:par[max(x,y)]=min(x,y)
 for a,b,c in ch[3]:
  if arrows[a][0]==0 and arrows[c][1]==4:join((T[a,b],c),(a,T[b,c]))
 groups=collections.defaultdict(list)
 for p in pairs:groups[find(p)].append(p)
 classes=list(groups.values());span=basis(transpose(bd[2],len(ch[1])));selected=[]
 for block in classes:
  v=sum(1<<ix[2][p] for p in block);z=reduce(v,span)
  if z:span[z.bit_length()-1]=z;selected.append(block)
  if len(selected)==betti[2]-1:break
 if len(selected)!=betti[2]-1:return None
 h=list(data['table']['profile']);last=4+sum(h[:4]);k=len(selected);rename=[a+(k if a>last else 0) for a in range(len(arrows))];pair_new={p:last+1+j for j,block in enumerate(selected) for p in block};h[3]+=k
 products=[pair_new.get((a,b),rename[T[a,b]]) for a,b in ch[2]];table={'profile':h,'products':products};newarrows,newT,newch,newix,newbd,newchecks=build(table);newr={d:len(basis(newbd[d])) for d in newbd};newbetti=[len(newch[d])-newr.get(d,0)-newr.get(d+1,0) for d in range(5)];assert newbetti==[1,0,1,0,1],newbetti
 labels=data['monoid_labels'];newlabels=labels[:last+1]+[labels[T[block[0]]] for block in selected]+labels[last+1:];out=copy.deepcopy(data);out.update(table=table,monoid_labels=newlabels,betti_mod2=newbetti,f_vector=[len(newch[d]) for d in range(5)],associativity_checks=newchecks,arrows=len(newarrows),longest_refinement={'original_profile':data['table']['profile'],'original_betti':betti,'components':classes,'split_components':selected,'old_arrow_embedding':rename})
 return out
