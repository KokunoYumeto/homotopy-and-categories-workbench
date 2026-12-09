#!/usr/bin/env python3
"""No-import reconstruction of all1548 directed pendant predicates and images."""
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
import hashlib,json

ROOT=Path(__file__).resolve().parents[2]
SUPPLEMENT=ROOT/'outputs/four18_pendant_retract_supplement.json'
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def bind(path):return {'path':str(path),'sha256':digest(path),'bytes':path.stat().st_size}
def checked(item):
    path=Path(item['path']);assert digest(path)==item['sha256']
    assert path.stat().st_size==item['bytes']
    return path

data=json.loads(SUPPLEMENT.read_text())
assert data['status']=='PASS_EXACT_122_FOUR18_PENDANT_RETRACTION_WITNESSES'
for key in ['original_ledger','previous_root_scope','proof','global17_proof','small_monoid_proof',
            'whitehead_source_record','source','new_ledger']:checked(data[key])
ledger=Path(data['original_ledger']['path']);previous=Path(data['previous_root_scope']['path'])
parent=json.loads(previous.read_text())
assert parent['status']=='PASS_ROOT_EXACT_1176_GLUING_SCOPE_AND_EVERY_WITNESS'
assert parent['original_ledger_sha256']==digest(ledger)
rows=[tuple(map(int,line.split()))for line in ledger.read_text().splitlines()]
indices=parent['remaining_original_indices'];assert len(rows)==2724 and len(indices)==len(set(indices))==1548
proved=[];remaining=[];partition=Counter();direction_counts=Counter();rolling=hashlib.sha256()
for index in indices:
    h=rows[index];assert len(h)==16 and sum(h)==18
    matrix=[h[4*i:4*i+4]for i in range(4)]
    assert all(matrix[i][i]>0 for i in range(4))
    assert all(matrix[i][j]==0 for i in range(4)for j in range(i))
    assert all(matrix[i][k]>0 for i in range(4)for j in range(4)for k in range(4)
               if matrix[i][j]and matrix[j][k])
    witnesses=[];audited=[]
    for p in range(4):
        incident=[(i,j,matrix[i][j])for i in range(4)for j in range(4)
                  if i!=j and p in (i,j)and matrix[i][j]]
        pendant=(len(incident)==1 and incident[0][2]==1)
        audited.append({'object':p,'directed_incident_arrows':incident,'singleton_pendant':pendant})
        if not pendant:continue
        i,j,_=incident[0];source=(p==i);q=j if source else i;direction='source'if source else'sink'
        order=matrix[p][p]
        if 2<=order<=4:
            image=[list(row)for row in matrix];image[p][p]=1;smaller=[v for row in image for v in row]
            assert sum(smaller)==19-order and 1<=18-sum(smaller)<=3
            witnesses.append({'type':'corner','theorem':'CP2:A-singleton-pendant-corner-retract',
              'pendant':p,'neighbor':q,'direction':direction,'corner_order':order,
              'smaller_hom_matrix':smaller,'arrows_removed':order-1,'smaller_arrows':sum(smaller)})
        if order!=1:continue
        for other in range(4):
            if other in (p,q):continue
            if (matrix[other][q]if source else matrix[q][other])!=1:continue
            kept=[object for object in range(4)if object!=p]
            relabel={object:k for k,object in enumerate(kept)}
            object_map=[relabel[other if object==p else object]for object in range(4)]
            smaller=[matrix[a][b]for a in kept for b in kept]
            assert sum(smaller)==16
            # All support arrows, including identities, have a typed target
            # under this proposed object map. The sole changed cross hom is
            # singleton, exactly the sufficient fixed-arrow condition.
            assert all(smaller[3*object_map[a]+object_map[b]]>0
                       for a in range(4)for b in range(4)if matrix[a][b])
            witnesses.append({'type':'fold','theorem':'CP2:A-singleton-pendant-fold',
              'pendant':p,'neighbor':q,'direction':direction,'fold_to':other,
              'retained_original_objects':kept,'object_map_to_relabelled_deletion':object_map,
              'smaller_hom_matrix':smaller,'arrows_removed':2,'smaller_arrows':16})
    rolling.update(json.dumps({'original_index':index,'predicates':audited,'witnesses':witnesses},sort_keys=True,separators=(',',':')).encode()+b'\n')
    if witnesses:
        proved.append({'original_index':index,'hom_matrix':list(h),'witnesses':witnesses})
        partition['+'.join(sorted({w['type']for w in witnesses}))]+=1
        direction_counts.update(w['type']+'_'+w['direction']for w in witnesses)
    else:remaining.append(index)
assert proved==data['proved_rows']
assert remaining==data['remaining_original_indices']
assert len(proved)==122 and len(remaining)==1426 and dict(partition)=={'fold':63,'corner':55,'corner+fold':4}
assert set(remaining).isdisjoint(x['original_index']for x in proved)
assert set(remaining)|{x['original_index']for x in proved}==set(indices)
target=Path(data['new_ledger']['path'])
assert target.read_bytes()==''.join(' '.join(map(str,rows[index]))+'\n'for index in remaining).encode()
assert (data['canonical_profiles'],data['previous_proved_profiles'],data['new_proved_profiles'],
        data['proved_profiles'],data['finite_profiles'])==(61420,59872,122,59994,1426)

proof=Path(data['proof']['path']);text=proof.read_text()
new="theorem for simply connected CW complexes, in the exact form\nof \\cite[Corollary~4.33]{CP2-Hatcher2002}, makes $i$ a homotopy\n"
old="theorem for simply connected CW complexes makes $i$ a homotopy\n"
assert text.count(new)==1
assert hashlib.sha256(text.replace(new,old).encode()).hexdigest()=='958af7289154d2123b8c3e79473dfb1b5ffe8146d3cfcba540948c683154ecf0'
old_review=ROOT/'acyclic/outputs/singleton_pendant_retracts_independent_review.json'
assert json.loads(old_review.read_text())['proof']['sha256']=='958af7289154d2123b8c3e79473dfb1b5ffe8146d3cfcba540948c683154ecf0'

result={'status':'PASS_INDEPENDENT_ALL1548_PENDANT_PREDICATES_IMAGES_AND_EXACT1426_REMAINDER',
 'utc':datetime.now(timezone.utc).isoformat(),'reviewer':'GPT-6 Astra Pro; effort not exposed; FINMON_CP2/acyclic_models',
 'source':bind(Path(__file__)),'supplement':bind(SUPPLEMENT),'original_ledger':bind(ledger),
 'previous_root_scope':bind(previous),'new_ledger':bind(target),'proof':bind(proof),
 'prior_full_mathematical_review':bind(old_review),'proof_change':'Exact citation-only replacement independently reconstructed to the prior fully read SHA.',
 'profiles_checked':1548,'new_proved_profiles':122,'remaining_profiles':1426,'reason_partition':dict(partition),
 'witness_direction_counts':dict(direction_counts),'ordered_every_profile_predicate_and_witness_sha256':rolling.hexdigest(),
 'proved_rows':proved,'remaining_original_indices':remaining,
 'canonical_profiles':61420,'proved_profiles':59994,'finite_profiles':1426,
 'scope':'Every source/sink incident-arrow predicate, every corner image, fold object map, smaller literal matrix and arrow loss, and exact residual bytes are independently regenerated without importing the source generator. No remaining finite census completion is claimed.'}
out=ROOT/'acyclic/outputs/four18_pendant_retract_independent_audit.json'
with out.open('x')as stream:stream.write(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:result[k]for k in ['status','profiles_checked','new_proved_profiles','remaining_profiles','reason_partition','witness_direction_counts']}))
