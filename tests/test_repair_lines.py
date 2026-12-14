import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import qc
import sync


class RepairLineTests(unittest.TestCase):
    def test_a_sync_keeps_the_repair_lines(self):
        old = {'meta': {'generated_at': '2026-12-13'}, 'checklist': {'generated_at': '2026-12-13'},
               'items': [{'key': 'k1', 'fix_ar': 'صلّح كذا', 'check_ar': 'اتأكد من كذا'}],
               'stages': [], 'sections': [], 'gates': {}}
        items = [{'seq': 1, 'key': 'k1', 'id': 'N1', 'section': 'script', 'stage': 1, 'priority': 'P0',
                  'result_kind': 'PASS/FAIL', 'gate': None, 'gate_position': None, 'automated': False,
                  'text': 't', 'detail': 'd'}]
        data = sync.merge_authored(old, 30, 'PRIVATE', items)
        self.assertEqual(data['items'][0]['fix_ar'], 'صلّح كذا')
        self.assertEqual(data['items'][0]['check_ar'], 'اتأكد من كذا')

    def test_the_content_hash_covers_the_repair_lines(self):
        data = qc.load()
        before = qc.content_hash(data)
        data['items'][0]['fix_ar'] = (data['items'][0].get('fix_ar') or '') + ' زيادة'
        self.assertNotEqual(before, qc.content_hash(data))

    def test_every_p0_item_has_both_lines(self):
        for it in qc.load()['items']:
            if it['priority'] == 'P0' and it['id'] not in ('N45', 'N46', 'N47', 'N48', 'N58', 'N60',
                                                           'N55', 'N97', 'N143', '35', 'N148'):
                with self.subTest(item=it['id']):
                    self.assertTrue(it.get('fix_ar'))
                    self.assertTrue(it.get('check_ar'))

    def test_the_two_lines_always_come_together(self):
        for it in qc.load()['items']:
            with self.subTest(item=it['id']):
                self.assertEqual(bool(it.get('fix_ar')), bool(it.get('check_ar')))


if __name__ == '__main__':
    unittest.main()
