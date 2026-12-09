def generated_graphs(h,p,q,r):
    """Literal tagged vertex sets and BFS, independent of producer DSU indices."""
    A,U,L,E,B,V,H,C,W,D=h
    used_q=sorted({value for value in q if value>=0})
    sizes=[-1,-1];counts=[-1,-1]
    if -1 not in p:
        vertices=([(0,u,c)for u in sorted(set(p))for c in range(C)]
                  +[(1,a,v)for a in range(A)for v in used_q])
        index={vertex:i for i,vertex in enumerate(vertices)}
        require(len(index)==len(vertices) and bool(vertices),'nonempty tagged generated03 vertices')
        edges=[(index[(0,p[a*B+b],c)],index[(1,a,q[b*C+c])])
               for a in range(A)for b in range(B)for c in range(C)if q[b*C+c]>=0]
        sizes[0]=len(vertices);counts[0]=components(len(vertices),edges)
    if -1 not in r:
        vertices=([(0,b,w)for b in range(B)for w in sorted(set(r))]
                  +[(1,v,d)for v in used_q for d in range(D)])
        index={vertex:i for i,vertex in enumerate(vertices)}
        require(len(index)==len(vertices) and bool(vertices),'nonempty tagged generated14 vertices')
        edges=[(index[(0,b,r[c*D+d])],index[(1,q[b*C+c],d)])
               for b in range(B)for c in range(C)for d in range(D)if q[b*C+c]>=0]
        sizes[1]=len(vertices);counts[1]=components(len(vertices),edges)
    return {'generated_vertex_counts':sizes,'generated_component_counts':counts}

