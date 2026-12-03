"""Build and integrity-check a local review archive. Does not publish anything."""
import hashlib,json,subprocess,sys,tempfile,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];VERSION='v1.0.3-review'
OUT=ROOT.parent/f'171Yb_transport_{VERSION}.zip'
from release_integrity import included, inventory, verify, sha256
files=sorted(p for p in ROOT.rglob('*') if p.is_file() and included(ROOT,p))
manifest=dict(version=VERSION,publicly_deposited=False,author_metadata_supplied=False,
              runtime='CPython 3.12.10; requirements-lock.txt',
              baseline_scope='Recompute current revision from supplied frozen baseline inputs; no external author-code dependency',
              files={str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
(ROOT/'RELEASE_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
(ROOT/'RELEASE_MANIFEST.sha256').write_text(sha256(ROOT/'RELEASE_MANIFEST.json')+'\n',encoding='ascii')
verify(ROOT)
with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as z:
    for p in files:z.write(p,p.relative_to(ROOT))
    z.write(ROOT/'RELEASE_MANIFEST.json','RELEASE_MANIFEST.json')
    z.write(ROOT/'RELEASE_MANIFEST.sha256','RELEASE_MANIFEST.sha256')
with tempfile.TemporaryDirectory(prefix='tweezer_release_') as d:
    target=Path(d)
    with zipfile.ZipFile(OUT) as z:z.extractall(target)
    verify(target)
    for path,digest in manifest['files'].items():
        assert hashlib.sha256((target/path).read_bytes()).hexdigest()==digest,path
    r=subprocess.run([sys.executable,'-I','experiments/reproduce_major_revision.py','--check-only'],cwd=target,capture_output=True,text=True,timeout=90)
    if r.returncode:raise RuntimeError(r.stdout+r.stderr)
    verify(target)
    for path,digest in manifest['files'].items():
        assert hashlib.sha256((target/path).read_bytes()).hexdigest()==digest, 'Post-check mismatch: '+path
    assert json.loads((target/'RELEASE_MANIFEST.json').read_text()) == manifest
    result=dict(version=VERSION,archive=str(OUT),file_count=len(files)+2,
                archive_sha256=hashlib.sha256(OUT.read_bytes()).hexdigest(),
                isolated_extraction_check='passed',post_check_manifest_sha256='all archived files unchanged',test_output=r.stdout+r.stderr,
                note='Verified in an extracted copy using the existing locked runtime, not a newly provisioned environment; no public upload occurred.')
OUT.with_suffix('.zip.sha256').write_text(sha256(OUT)+'\n',encoding='ascii')
(ROOT/'results/review_release_check.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
