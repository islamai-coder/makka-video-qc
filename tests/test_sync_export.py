import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import sync
from publish_guard import PublishHold, export_shape


def page_export(detail, fix='صلّح كذا', check='اتأكد من كذا', with_lines=True):
    nodes = {coll: {'type': 'Collection', 'props': {}, 'children': []} for coll, *_ in sync.SECTIONS}
    props = {'title': 'N1 · P0 · نص البند', 'detail': detail, 'done': False}
    if with_lines:
        props['fix_ar'] = fix
        props['check_ar'] = check
    nodes['item-1'] = {'type': 'Item', 'props': props, 'children': []}
    nodes['script']['children'] = ['item-1']
    nodes['root'] = {'type': 'Region', 'props': {}, 'children': []}
    return {'access': 'PRIVATE', 'generation': 31, 'url': sync.SOURCE_URL,
            'data': {'nodes': nodes, 'values': {}, 'seq': 1}}


class ExportTests(unittest.TestCase):
    def test_the_repair_block_leaves_the_detail(self):
        payload = page_export('تفصيل البند\n\nالإصلاح: صلّح كذا\nالتأكد: اتأكد من كذا')
        export_shape(payload, [coll for coll, *_ in sync.SECTIONS])
        _, _, items = sync.extract(payload)
        item = items[0]
        self.assertEqual(item['detail'], 'تفصيل البند')
        self.assertEqual(item['fix_ar'], 'صلّح كذا')
        self.assertEqual(item['check_ar'], 'اتأكد من كذا')

    def test_a_detail_that_disagrees_with_its_lines_is_refused(self):
        payload = page_export('تفصيل البند\n\nالإصلاح: حاجة تانية\nالتأكد: اتأكد من كذا')
        with self.assertRaises(SystemExit):
            sync.extract(payload)

    def test_items_without_repair_lines_still_read(self):
        payload = page_export('تفصيل البند', with_lines=False)
        export_shape(payload, [coll for coll, *_ in sync.SECTIONS])
        _, _, items = sync.extract(payload)
        self.assertEqual(items[0]['detail'], 'تفصيل البند')
        self.assertNotIn('fix_ar', items[0])

    def test_an_unknown_item_prop_is_still_refused(self):
        payload = page_export('تفصيل البند', with_lines=False)
        payload['data']['nodes']['item-1']['props']['surprise'] = 'x'
        with self.assertRaisesRegex(PublishHold, 'unexpected or missing fields'):
            export_shape(payload, [coll for coll, *_ in sync.SECTIONS])


if __name__ == '__main__':
    unittest.main()
