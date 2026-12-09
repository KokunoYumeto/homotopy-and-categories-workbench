#!/usr/bin/env python3
"""One exact scope optimization: an older product forces the current image."""
from pathlib import Path
import hashlib, json
ROOT = Path(__file__).resolve().parents[2]
OUT = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/nilpotent_four_corner/nine_forced_scope')
OUT.mkdir(exist_ok=True)
parent = ROOT/'monoid/code/p5_nine_nilpotent_scope_check.cpp'
child = ROOT/'monoid/code/p5_nine_nilpotent_forced_scope_check.cpp'
assert not child.exists()
old = 'if(level<N){for(int a=0;a<E;++a){v[level]=a;bool ok=true;'
new = '''if(level<N){int forced=-1;for(int x=0;x<level;++x)for(int y=0;y<level;++y)if(M[x][y]==level){int value=compose(v[x],v[y]);if(forced>=0&&forced!=value)return;forced=value;}for(int a=(forced<0?0:forced);a<(forced<0?E:forced+1);++a){v[level]=a;bool ok=true;'''
source = parent.read_text(); assert source.count(old) == 1
child.write_text(source.replace(old, new))
def info(p): return {'path': str(p), 'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}
result = {'status': 'PASS_EXACT_ONE_EDIT_OLDER_PRODUCT_FORCING_DERIVATION',
          'parent': info(parent), 'new_source': info(child), 'replacements': [{'old': old, 'new': new}],
          'program': info(Path(__file__)),
          'scope': 'Only impossible candidate values are skipped. Older assigned images force the current target-element image; conflicting forced products admit no action. The full original scalar relation predicate and fixed target order are unchanged. No mathematical omission or stream behavior changes.'}
p = OUT/'derivation.json'; assert not p.exists(); p.write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps({'source': info(child), 'derivation': info(p)}))
