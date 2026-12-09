"""Recover only publication of four already independently checked tail runs.

An earlier no-space error left valid private complete receipts and zero-byte
publication temporaries. Those historical files are kept. This program checks
all private bindings and creates new atomic publications; no producer runs.
"""
import gzip
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
TAIL = Path('/home/agent/FINMON_CP2_work/four17_tail')
CANONICAL = Path('/tmp/finmon_four17_bisets')


def sha(path):
    value = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            value.update(block)
    return value.hexdigest()


manifest = json.loads((TAIL / 'run_manifest.json').read_text())
rows = [list(map(int, line.split())) for line in (ROOT / 'acyclic/outputs/four17_profiles_v2.tsv').read_text().splitlines()]
published = []
for index in [290, 310, 389, 390]:
    stem = TAIL / f'profile_{index:04d}'
    receipt_path = Path(str(stem) + '.complete.json')
    receipt = json.loads(receipt_path.read_text())
    assert receipt['status'] == 'CHECKED_COMPLETE' and receipt['index'] == index
    assert receipt['profile'] == rows[index]
    assert receipt['source_sha256'] == manifest['source_sha256']
    for name, expected in receipt['source_sha256'].items():
        assert sha(ROOT / name) == expected
    assert receipt['profile_ledger_sha256'] == manifest['profile_input_sha256']
    assert sha(ROOT / 'acyclic/outputs/four17_profiles_v2.tsv') == receipt['profile_ledger_sha256']
    assert receipt['binary_sha256'] == sha(CANONICAL / 'four17_bisets')
    assert receipt['checker_binary_sha256'] == sha(Path('/tmp/finmon_four17/check_four17'))
    assert receipt['proof_sha256'] == sha(ROOT / 'acyclic/notes/four17_biset_scope.md')
    cert = Path(receipt['certificate_file'])
    assert cert == Path(str(stem) + '.certificates.tsv.gz')
    assert sha(cert) == receipt['certificate_gzip_sha256']
    data = gzip.decompress(cert.read_bytes())
    assert len(data) == receipt['uncompressed_bytes']
    assert hashlib.sha256(data).hexdigest() == receipt['uncompressed_sha256']
    assert data.count(b'\n') == receipt['checker']['records'] + 1
    checked = json.loads(Path(str(stem) + '.checker.stdout').read_text())
    assert checked == receipt['checker'] and checked['status'] == 'PASS'
    last = Path(str(stem) + '.generator.stderr').read_text().strip().splitlines()[-1]
    assert last.startswith('COMPLETE_PROFILE_RANGE ')
    generator = {key: int(value) for key, value in re.findall(r'(\w+)=(\d+)', last)}
    assert generator == receipt['generator']
    assert generator['first'] == index and generator['last'] == index + 1
    assert checked['records'] == generator['hom_orbit_candidates_written']
    dest = CANONICAL / receipt_path.name
    assert not dest.exists()
    temp = CANONICAL / (receipt_path.name + '.verified_publication_005.tmp')
    assert not temp.exists()
    temp.write_bytes(receipt_path.read_bytes())
    temp.replace(dest)
    assert dest.read_bytes() == receipt_path.read_bytes()
    published.append({'index': index, 'private_receipt': str(receipt_path),
                      'canonical_receipt': str(dest), 'receipt_sha256': sha(dest),
                      'old_failed_temporary_preserved': str(CANONICAL / (receipt_path.name + '.tail_publish_tmp'))})
out = {'status': 'PASS_PUBLICATION_OF_ALREADY_CHECKED_PRIVATE_RECEIPTS',
       'published': published, 'publication_source_sha256': sha(Path(__file__)),
       'tail_manifest_sha256': sha(TAIL / 'run_manifest.json'),
       'scope': 'Publication recovery only; every existing source, receipt, partial and failed temporary is preserved. These rows are additionally covered by the new tree proof.'}
(ROOT / 'acyclic/outputs/four17_tail_publication_recovered.json').write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps({'status': out['status'], 'indices': [row['index'] for row in published]}))
