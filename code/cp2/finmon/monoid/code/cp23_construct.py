#!/usr/bin/env python3
"""Fresh reconstruction of FINMON's explicit CP23 witness.

No code or output of FINMON is imported.  The sole input is the actor list,
four projective generators, differential formulas and balanced matrix printed
in FINMON/sections/B_CP23.tex.  The generated JSON is literal, not a digest-only
certificate.  Run cp23_check.py separately to check it without this module.
"""
from pathlib import Path
from itertools import product
from collections import defaultdict
import json, time, hashlib
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
N = 23


def main():
    start = time.monotonic()
    actors = [(tuple(range(3)), tuple(range(5)))]
    actors += [((i,)*3, (j,)*5) for i in range(3) for j in range(5)]
    actors += [(tuple(map(int,s)), tuple(map(int,t))) for s,t in [
        ('002','02200'), ('002','41144'), ('010','04034'),
        ('202','03300'), ('202','12211'), ('202','40044'), ('212','00334')]]
    ix = {a:i for i,a in enumerate(actors)}
    table = [[ix[(tuple(s[i] for i in a),tuple(b[j] for j in t))]
              for a,b in actors] for s,t in actors]
    x = lambda i,j: 1+5*i+j
    def rv(*pairs):
        ans = [0]*N
        for i,c in pairs: ans[i] += c
        return ans
    def act(a,v):
        ans=[0]*N
        for b,c in enumerate(v): ans[table[a][b]] += c
        return ans
    def mul(v,w):
        ans=[0]*N
        for a,c in enumerate(v):
            if c:
                for b,d in enumerate(w):
                    if d: ans[table[a][b]]+=c*d
        return ans
    a,b,c,d,e,f,g=range(16,23)
    data={
        'P': (rv((x(0,0),1)), [x(i,0) for i in range(3)]),
        'E': (rv((c,1),(x(0,0),-1)), [x(i,j) for i in range(3) for j in (3,4)]+[c,d,f,g]),
        'F': (rv((0,1),(c,-1)), [0]+[x(i,j) for i in range(3) for j in (1,2)]+[a,b,e]),
        'G': (rv((a,1),(x(0,0),-1)), [x(i,2) for i in range(3)]+[a]),
    }
    projs={}
    for name,(idem,labels) in data.items():
        basis=[act(z,idem) for z in labels]
        E=sp.Matrix(N,len(labels),lambda i,j:basis[j][i])
        def coordinates(v):
            sol,params=E.gauss_jordan_solve(sp.Matrix(v))
            assert not params.rows and all(q.q==1 for q in sol)
            return list(map(int,sol))
        acts=[]
        for m in range(N):
            cols=[coordinates(act(m,v)) for v in basis]
            acts.append([list(row) for row in zip(*cols)])
        projs[name]={'idempotent':idem,'basis_labels':labels,'basis_vectors':basis,
                     'action_matrices':acts,'generator_coordinates':coordinates(idem)}
    terms=[['P'],['E'],['P','F'],['G','G'],['P']]
    images=[None,
      [[rv((x(1,0),1),(x(0,0),-1))]],
      [[rv((x(0,3),1),(x(0,0),-1))], [rv((c,1),(d,1),(g,-1),(x(0,0),-1))]],
      [[rv((x(0,0),1),(x(2,0),-1)),rv((b,1),(e,1),(f,-1),(x(0,1),-1))],
       [rv(),rv((a,1),(x(0,0),-1))]],
      [[rv((x(0,2),1),(x(0,0),-1)),rv((x(0,2),-1),(x(0,0),1))]]]
    dims=[sum(len(projs[n]['basis_labels']) for n in row) for row in terms]
    maps=[[[1]*dims[0]]]
    def module_coords(row,vecs):
        ans=[]
        for name,v in zip(row,vecs):
            basis=projs[name]['basis_vectors']
            E=sp.Matrix(N,len(basis),lambda i,j:basis[j][i])
            sol,params=E.gauss_jordan_solve(sp.Matrix(v))
            assert not params.rows and all(q.q==1 for q in sol)
            ans.extend(map(int,sol))
        return ans
    for degree in range(1,5):
        cols=[]
        for name,im in zip(terms[degree],images[degree]):
            for z in projs[name]['basis_labels']:
                cols.append(module_coords(terms[degree-1],[act(z,v) for v in im]))
        maps.append([list(row) for row in zip(*cols)])
    def add(out,key,val):
        out[key]+=val
        if not out[key]: del out[key]
    def chain_comb(chains,coef):
        out=defaultdict(int)
        for chain,v in zip(chains,coef):
            if v:
                for key,k in chain.items(): add(out,key,v*k)
        return dict(out)
    def bar_act(v,chain):
        out=defaultdict(int)
        for m,k in enumerate(v):
            if k:
                for (z,word),coef in chain.items(): add(out,(table[m][z],word),k*coef)
        return dict(out)
    F=[[{(z,()):1} for z in projs['P']['basis_labels']]]
    for degree in range(1,5):
        row=[]
        for name,im in zip(terms[degree],images[degree]):
            boundary=chain_comb(F[degree-1],module_coords(terms[degree-1],im))
            contracted={(0,(z,)+word):k for (z,word),k in boundary.items() if z!=0}
            gen=bar_act(projs[name]['idempotent'],contracted)
            row.extend(bar_act(rv((z,1)),gen) for z in projs[name]['basis_labels'])
        F.append(row)
    L=[[0,0,0],[0,1,1],[0,0,1],[0,-1,0],[0,1,0]]
    cocycle=[[L[t[0]][s[0]] for s,_ in actors] for _,t in actors]
    values={}
    for degree in (2,4):
        vals=[]
        for chain in F[degree]:
            val=0
            for (_,word),coef in chain.items():
                v=cocycle[word[0]][word[1]]
                if degree==4:v*=cocycle[word[2]][word[3]]
                val+=coef*v
            vals.append(val)
        values[str(degree)]=vals
    certificate={'description':'Literal CP23 finite projective resolution and bar comparison',
        'actors':actors,'table':table,'projectives':projs,'terms':terms,
        'generator_differential_images':images[1:],'differentials':maps,
        'bar_comparison':[[[[z,list(w),v] for (z,w),v in sorted(chain.items())]
                           for chain in row] for row in F],
        'balanced_matrix_with_zero_row_column':L,'cocycle':cocycle,
        'cup_values_on_projective_bases':values,
        'construction_seconds':time.monotonic()-start}
    path=ROOT/'certificates/cp23_literal.json'
    path.write_text(json.dumps(certificate,indent=2)+'\n')
    print(json.dumps({'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
        'basis_dimensions':dims,'bar_terms':[sum(map(len,row)) for row in F],
        'cup_values':values,'seconds':time.monotonic()-start},indent=2))


if __name__=='__main__':main()
