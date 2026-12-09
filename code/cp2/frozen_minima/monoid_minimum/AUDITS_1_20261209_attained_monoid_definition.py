#!/usr/bin/env python3
"""The explicit transformation presentation printed in the independent proof."""
def attained_definition():
    actions=[{'L':[0,1,2],'R':[0,1,2,3,4]}]
    actions += [{'L':[x]*3,'R':[y]*5}for x in range(3)for y in range(5)]
    extras=[([0,0,2],[0,2,2,0,0]),([0,0,2],[4,1,1,4,4]),
            ([0,1,0],[0,4,0,3,4]),([2,0,2],[0,3,3,0,0]),
            ([2,0,2],[1,2,2,1,1]),([2,0,2],[4,0,0,4,4]),
            ([2,1,2],[0,0,3,3,4])]
    actions += [{'L':L,'R':R}for L,R in extras]
    pos={(tuple(z['L']),tuple(z['R'])):i for i,z in enumerate(actions)}
    table=[]
    for a in actions:
        table.append([pos[(tuple(a['L'][x]for x in b['L']),tuple(b['R'][y]for y in a['R']))]for b in actions])
    return {'p':3,'q':5,'actions':actions,'table':table,'identity':0}
