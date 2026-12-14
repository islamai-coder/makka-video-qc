import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import changelog


class ChainTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.log = str(Path(self.dir.name) / 'changelog.jsonl')
        changelog.append('first change', actor='tester', path=self.log, ts='2026-12-14T00:00:00+00:00')
        changelog.append('second change', actor='tester', path=self.log, ts='2026-12-14T00:01:00+00:00')

    def tearDown(self):
        self.dir.cleanup()

    def lines(self):
        return Path(self.log).read_text(encoding='utf-8').splitlines()

    def write(self, lines):
        Path(self.log).write_text('\n'.join(lines) + '\n', encoding='utf-8')

    def test_two_entries_verify(self):
        self.assertEqual(changelog.verify(self.log), [])
        entries = [entry for _, entry in changelog.read_entries(self.log)[0]]
        self.assertEqual([e['seq'] for e in entries], [1, 2])
        self.assertEqual(entries[1]['prev'], entries[0]['hash'])
        self.assertEqual(entries[0]['prev'], changelog.GENESIS)

    def test_editing_the_first_entry_fails(self):
        lines = self.lines()
        first = json.loads(lines[0])
        first['note'] = 'something else'
        lines[0] = json.dumps(first, ensure_ascii=False, sort_keys=True)
        self.write(lines)
        errors = changelog.verify(self.log)
        self.assertTrue(errors)
        self.assertIn('was edited', ' '.join(errors))

    def test_rehashed_edit_still_breaks_the_link(self):
        lines = self.lines()
        first = json.loads(lines[0])
        first['note'] = 'something else'
        first['hash'] = changelog.entry_hash(first)
        lines[0] = json.dumps(first, ensure_ascii=False, sort_keys=True)
        self.write(lines)
        self.assertIn('does not link', ' '.join(changelog.verify(self.log)))

    def test_deleting_the_first_entry_fails(self):
        self.write(self.lines()[1:])
        self.assertTrue(changelog.verify(self.log))

    def test_deleting_the_newest_entry_fails(self):
        self.write(self.lines()[:1])
        self.assertIn('newest entries were removed', ' '.join(changelog.verify(self.log)))

    def test_append_refuses_a_broken_log(self):
        self.write([self.lines()[0].replace('first change', 'changed')])
        with self.assertRaises(SystemExit):
            changelog.append('third change', actor='tester', path=self.log)


if __name__ == '__main__':
    unittest.main()
