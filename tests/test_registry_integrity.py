import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import data_loader


class RegistryIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'jobs_global.json'
        self.patch = patch.object(data_loader, 'GLOBAL_FILE', self.path)
        self.patch.start()
        self.addCleanup(self.patch.stop)
        self.data = {'jobs': {'exemple': {'titre': 'Sécurité 🔐', 'postule': True}}, 'metadata': {}}

    def test_corruption_never_becomes_empty_database(self):
        for raw in [b'{"jobs":', b'{"jobs":"\xc3,"}', b'{"jobs":[]}']:
            with self.subTest(raw=raw):
                self.path.write_bytes(raw)
                with self.assertRaises(ValueError):
                    data_loader.load_jobs_global()
                with self.assertRaises(ValueError):
                    data_loader.save_jobs_global(copy.deepcopy(self.data))
                self.assertEqual(self.path.read_bytes(), raw)

    def test_unicode_round_trip_and_exact_backup(self):
        original = b'\xef\xbb\xbf' + json.dumps(self.data, ensure_ascii=False).encode('utf-8')
        self.path.write_bytes(original)
        updated = data_loader.load_jobs_global()
        updated['jobs']['nouvelle'] = {'titre': 'Audit conformité'}
        data_loader.save_jobs_global(updated)
        self.assertEqual(data_loader.load_jobs_global()['jobs'], updated['jobs'])
        self.assertEqual(next((self.path.parent / 'registry_backups').glob('*.json')).read_bytes(), original)
        self.assertFalse(list(self.path.parent.glob('*.registry.tmp')))

    def test_failed_replace_preserves_original(self):
        original = json.dumps(self.data).encode()
        self.path.write_bytes(original)
        with patch.object(data_loader.os, 'replace', side_effect=OSError('disk error')):
            with self.assertRaises(OSError):
                data_loader.save_jobs_global(copy.deepcopy(self.data))
        self.assertEqual(self.path.read_bytes(), original)
        self.assertFalse(list(self.path.parent.glob('*.registry.tmp')))

    def test_observed_concurrent_change_is_not_overwritten(self):
        self.path.write_text(json.dumps(self.data), encoding='utf-8')
        other = b'{"jobs":{"other":{}},"metadata":{}}'
        real_mkstemp = tempfile.mkstemp
        def interleave(**kwargs):
            self.path.write_bytes(other)
            return real_mkstemp(**kwargs)
        with patch.object(data_loader.tempfile, 'mkstemp', side_effect=interleave):
            with self.assertRaisesRegex(RuntimeError, 'concurrently'):
                data_loader.save_jobs_global(copy.deepcopy(self.data))
        self.assertEqual(self.path.read_bytes(), other)


if __name__ == '__main__':
    unittest.main()
