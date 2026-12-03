"""Detect stale payloads, altered manifests and unregistered release files."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

spec=importlib.util.spec_from_file_location('release_integrity',Path(__file__).resolve().parents[1]/'experiments/release_integrity.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)

class ReleaseIntegrityTests(unittest.TestCase):
    def test_integrity_and_each_failure_mode(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);data=root/'data.json';data.write_text('{}')
            manifest=root/'RELEASE_MANIFEST.json'
            manifest.write_text(json.dumps({'version':'test','files':module.inventory(root)}))
            sidecar=root/'RELEASE_MANIFEST.sha256';sidecar.write_text(module.sha256(manifest))
            before={p.name:p.read_bytes() for p in root.iterdir()}
            module.verify(root)
            self.assertEqual(before,{p.name:p.read_bytes() for p in root.iterdir()})
            data.write_text('{"changed":true}')
            with self.assertRaisesRegex(ValueError,'changed='):module.verify(root)
            data.write_text('{}');data.unlink()
            with self.assertRaisesRegex(ValueError,'missing='):module.verify(root)
            data.write_text('{}');extra=root/'unregistered.txt';extra.write_text('new')
            with self.assertRaisesRegex(ValueError,'extra='):module.verify(root)
            extra.unlink();manifest.write_text(manifest.read_text()+' ')
            with self.assertRaisesRegex(ValueError,'manifest SHA-256'):module.verify(root)
