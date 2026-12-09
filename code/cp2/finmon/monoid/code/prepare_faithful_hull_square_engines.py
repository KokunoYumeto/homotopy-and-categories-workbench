#!/usr/bin/env python3
"""Exact, separately named square-only derivatives of frozen M10 engines.

Every deleted pruning branch is recorded as literal old/new text.  The
producer and independent scope algorithm retain their different enumerations.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json

ROOT = Path(__file__).resolve().parents[2]
CODE = ROOT / 'monoid/code'
OUT = Path('/workspace/library-files/FINMON_CP2_work/monoid_two18_oriented/two_object19/faithful_hull_square11')

def ref(p):
    p = Path(p); b = p.read_bytes()
    return {'path': str(p), 'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}

class Derive:
    def __init__(self, parent, child):
        self.parent = CODE / parent; self.child = CODE / child
        self.original = self.parent.read_text(); self.text = self.original; self.edits = []
    def replace(self, old, new, reason):
        assert old != new and self.text.count(old) == 1, (self.child.name, reason, self.text.count(old))
        self.text = self.text.replace(old, new)
        self.edits.append({'reason': reason, 'old': old, 'new': new})
    def between(self, start, stop, new, reason):
        assert self.text.count(start) == 1 and self.text.count(stop) == 1, reason
        a = self.text.index(start); b = self.text.index(stop, a)
        self.replace(self.text[a:b], new, reason)
    def finish(self):
        assert not self.child.exists(), self.child
        self.child.write_text(self.text)
        back = self.text
        for e in reversed(self.edits):
            assert back.count(e['new']) == 1, ('inverse', e['reason'])
            back = back.replace(e['new'], e['old'])
        assert back == self.original
        return {'parent': ref(self.parent), 'child': ref(self.child), 'edits': self.edits,
                'forward_and_inverse_exact': True}

def common(d):
    d.between('string source_gate(', 'string target_gate(',
              'string source_gate(const Source&,int){return "";}\n',
              'Disable every whole-source pruning gate without importing boundedness.')
    stop = 'struct Counters' if 'bisets' in d.child.name else '// This predicate'
    d.between('string target_gate(', stop,
              'string target_gate(const Source&,const Band&,const Target&,int){return "";}\n',
              'Disable every opposite-target or row-sign pruning gate.')
    d.replace('ck(M>=5&&M<=10&&N>=3&&N<=7&&S>=4&&S<=8&&(ASize==18||ASize==19),"oriented profile");',
              'ck(M>=7&&M<=11&&N==3&&S>=2&&S<=5&&ASize<=19,"faithful hull square-only profile");',
              'Admit exactly orders7..11, R3 and all explicit state sizes2..5.')
    d.replace('ck(M==10&&N==3&&(S==5||S==6)&&sources.size()==55,"exact fifty-five-source nineteen projection");',
              'ck(sources.size()==size_t(vector<int>({1,5,16,29,50})[M-7]),"exact faithful hull source family");for(auto&A:sources)ck(A.r==3&&A.c==2,"faithful hull minimal band shape");',
              'Require the complete fixed-order hull family and its3x2 band shape.')
    d.replace('mask>=0&&mask<8,"ordered exact proof masks"',
              'mask==0,"square-only flags must all be zero"',
              'Reject every nonzero inherited proof flag.')
    d.replace('positive_band_source_with_exact_stable_triangular_and_band_graph_proofs',
              'faithful_three_by_two_hull_square_only_no_higher_homology_or_retract_prunes',
              'Publish the new computation scope precisely.')

header = Derive('cup19_p9_producer.hpp', 'cup19_hull_square_producer.hpp')
header.replace('if(system.inconsistent){out.reason=out.h3?3:4;return out;}',
               'if(system.inconsistent){out.reason=4;return out;}',
               'Every inconsistent square remains a frontier, including positive H3.')

producer = Derive('m10_r3_nineteen_bisets.cpp', 'faithful_hull_square_bisets.cpp')
producer.replace('#include "cup19_p9_producer.hpp"', '#include "cup19_hull_square_producer.hpp"',
                 'Use the separately frozen square-only cup classifier.')
common(producer)
producer.between(' int witness=-1;for(int f:idempotents)', ' Mat CAT(',
                 ' // Every compatible biset is retained for homology/cup testing; no retract omission.\n',
                 'Remove the entire proper-biset-retract omission.')
producer.between(' set<int>image(v.begin(),v.end());bool constants=',
                 ' };if(possible)dfs(v);',
                 ''' vector<int>ends;for(int f:B.ends){bool ok=true;for(int a:extra)if(!comm(f,v[a])){ok=false;break;}if(ok)ends.push_back(f);}
 string gate="enumerate";string record=to_string(rid)+'\\t'+to_string(A.id)+'\\t'+to_string(B.id)+'\\t';for(int a=0;a<M;++a){if(a)record+=',';record+=to_string(v[a]);}record+='\\t'+to_string(B.autos.size())+'\\t'+to_string(autos.size())+'\\t'+to_string(orbitweight)+'\\t'+gate+'\\n';put(rf,record);left_actions(rid,A,v,ends,autos,targets);
''', 'Remove two-constant, central-actor and centralizer retractions; enumerate all left actions.')
producer.replace('++kept;if(result.reason==2)++zero;else if(result.reason==3)++h3;else{++survive;',
                 '++kept;if(result.reason==2)++zero;else{ck(result.reason==4,"square-only frontier reason");++survive;',
                 'Forbid a positive-H3 exclusion counter in retained records.')
producer.replace('for(gzFile f:{cf,rf,lf,rsf,lsf})ck(gzclose(f)==Z_OK,"gzip close");',
                 'ck(gates.empty()&&total.retracts==0&&total.h3==0,"no inherited square-only omissions");for(gzFile f:{cf,rf,lf,rsf,lsf})ck(gzclose(f)==Z_OK,"gzip close");',
                 'Assert that all inherited analytic and proper-retract counters stay zero.')

scope = Derive('m10_r3_nineteen_scope_check.cpp', 'faithful_hull_square_scope_check.cpp')
common(scope)
scope.replace('A.row_sign_projective=row_sign_witness(A);if(A.row_sign_projective)row_sign_sources.push_back(A.id);',
              'A.row_sign_projective=false;', 'Do not activate the inherited projective row-sign omission.')
scope.between('if(r.reason==-1){', 'auto b=hom12(',
              'ck(r.reason==0||r.reason==1||r.reason==2||r.reason==4,"no omitted biset or H3 reason");',
              'Replace the proper-retract witness branch with a strict allowed-reason assertion.')
scope.replace('zero=0,h3=0,lscopes=0,left_retracts=0;',
              'zero=0,h3=0,survive=0,lscopes=0,left_retracts=0;',
              'Add a distinct frontier counter, without treating it as an exclusion.')
scope.replace('if(r.reason==2)++zero;else{ck(r.reason==3&&r.h3>0,"remaining exclusion");++h3;}',
              'if(r.reason==2)++zero;else{ck(r.reason==4,"square-only frontier");++survive;}',
              'Count nonzero-square candidates independently of their H3 dimension.')
scope.between('set<int>image(v.begin(),v.end());if(rec.gate=="two_constants")',
              'rec.deferred=true;rec.checked_autos=autos;',
              'ck(rec.gate=="enumerate","all right actions require complete left enumeration");',
              'Reject every inherited right-action analytic/retract gate.')
scope.replace('ck(r.reason>=-1&&r.reason<=3,"left reason range");',
              'ck(r.reason==0||r.reason==1||r.reason==2||r.reason==4,"square-only left reason range");',
              'Parse reason4 frontiers and forbid reasons minus1 and3.')
scope.between('    bool row_independent=A.row_sign_projective',
              '   }\n   ck(lr.ended||stoi(lr.row[0])>r.stream_id',
              '''    vector<int>ends;for(int f:B.ends){bool ok=true;for(int g:r.maps)if(!comm(f,g)){ok=false;break;}if(ok)ends.push_back(f);}
    check_left(r,A,ends,r.checked_autos,todo);
''', 'Independently enumerate every deferred opposite-action scope without row-sign deletion.')
scope.replace('ck(omitted_left_records==0&&omitted_left_scopes==0,"source and band gates subsume the row-sign subset");',
              'ck(omitted_left_records==0&&omitted_left_scopes==0&&gates.empty()&&left_retracts==0&&h3==0,"no square-only analytic or retract omission");',
              'Assert all omission counters and flags remain empty at EOF.')
scope.replace('independent right census; one-group streaming left census; separately proved row-sign omissions',
              'independent fixed-order right and left census with no higher-homology or retract omissions',
              'State the exact unpruned independent scope method.')
scope.replace('<<h3<<",\\\"proper_biset_retracts\\\":"',
              '<<h3<<",\\\"unexcluded\\\":"<<survive<<",\\\"proper_biset_retracts\\\":"',
              'Report the complete nonzero-square frontier separately.')

literal = Derive('check_literal_bisets19_p9.cpp', 'check_literal_hull_squares.cpp')
literal.replace('check(reason>=2&&reason<=4,"reason");', 'check(reason==2||reason==4,"square-only reason");',
                'Reject a positive-H3 exclusion certificate.')
literal.replace('LargeSpan d4(triples.size());',
                'LargeSpan d4(triples.size()),augmented(triples.size()+1);',
                'Prepare an independent augmented square-system rank check for every frontier.')
literal.replace('else{std::vector<uint64_t> row(d4.words,0);for(int z=0;z<nf;++z)row[face[z]/64]^=1ull<<(face[z]%64);d4.add(std::move(row));}',
                'else{std::vector<uint64_t> row(augmented.words,0);for(int z=0;z<nf;++z)row[face[z]/64]^=1ull<<(face[z]%64);auto coefficients=row;coefficients.resize(d4.words);d4.add(std::move(coefficients));if(get(alpha,ix2[a*n+b])&get(alpha,ix2[c*n+d]))row[triples.size()/64]^=1ull<<(triples.size()%64);augmented.add(std::move(row));}',
                'Build literal coefficient and augmented rows independently for each normalized4-chain.')
literal.replace('else if(reason==3){check(int(triples.size())-d3.rank-d4.rank>0,"positive H3");++positive3;}\n        else ++survivors;',
                'else{check(augmented.rank==d4.rank+1,"nonzero square augmented rank");++survivors;}',
                'Verify each reason4 is an inconsistent literal square system, without an H3 premise.')

link = Derive('join_biset19_p9_streaming.py', 'join_hull_square_streaming.py')
link.replace('assert N in [18,19]', 'assert 7<=m<=11 and n==3 and 2<=s<=5 and N<=19',
             'Admit all101 hull orders and every state size2..5.')
link.replace('assert reason in [-1,0,1,2,3]', 'assert reason in [0,1,2,4]',
             'Join every reason4 frontier; reject inherited H3/retract exclusions.')
link.replace("r.gate", "r.gate", 'unused') if False else None
link.replace("r.gate", "r.gate", 'unused') if False else None
link.replace("codes=z[3].split(',');assert len(codes)==m", "assert z[7]=='enumerate'\n  codes=z[3].split(',');assert len(codes)==m",
             'Reject every gated right record during the full literal/action stream join.')

result = {'status': 'EXACT_SQUARE_ONLY_ENGINE_DERIVATIONS_CONTROLS_PENDING',
          'utc': datetime.now(timezone.utc).isoformat(), 'program': ref(__file__),
          'inputs': ref(OUT / 'inputs_verified.json'),
          'derivations': [x.finish() for x in (header, producer, scope, literal, link)],
          'scope': 'All hull sources and compatible bisets retained; only no-fixed-state forms and H1/H2 rank filters remain. No production or exclusion is claimed.'}
p = OUT / 'engine_derivations.json'
assert not p.exists()
p.write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(ref(p)))
