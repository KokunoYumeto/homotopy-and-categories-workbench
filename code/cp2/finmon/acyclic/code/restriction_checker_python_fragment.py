def binary_rank(columns):
    basis={}
    for value in columns:
        while value:
            p=value.bit_length()-1
            if p not in basis:basis[p]=value;break
            value^=basis[p]
    return len(basis)

def row_kernel(columns,height):
    """Independent full row reduction, with the leftmost pivot convention."""
    width=len(columns)
    rows=[sum(((col>>i)&1)<<j for j,col in enumerate(columns))for i in range(height)]
    pivot_columns=[];used=0
    for j in range(width):
        pivot=next((i for i in range(used,len(rows))if(rows[i]>>j)&1),None)
        if pivot is None:continue
        rows[used],rows[pivot]=rows[pivot],rows[used]
        for i in range(len(rows)):
            if i!=used and(rows[i]>>j)&1:rows[i]^=rows[used]
        pivot_columns.append(j);used+=1
    kernel=[]
    for free in range(width):
        if free in pivot_columns:continue
        value=1<<free
        for i,pivot in enumerate(pivot_columns):
            if(rows[i]>>free)&1:value|=1<<pivot
        kernel.append(value)
    return kernel

def apply_columns(columns,vector):
    out=0
    for j,column in enumerate(columns):
        if(vector>>j)&1:out^=column
    return out

def restriction_data(X,Y,Z,J,K,left_values,right_values,left_base):
    """Construct literal typed pairs and all four faces, with no producer import."""
    require(max(X+Y+J,Y+Z+K,X*Y,Y*Z,X*Y+X*K+J*Z+Y*Z,X*Y*Z)<=4096,
            'restriction checker resource capacity')
    xs=[(0,1,i)for i in range(X)];ys=[(1,2,i)for i in range(Y)]
    zs=[(2,3,i)for i in range(Z)];js=[(0,2,i)for i in range(J)];ks=[(1,3,i)for i in range(K)]
    pairs=[(a,b)for a in xs for b in ys]+[(a,b)for a in xs for b in ks]+[(a,b)for a in js for b in zs]+[(a,b)for a in ys for b in zs]
    pair_index={pair:i for i,pair in enumerate(pairs)}
    first,second,outputs,values=(xs,ys,js,left_values)if left_base else(ys,zs,ks,right_values)
    require(-1 not in values,'complete restriction base map')
    edges=first+second+outputs;edge_index={edge:i for i,edge in enumerate(edges)}
    base_pairs=[(a,b)for a in first for b in second]
    d2=[]
    for i,(a,b)in enumerate(base_pairs):
        output=outputs[values[i]]
        d2.append((1<<edge_index[a])^(1<<edge_index[b])^(1<<edge_index[output]))
    embeddings=[pair_index[pair]for pair in base_pairs]
    d3=[];usable=[]
    for a in xs:
        for b in ys:
            for c in zs:
                ab=left_values[a[2]*Y+b[2]];bc=right_values[b[2]*Z+c[2]]
                known=ab>=0 and bc>=0;usable.append(known)
                faces=[(b,c),(js[ab],c),(a,ks[bc]),(a,b)]if known else[]
                value=0
                for face in faces:value^=1<<pair_index[face]
                d3.append(value)
    kernel=row_kernel(d2,len(edges))
    embedded=[sum(((cycle>>i)&1)<<embeddings[i]for i in range(len(base_pairs)))for cycle in kernel]
    eligible=binary_rank(d3+embedded)==binary_rank(d3)
    return {'d2':d2,'d3':d3,'usable':usable,'embeddings':embeddings,'kernel':kernel,
            'dimensions':[len(edges),len(base_pairs),len(pairs),len(d3)],
            'known':sum(usable),'eligible':eligible}

def hex_vector(text,width):
    require(type(text)is str and text.startswith('0x')and len(text)>2 and all(c in '0123456789abcdef'for c in text[2:]),'hex chain encoding')
    value=int(text[2:],16);require(value.bit_length()<=width,'hex chain out-of-range bit');return value

def verify_restriction_certificate(record,data,side):
    require(record.get('short_restriction_gate')is True,'explicit short-restriction flag')
    require(record.get('restriction_side')==side,'restriction side')
    require(integer_list(record.get('chain_dimensions'),4)and record['chain_dimensions']==data['dimensions'],'literal chain dimensions')
    require(type(record.get('known_triples'))is int and record['known_triples']==data['known'],'known three-simplex count')
    entries=record.get('cycle_basis_and_fillings');require(type(entries)is list,'cycle/filling list')
    height,width,quad_pairs,triples=data['dimensions'];cycles=[]
    for entry in entries:
        require(type(entry)is dict and set(entry)=={'cycle','filling'},'exact cycle/filling fields')
        cycle=hex_vector(entry['cycle'],width);filling=hex_vector(entry['filling'],triples)
        require(apply_columns(data['d2'],cycle)==0,'literal short two-cycle equation')
        require(all(known or not((filling>>j)&1)for j,known in enumerate(data['usable'])),'no coefficient on unknown three-simplex')
        embedded=sum(((cycle>>i)&1)<<data['embeddings'][i]for i in range(width))
        require(apply_columns(data['d3'],filling)==embedded,'every literal filling coordinate')
        cycles.append(cycle)
    dimension=len(data['kernel'])
    require(len(cycles)==dimension and binary_rank(cycles)==dimension,'complete independent short kernel basis')
    return {'kernel_dimension':dimension,'cycle_equations':dimension*height,
            'filling_equations':dimension*quad_pairs,'basis_rank_checks':1,
            'unknown_coefficient_checks':dimension*(triples-data['known'])}
