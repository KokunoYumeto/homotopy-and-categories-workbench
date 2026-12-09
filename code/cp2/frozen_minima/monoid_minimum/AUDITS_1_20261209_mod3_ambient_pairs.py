#!/usr/bin/env python3
"""Independent finite-field pairing ambient construction, exploratory phase.

All point sets and transformation pairs are generated from definitions. This
program does not yet certify the required submonoid census or minimum.
"""
import argparse
import itertools
import json
from pathlib import Path
from collections import Counter
import numpy as np

P=3

def rank(a):
    a=np.array(a,dtype=np.int64).copy()%P
    row=0
    for col in range(a.shape[1]):
        pos=next((i for i in range(row,len(a))if a[i,col]),None)
        if pos is None:continue
        a[[row,pos]]=a[[pos,row]]
        a[row]=(a[row]*int(a[row,col]))%P
        for i in range(len(a)):
            if i!=row and a[i,col]:a[i]=(a[i]-a[i,col]*a[row])%P
        row+=1
        if row==len(a):break
    return row


def inverse(a):
    n=len(a); b=np.concatenate([a,np.eye(n,dtype=np.int64)],axis=1)%P
    for col in range(n):
        pos=next(i for i in range(col,n)if b[i,col]);b[[col,pos]]=b[[pos,col]]
        b[col]=(b[col]*int(b[col,col]))%P
        for i in range(n):
            if i!=col and b[i,col]:b[i]=(b[i]-b[i,col]*b[col])%P
    assert np.array_equal(b[:,:n],np.eye(n,dtype=np.int64))
    return b[:,n:]


def point_code(x):
    v=0
    for c in x:v=v*P+int(c)
    return v


def points_from_mask(mask,n):return tuple(i for i in range(n)if mask>>i&1)
def mask_from_points(points):return sum(1<<int(i)for i in points)
def image_mask(mask,perm):return mask_from_points(perm[i]for i in points_from_mask(mask,len(perm)))


def space(r):
    pts=np.array(list(itertools.product(range(P),repeat=r)),dtype=np.int64)
    gl=[np.array(t,dtype=np.int64).reshape(r,r)for t in itertools.product(range(P),repeat=r*r)if rank(np.array(t).reshape(r,r))==r]
    return pts,gl


def affine_perm(pts,T,a):return tuple(point_code(v)for v in (pts@T.T+a)%P)


def fixed_x_sets(p,r,pts,gl):
    if p==r+1:
        X=[tuple([0]*r)]+[tuple(1 if i==j else 0 for i in range(r))for j in range(r)]
        return [tuple(sorted(point_code(x)for x in X))]
    assert p==4 and r==2
    perms=[affine_perm(pts,T,a)for T in gl for a in pts]
    seen=set();out=[]
    for subset in itertools.combinations(range(len(pts)),p):
        mask=mask_from_points(subset)
        if mask in seen:continue
        orb={image_mask(mask,t)for t in perms};seen.update(orb)
        out.append(points_from_mask(min(orb),len(pts)))
    assert len(seen)==len(list(itertools.combinations(range(len(pts)),p)))
    return out


def y_representatives(X,q,r,pts,gl):
    xmask=mask_from_points(X)
    autos=[]
    for T in gl:
        if any(image_mask(xmask,affine_perm(pts,T,a))==xmask for a in pts):
            autos.append(inverse(T).T)
    linears={tuple((s*T%P).flatten())for T in autos for s in [1,2]}
    perms=list({affine_perm(pts,np.array(T).reshape(r,r),a)for T in linears for a in pts})
    seen=set();out=[];eligible=0
    for tail in itertools.combinations(range(1,len(pts)),q-1):
        subset=(0,)+tail
        if rank(pts[list(tail)])<r:continue
        eligible+=1;mask=mask_from_points(subset)
        if mask in seen:continue
        orb={image_mask(mask,t)for t in perms}
        seen.update(v for v in orb if v&1)
        normalized=[v for v in orb if v&1]
        assert normalized
        out.append(points_from_mask(min(normalized),len(pts)))
    assert len(seen)==eligible
    return out,{'x_affine_linear_automorphisms':len(autos),'y_action_group':len(perms),
                'normalized_y_sets':eligible,'y_orbits':len(out)}


