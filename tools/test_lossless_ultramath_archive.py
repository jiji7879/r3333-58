import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('lossless_archive_test_target',
                                               ROOT / 'tools/lossless_ultramath_archive.py')
archive = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(archive)


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.root = ROOT / '.scratch' / 'archive-tool-fixtures'
        self.root.mkdir(exist_ok=True)
        self.source = ROOT / '.ultramath' / 'smtree-test-fixture'
        self.bundle = archive.STORE / self.source.name
        self.replay = ROOT / '.scratch' / 'ultramath-archive-replays' / self.source.name
        for p in (self.source, self.bundle, self.replay):
            if p.exists():
                shutil.rmtree(p)
        (self.source / 'proofs').mkdir(parents=True)
        (self.source / 'report.md').write_text('# fixture report\n')
        (self.source / 'proofs' / 'case.cnf').write_text(
            'p cnf 2 4\n1 2 0\n-1 2 0\n1 -2 0\n-1 -2 0\n')
        (self.source / 'proofs' / 'case.drat').write_text('2 0\n-2 0\n0\n')
        (self.source / 'proofs' / 'old-link').symlink_to('case.drat')
        (self.source / 'empty').mkdir()
        archive.os.chmod(self.source / 'report.md', 0o640)

    def tearDown(self):
        for p in (self.source, self.bundle, self.replay):
            if p.exists():
                shutil.rmtree(p)

    def build(self):
        records = archive.scan(self.source)
        self.bundle.mkdir(parents=True)
        archive.write_manifest(self.source, records, self.bundle / 'manifest.jsonl.gz')
        archive.create_archive(self.source, self.bundle)

    def test_all_bytes_metadata_and_symlinks_verified(self):
        self.build()
        result = archive.verify_archive(self.source, self.bundle)
        self.assertEqual(result['file_count'], 3)
        self.assertEqual(result['directory_count'], 3)
        self.assertEqual(result['symlink_count'], 1)
        self.assertEqual(result['entries_stream_verified'], 7)
        _, records = archive.load_manifest(self.bundle)
        seen = archive.stream_archive(self.bundle)
        for name, row in records.items():
            if row['type'] == 'file':
                self.assertEqual(seen[name]['sha256'], row['sha256'])
            elif row['type'] == 'symlink':
                self.assertEqual(seen[name]['target'], 'case.drat')

    def test_corruption_and_changed_source_are_refused(self):
        self.build()
        path = self.bundle / f'{self.source.name}.tar.zst'
        with path.open('r+b') as f:
            f.seek(-5, 2)
            old = f.read(1)
            f.seek(-1, 2)
            f.write(bytes([old[0] ^ 1]))
        with self.assertRaises(Exception):
            archive.verify_archive(self.source, self.bundle)
        # Actual truncation, not merely a different filename.
        before = path.read_bytes()[-1]
        with path.open('r+b') as f:
            f.seek(-1, 2)
            f.write(bytes([before ^ 1]))

    def test_actual_drat_replay_then_prune(self):
        self.build()
        archive.verify_archive(self.source, self.bundle)
        archive.replay_proof(self.source, self.bundle, 'proofs/case.cnf', 'proofs/case.drat',
                             '.ultramath/smx2ohdb1/m6/bin/drat-trim')
        archive.retire_source(self.source, self.bundle)
        self.assertFalse(self.source.exists())
        self.assertTrue(archive.verify_archive(self.source, self.bundle)['streamed_file_hashes_match'])
        self.assertIn('s VERIFIED', (self.bundle / 'drat-replay.log').read_text().splitlines())
        replay = json.loads((self.bundle / 'drat-replay.json').read_text())
        self.assertFalse(replay['warnings_option_used'])
        self.assertEqual(replay['exit'], 0)

    def test_unindexed_source_file_blocks_pruning(self):
        self.build()
        archive.verify_archive(self.source, self.bundle)
        archive.replay_proof(self.source, self.bundle, 'proofs/case.cnf', 'proofs/case.drat',
                             '.ultramath/smx2ohdb1/m6/bin/drat-trim')
        (self.source / 'new-live-work.txt').write_text('do not lose me\n')
        with self.assertRaisesRegex(RuntimeError, 'membership changed'):
            archive.retire_source(self.source, self.bundle)
        self.assertEqual((self.source / 'new-live-work.txt').read_text(), 'do not lose me\n')
        self.assertTrue((self.source / 'proofs' / 'case.drat').exists())

    def test_equal_length_changed_source_blocks_pruning(self):
        self.build()
        archive.verify_archive(self.source, self.bundle)
        archive.replay_proof(self.source, self.bundle, 'proofs/case.cnf', 'proofs/case.drat',
                             '.ultramath/smx2ohdb1/m6/bin/drat-trim')
        original = self.source / 'proofs' / 'case.drat'
        before = original.read_bytes()
        old_metadata = original.stat()
        old_digest = hashlib.sha256(before).hexdigest()
        changed = b'1'.join(before.rsplit(b'0', 1))
        original.write_bytes(changed)
        archive.os.utime(original, ns=(old_metadata.st_atime_ns, old_metadata.st_mtime_ns))
        self.assertEqual(len(changed), len(before))
        self.assertNotEqual(hashlib.sha256(changed).hexdigest(), old_digest)
        with self.assertRaisesRegex(RuntimeError, 'source sha256 changed'):
            archive.retire_source(self.source, self.bundle)
        self.assertEqual(original.read_bytes(), changed)


if __name__ == '__main__':
    unittest.main(verbosity=2)
