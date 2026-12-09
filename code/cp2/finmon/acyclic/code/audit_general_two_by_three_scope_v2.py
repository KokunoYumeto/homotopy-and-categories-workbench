#!/usr/bin/env python3
"""Separate literal quotient and induced-H2 checker for all2x3 sources."""
from pathlib import Path
from fractions import Fraction
from collections import Counter
import datetime
import hashlib
import gzip
import json

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'acyclic/outputs/general_two_by_three_scope_independent_review.json'
assert not OUT.exists()
def info(p):
    p=Path(p);return {'path':str(p),'bytes':p.stat().st_size,
                      'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def bind(b):assert info(b['path'])==b
def rank(columns,dim):
    basis={}
    for column in columns:
        v=list(map(Fraction,column))
        for i in range(dim):
            if not v[i]:continue
            if i in basis:
                d=v[i];v=[a-d*b for a,b in zip(v,basis[i])]
            else:
                d=v[i];basis[i]=[a/d for a in v];break
    return len(basis)
def act_data(T,K,c):
    n=len(T);rows=[];cols=[];relations=[]
    for a in range(n):
        row=[K.index(T[a][K[c*i]])//c for i in range(2)]
        col=[K.index(T[K[j]][a])%c for j in range(c)]
        for i in range(2):
            for j in range(c):
                assert T[a][K[c*i+j]]==K[c*row[i]+j]
                assert T[K[c*i+j]][a]==K[c*i+col[j]]
        rows.append(row);cols.append(col)
        slope=row[1]-row[0]
        for j in range(1,c):relations.append([int(col[j]==i)-int(col[0]==i)-slope*int(j==i)for i in range(1,c)])
    return rows,cols,relations
def canonical(c,swap):
    n=2*c+1+int(swap);T=[[None]*n for _ in range(n)]
    for a in range(n):T[a][0]=T[0][a]=a
    for i in range(2):
        for j in range(c):
            for u in range(2):
                for v in range(c):T[1+c*i+j][1+c*u+v]=1+c*i+v
    if swap:
        g=n-1;T[g][g]=0
        col=[1,0]if c==2 else[0,2,1]
        for i in range(2):
            for j in range(c):
                T[g][1+c*i+j]=1+c*(1-i)+j
                T[1+c*i+j][g]=1+c*i+col[j]
    return T

scope_path=ROOT/'converse/scope18/general_two_by_three_source_scope.json'
scope=json.loads(scope_path.read_text())
assert scope['status']=='PASS_FULL_LITERAL_TWO_BY_THREE_ACTOR_QUOTIENT_SOURCE_SCOPE'
for key in ['source','proof','generic_quotient_dependency','eight_target_dependency','eight_target_literal','previous_scope','full_witnesses']:bind(scope[key])
prior=json.loads(Path(scope['previous_scope']['path']).read_text())
old_by_n={x['order']:x for x in prior['orders']}
raw=hashlib.sha256();count=products=assoc=total_rows=0;orders=[]
with gzip.open(scope['full_witnesses']['path'],'rb')as stream:
    for order in scope['orders']:
        n=order['order'];bind(order['source_catalog']);old=old_by_n[n]
        assert old['source_catalog']==order['source_catalog']
        indices=[];new=[];hist=Counter();read=0
        for sid,line in enumerate(Path(order['source_catalog']['path']).read_text().splitlines()):
            fields=line.split('\t');assert int(fields[0])==sid and int(fields[1])==n
            r,c=map(int,fields[2:4]);read+=1
            if(r,c)!=(2,3):continue
            encoded=stream.readline();assert encoded.endswith(b'\n');raw.update(encoded);record=json.loads(encoded)
            assert record['order']==n and record['source_index']==sid
            word=[int(a,36)for a in fields[4]];assert len(word)==n*n and all(0<=a<n for a in word)
            T=[word[i*n:(i+1)*n]for i in range(n)];K=[int(a,36)for a in fields[5]]
            assert record['literal_table_sha256']==hashlib.sha256(bytes(word)).hexdigest()
            assert record['band']==K and len(K)==len(set(K))==6 and 0 not in K
            assert all(T[0][a]==T[a][0]==a for a in range(n))
            for z in range(n-1,-1,-1):
                for y in range(n-1,-1,-1):
                    for x in range(n-1,-1,-1):assert T[x][T[y][z]]==T[T[x][y]][z]
            for a in K:
                for b in K:assert T[a][b]==K[3*(K.index(a)//3)+K.index(b)%3]
            assert all(T[a][k]in K and T[k][a]in K for k in K for a in range(n))
            for a in range(n):assert set(K)<={T[x][T[a][y]]for x in range(n)for y in range(n)}
            row,col,rel=act_data(T,K,3)
            assert record['row_actors']==row and record['column_actors']==col
            chi=[a[1]-a[0]for a in row]
            assert record['row_character']==chi and record['balanced_relations']==rel
            d=2-rank(rel,2);assert d==record['H2_dimension']and d in[1,2]
            H=record['target_table'];q=len(H);assert q in[5,6,7,8]
            c2=2 if q<=6 else 3;swap=q%2==0
            assert H==canonical(c2,swap)
            rho=record['actual_monoid_quotient'];assert len(rho)==n and set(rho)==set(range(q))and rho[0]==0
            for a in range(n):
                for b in range(n):assert rho[T[a][b]]==H[rho[a]][rho[b]]
            pi=[(rho[k]-1)%c2 for k in K[:3]]
            assert record['column_partition']==pi and set(pi)==set(range(c2))
            for i in range(2):
                for j in range(3):assert rho[K[3*i+j]]==1+c2*i+pi[j]
            e=K[0];left=sorted({T[a][e]for a in range(n)})
            target_left=sorted({H[a][rho[e]]for a in range(q)})
            assert left==record['minimal_left_ideal']and target_left==record['target_minimal_left_ideal']
            assert len(left)==len(target_left)==2 and sorted(rho[a]for a in left)==target_left
            _,_,target_rel=act_data(H,list(range(1,2*c2+1)),c2)
            P=[[int(pi[j]==i)-int(pi[0]==i)for j in[1,2]]for i in range(1,c2)]
            def apply(v):return[sum(a*b for a,b in zip(row,v))for row in P]
            trank=rank(target_rel,c2-1)
            assert c2-1-trank==d
            assert rank(target_rel+[apply(v)for v in rel],c2-1)==trank
            image=[apply([1,0]),apply([0,1])]
            assert rank(target_rel+image,c2-1)-trank==d
            values=record['column_values']
            if d==2:assert values is None and pi==[0,1,2]
            else:
                assert len(values)==3 and values[0]==0 and len(set(values))>=2
                for a in range(n):
                    for j in range(3):assert values[col[a][j]]==chi[a]*values[j]+values[col[a][0]]
                assert all(v[0]*values[1]+v[1]*values[2]==0 for v in rel)
            name={5:'P5',6:'P6 simultaneous swap',7:'P7 two-by-three band',8:'P8 source500 reflection'}[q]
            assert record['target_name']==name
            isnew=sid in old['baseline_remaining_indices']
            assert record['retained_in_frozen_refined_scope']==isnew
            indices.append(sid);hist[name]+=1
            if isnew:new.append(sid)
            count+=1;products+=n*n;assoc+=n**3
        assert read==order['full_source_rows']==old['source_rows']
        assert indices==order['qualifying_source_indices']and len(indices)==order['total_qualifying']
        assert new==order['new_after_refined_indices']and len(new)==order['new_after_refined']
        assert dict(hist)==order['target_histogram'];total_rows+=read
        orders.append({'order':n,'rows':read,'qualifying':len(indices),'new':len(new),'targets':dict(hist)})
    assert stream.read()==b''
assert raw.hexdigest()==scope['uncompressed_witness_sha256']
assert products==scope['literal_products']==scope['quotient_product_equations']
assert assoc==scope['associativity_equations']
result={'status':'PASS_INDEPENDENT_FULL_TWO_BY_THREE_QUOTIENT_SCOPE_AND_ALL_INDUCED_H2_MAPS',
    'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checker':info(Path(__file__)),
    'scope':info(scope_path),'proof_review':info(ROOT/'acyclic/outputs/two_by_three_general_hostile_review.json'),
    'witness_stream':scope['full_witnesses'],'uncompressed_witness_sha256':raw.hexdigest(),
    'prior_scope':scope['previous_scope'],'full_source_rows':total_rows,'records':count,
    'literal_products':products,'associativity_equations':assoc,'quotient_products':products,
    'orders':orders,
    'method':'No producer imports. Rebuilt all literal actors and balanced relation matrices; computed each induced quotient H2 rank directly rather than assuming the chosen value normalization. Every actual monoid quotient and minimal-left-ideal bijection is checked.'}
OUT.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'receipt':info(OUT),'orders':orders},indent=2))