def ambient(X,Y,r,pts):
    xv=pts[list(X)];yv=pts[list(Y)]
    p,q=len(X),len(Y);xpos={tuple(v):i for i,v in enumerate(xv)};ypos={tuple(v):i for i,v in enumerate(yv)}
    # Choose an affine basis in X, and enumerate all images of its points.
    basis=next(t for t in itertools.combinations(range(p),r+1)if rank(xv[list(t[1:])]-xv[t[0]])==r)
    A=(xv[list(basis[1:])]-xv[basis[0]]).T%P;Ai=inverse(A)
    records=[]
    for images in itertools.product(range(p),repeat=r+1):
        T=((xv[list(images[1:])]-xv[images[0]]).T@Ai)%P
        a=(xv[images[0]]-T@xv[basis[0]])%P
        lpoints=(xv@T.T+a)%P
        if any(tuple(v)not in xpos for v in lpoints):continue
        L=tuple(xpos[tuple(v)]for v in lpoints)
        for yimage in range(q):
            b=(yv[yimage]-T.T@yv[0])%P
            rpoints=(yv@T+b)%P
            if any(tuple(v)not in ypos for v in rpoints):continue
            R=tuple(ypos[tuple(v)]for v in rpoints)
            records.append({'L':L,'R':R,'T':T.tolist(),'a':a.tolist(),'b':b.tolist()})
    assert len({(z['L'],z['R'])for z in records})==len(records)
    identity=next(i for i,z in enumerate(records)if z['L']==tuple(range(p))and z['R']==tuple(range(q)))
    records.insert(0,records.pop(identity))
    position={(z['L'],z['R']):i for i,z in enumerate(records)}
    table=[]
    for z in records:
        row=[]
        for w in records:
            pair=(tuple(z['L'][j]for j in w['L']),tuple(w['R'][j]for j in z['R']))
            assert pair in position;row.append(position[pair])
        table.append(row)
    K=[i for i,z in enumerate(records)if len(set(z['L']))==len(set(z['R']))==1]
    assert len(K)==p*q
    return {'p':p,'q':q,'rank':r,'X':xv.tolist(),'Y':yv.tolist(),'size':len(records),
            'minimal_ideal':K,'identity':0,'actions':records,'table':table}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True);args=parser.parse_args()
    spaces={};out=[];coverage=[]
    for p,q in [(3,3),(3,4),(3,5),(3,6),(3,7),(4,4),(4,5)]:
        for r in range(2,min(p,q)):
            if r not in spaces:spaces[r]=space(r)
            pts,gl=spaces[r]
            for xi,X in enumerate(fixed_x_sets(p,r,pts,gl)):
                ys,record=y_representatives(X,q,r,pts,gl)
                coverage.append({'p':p,'q':q,'rank':r,'x_orbit':xi,'X':pts[list(X)].tolist(),**record})
                sizes=[]
                for Y in ys:
                    a=ambient(X,Y,r,pts);a['ambient_index']=len(out);a['x_orbit']=xi;out.append(a);sizes.append(a['size'])
                print(json.dumps({**coverage[-1],'ambient_sizes':dict(Counter(sizes))}),flush=True)
                Path(args.output).write_text(json.dumps({'field':P,'scope':'complete reduced pairing ambients; submonoids not yet classified','coverage':coverage,'ambients':out},indent=2)+'\n')
    print(json.dumps({'ambients':len(out),'sizes':dict(Counter(z['size']for z in out))}),flush=True)


if __name__=='__main__':main()
