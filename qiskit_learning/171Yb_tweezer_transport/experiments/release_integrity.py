"""Read-only byte and inventory verification for a frozen review release."""
import hashlib
import json
from pathlib import Path

EXCLUDED_NAMES={'RELEASE_MANIFEST.json','RELEASE_MANIFEST.sha256','review_release_check.json'}

def included(root, path):
    rel=path.relative_to(root)
    if any(x in {'__pycache__','.git','.venv','revision_history','typeset_checks'}
           or x.startswith('major_revision_archive_') for x in rel.parts):
        return False
    return path.suffix.lower() not in {'.zip','.html','.aux','.log','.out','.synctex','.pyc','.pdf','.xdv'} and path.name not in EXCLUDED_NAMES

def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def inventory(root):
    return {p.relative_to(root).as_posix():sha256(p)
            for p in sorted(root.rglob('*')) if p.is_file() and included(root,p)}

def verify(root):
    root=Path(root).resolve()
    manifest_path=root/'RELEASE_MANIFEST.json'
    expected=(root/'RELEASE_MANIFEST.sha256').read_text(encoding='ascii').strip()
    if sha256(manifest_path)!=expected:
        raise ValueError('Release manifest SHA-256 mismatch')
    manifest=json.loads(manifest_path.read_text(encoding='utf-8'))
    recorded=manifest['files']
    for name in recorded:
        target=(root/name).resolve()
        if not target.is_relative_to(root) or name!=target.relative_to(root).as_posix():
            raise ValueError('Invalid manifest path: '+name)
    actual=inventory(root)
    if actual!=recorded:
        missing=sorted(set(recorded)-set(actual))
        extra=sorted(set(actual)-set(recorded))
        changed=sorted(k for k in actual.keys() & recorded.keys() if actual[k]!=recorded[k])
        raise ValueError(f'Release inventory mismatch: missing={missing}, extra={extra}, changed={changed}')
    return manifest

if __name__=='__main__':
    result=verify(Path(__file__).resolve().parents[1])
    print(f"Manifest and {len(result['files'])} file SHA-256 values verified ({result['version']}).")
