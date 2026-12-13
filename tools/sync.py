#!/usr/bin/env python3
"""Sync data/checklist.json from the live checklist page, then rebuild everything.

The live page is the source of truth. This script is the bridge: it reads the
page's own export, rebuilds the data file with the page's structure, order and
numbering, keeps the Arabic item text verbatim, and re-runs the build so the
docs, the YAML mirror and the glossary follow the page.

    # from an export of the live page (what the platform's own file reader gives you)
    python3 tools/sync.py --from page-export.json

    # same, from stdin
    cat page-export.json | python3 tools/sync.py --from -

    # is the repo behind the page?
    python3 tools/sync.py --check --from page-export.json     # exit 0 = in sync, 2 = behind

    # fetch it yourself over the Files API (needs INSTINCT_FILES_TOKEN)
    INSTINCT_FILES_TOKEN=... python3 tools/sync.py --api --file-id ubjqwt45icd5

    # after editing data/checklist.json by hand: recompute the drift hash only
    python3 tools/sync.py --resign

Exit codes: 0 ok, 1 error, 2 out of date (--check).
"""

import argparse
import hashlib
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data', 'checklist.json')
SOURCE_URL = 'https://files.instinct.com/ubjqwt45icd5'
API_BASE = os.environ.get('INSTINCT_API_BASE', 'https://api.instinct.com/-/api')

# The page's structure: collection id -> (stage, Arabic section name, English slug, Arabic label)
SECTIONS = [
    ('script',      1, 'السكريبت',                'script',         'قسم السكريبت · ١٥ بند · القايمة الكاملة'),
    ('pre',         1, 'قبل أي كريديت',           'pre-credit',     'قبل أي كريديت · ١٩ بند · القايمة الكاملة'),
    ('workflow',    1, 'خطوة شغل قبل التوليد',    'workflow',       'خطوة شغل قبل التوليد · بند واحد'),
    ('stills',      1, 'فحص الستيلز والمفرزات',   'stills',         'فحص الستيلز والمفرزات · ١٤ بند · القايمة الكاملة'),
    ('muse-prompt', 2, 'قواعد برومبت Muse',       'muse-prompt',    'قواعد برومبت Muse · ١٤ بند · القايمة الكاملة'),
    ('hook',        2, 'الخطاف',                  'hook',           'الخطاف · ٦ بنود · القايمة الكاملة'),
    ('shot',        2, 'بعد التوليد، لكل لقطة',   'shot',           'بعد التوليد، لكل لقطة · ١٤ بند · القايمة الكاملة'),
    ('directing',   2, 'الإخراج والزوايا',        'directing',      'الإخراج والزوايا · ٢١ بند · القايمة الكاملة'),
    ('performance', 2, 'الأداء والتعبير',         'performance',    'الأداء والتعبير · ٨ بنود · القايمة الكاملة'),
    ('filming',     2, 'التصوير بالموبايل',       'filming',        'التصوير بالموبايل · ٩ بنود · القايمة الكاملة'),
    ('edit-sound',  3, 'الصوت',                   'sound',          'الصوت · ١٧ بند · القايمة الكاملة'),
    ('edit-text',   4, 'النص والجرافيك',          'text-graphics',  'النص والجرافيك · ٣٠ بند · القايمة الكاملة'),
    ('edit-pace',   4, 'الإيقاع والتجميع',        'pacing',         'الإيقاع والتجميع · ٩ بنود · القايمة الكاملة'),
    ('final',       5, 'التصدير النهائي',         'export',         'التصدير النهائي · ٢٩ بند · القايمة الكاملة'),
    ('publish',     6, 'قبل النشر والجدولة',      'publish',        'قبل النشر والجدولة · ١٠ بنود · القايمة الكاملة'),
    ('refs',        None, 'أماكن المرجعيات',      'references',     'أماكن المرجعيات'),
    ('appendix',    None, 'ملحق: بنود الملحمة التاريخية', 'appendix', 'ملحق · بنود الملحمة التاريخية'),
]
STAGES = [
    (1, 'السكريبت', 'Script', 'script', 'stage-1-script'),
    (2, 'التوليد والتصوير', 'Generation and filming', 'generation-filming', 'stage-2-generation-filming'),
    (3, 'الصوت', 'Voice', 'voice', 'stage-3-voice'),
    (4, 'النص والجرافيك', 'Text and graphics', 'text-graphics', 'stage-4-text-graphics'),
    (5, 'التصدير', 'Export', 'export', 'stage-5-export'),
    (6, 'النشر', 'Publishing', 'publish', 'stage-6-publish'),
]
GATE_CLIP = ['58', 'N13', '65', 'N77', 'N6', 'N7', '66', '67', '22', 'N14', '38', '37', 'N5', '57',
             'N11', 'N12', 'N10']
GATE_EXPORT = ['N75', 'N76', '47', '36', '68', 'N1', 'N4', 'N9', 'N79', 'N8', '81']
SECTION_EN = {
    'script': 'Script', 'pre': 'Before any credit', 'workflow': 'Workflow step',
    'stills': 'Stills and cutouts', 'muse-prompt': 'Muse prompt rules', 'hook': 'Hook',
    'shot': 'Per shot, after generation', 'directing': 'Directing and angles',
    'performance': 'Performance and expression', 'filming': 'Phone filming',
    'edit-sound': 'Sound', 'edit-text': 'Text and graphics', 'edit-pace': 'Pacing and assembly',
    'final': 'Final export', 'publish': 'Before publishing',
    'refs': 'Reference locations', 'appendix': 'Epic-film appendix',
}
TITLE_RE = re.compile(r'^([^·]+?) · (P[012]) · (.*)$')
FLAG_RE = re.compile(r'^(N\d+) · FLAG · (.*)$')


def read_source(path=None, file_id=None, api=False):
    if api:
        token = os.environ.get('INSTINCT_FILES_TOKEN')
        if not token:
            raise SystemExit('--api needs INSTINCT_FILES_TOKEN in the environment')
        url = '%s/files/%s' % (API_BASE.rstrip('/'), file_id)
        req = urllib.request.Request(url, headers={'Authorization': 'Bearer ' + token,
                                                   'Accept': 'application/json'})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    if path in (None, '-'):
        return json.load(sys.stdin)
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def extract(payload):
    """Turn the page export into items, stages, sections and gate membership."""
    if 'data' not in payload or 'nodes' not in payload.get('data', {}):
        raise SystemExit('this does not look like a page export: expected data.nodes')
    nodes = payload['data']['nodes']
    generation = int(payload.get('generation') or 0)
    access = payload.get('access') or 'UNKNOWN'

    gate_of = {}
    for pos, gid in enumerate(GATE_CLIP, 1):
        gate_of[gid] = ('clip', pos)
    for pos, gid in enumerate(GATE_EXPORT, 1):
        gate_of[gid] = ('export', pos)

    items, seq = [], 0
    for coll, stage, name_ar, slug, label_ar in SECTIONS:
        if coll not in nodes:
            raise SystemExit('section %r is missing from the page export' % coll)
        for node_id in nodes[coll]['children']:
            node = nodes[node_id]
            if node.get('type') != 'Item':
                continue
            props = node.get('props', {})
            title = props.get('title', '')
            detail = props.get('detail', '')
            seq += 1
            item = {'seq': seq, 'key': node_id, 'id': None, 'section': coll, 'stage': stage,
                    'priority': None, 'result_kind': 'PASS/FAIL', 'gate': None,
                    'gate_position': None, 'automated': False, 'text': title, 'detail': detail}
            m = TITLE_RE.match(title)
            if m:
                item['id'] = m.group(1).strip()
                item['priority'] = m.group(2)
                item['text'] = m.group(3).strip()
            else:
                m = FLAG_RE.match(title)
                if m:
                    item['id'] = m.group(1)
                    item['result_kind'] = 'FLAG'
                    item['text'] = m.group(2).strip()
                elif coll != 'refs':
                    raise SystemExit('cannot read the title of %s/%s: %r' % (coll, node_id, title[:60]))
            if item['id'] in gate_of:
                item['gate'], item['gate_position'] = gate_of[item['id']]
                item['automated'] = True
            items.append(item)
    return generation, access, items


def content_hash(generation, items):
    h = hashlib.sha256()
    h.update(str(generation).encode())
    for it in items:
        h.update('\x1f'.join([it['key'], it['id'] or '', it['section'], str(it['stage']),
                              it['priority'] or '', it['result_kind'], it['gate'] or '',
                              str(it['gate_position'] or ''), '1' if it['automated'] else '0',
                              it['text'], it['detail']]).encode())
    return h.hexdigest()


def merge_authored(old, generation, access, items):
    """Keep everything that is not the page's own content: stage notes, tools, glossary, constants."""
    by_key = {i['key']: i for i in old.get('items', [])}
    old_stages = {s['n']: s for s in old.get('stages', [])}
    old_sections = {s['id']: s for s in old.get('sections', [])}
    old_tools = {}
    for name, gate in old.get('gates', {}).items():
        for e in gate.get('items', []):
            if e.get('tool'):
                old_tools[e['id']] = e['tool']

    counts = {p: len([i for i in items if i['priority'] == p]) for p in ('P0', 'P1', 'P2')}
    stages = []
    for n, name_ar, name_en, slug, doc in STAGES:
        prev = old_stages.get(n, {})
        stages.append({
            'n': n, 'name_ar': name_ar, 'name_en': name_en, 'slug': slug, 'doc': doc,
            'label_ar': prev.get('label_ar') or 'المرحلة %d من %d' % (n, len(STAGES)),
            'intro_ar': prev.get('intro_ar', ''),
            'note_ar': prev.get('note_ar', ''),
            'what_ar': prev.get('what_ar', ''),
            'gate_ar': prev.get('gate_ar', ''),
            'closes_when_ar': prev.get('closes_when_ar', ''),
            'example_ar': prev.get('example_ar', ''),
            'item_count': len([i for i in items if i['stage'] == n]),
            'sections': [c for c, s, *_ in SECTIONS if s == n],
        })
    sections = []
    for coll, stage, name_ar, slug, label_ar in SECTIONS:
        sections.append({'id': coll, 'stage': stage, 'name_ar': name_ar,
                         'name_en': SECTION_EN[coll], 'slug': slug,
                         'label_ar': old_sections.get(coll, {}).get('label_ar', label_ar),
                         'note_ar': old_sections.get(coll, {}).get('note_ar', ''),
                         'item_count': len([i for i in items if i['section'] == coll])})

    gates = {}
    for name, ids in (('clip', GATE_CLIP), ('export', GATE_EXPORT)):
        old_gate = old.get('gates', {}).get(name, {})
        gates[name] = {
            'label_ar': old_gate.get('label_ar') or ('بوابة الكليب' if name == 'clip' else 'بوابة التصدير'),
            'label_en': old_gate.get('label_en') or ('Clip gate' if name == 'clip' else 'Export gate'),
            'when_ar': old_gate.get('when_ar', ''),
            'when_en': old_gate.get('when_en', ''),
            'items': [{'position': pos, 'id': gid, 'label_ar': '', 'tool': old_tools.get(gid, '')}
                      for pos, gid in enumerate(ids, 1)],
        }
        # keep each gate item's own short Arabic label from the old data
        old_items = {e['id']: e for e in old_gate.get('items', [])}
        for e in gates[name]['items']:
            src = old_items.get(e['id'], {})
            e['label_ar'] = src.get('label_ar') or e['label_ar']
            e['tool'] = src.get('tool') or e['tool']

    meta = dict(old.get('meta', {}))
    meta.update({'generation': generation, 'generated_at': old['meta']['generated_at'],
                 'source_url': SOURCE_URL, 'source_access': access,
                 'content_sha256': content_hash(generation, items)})
    meta.setdefault('source_name', 'Makka Phone video checklist (live page)')

    checklist = dict(old.get('checklist', {}))
    checklist.update({'generation': generation, 'generated_at': old['checklist']['generated_at'],
                      'item_count': len(items), 'section_count': len(sections),
                      'stage_count': len(stages),
                      'automated_item_count': len([i for i in items if i['automated']]),
                      'priority_counts': counts})

    data = {'schema_version': old.get('schema_version', '1.1.0'), 'meta': meta, 'checklist': checklist,
            'stages': stages, 'sections': sections, 'gates': gates,
            'glossary': old.get('glossary', []), 'constants': old.get('constants', []),
            'kit': old.get('kit', []), 'history': old.get('history', []), 'items': items}
    return data


def main(argv=None):
    p = argparse.ArgumentParser(description='Sync the repo with the live checklist page')
    p.add_argument('--from', dest='source', help='page export JSON (path, or - for stdin)')
    p.add_argument('--api', action='store_true', help='fetch from the Files API using INSTINCT_FILES_TOKEN')
    p.add_argument('--file-id', help='File id for --api, e.g. ubjqwt45icd5')
    p.add_argument('--check', action='store_true', help='exit 2 when the repo is behind the page')
    p.add_argument('--resign', action='store_true', help='only recompute meta.content_sha256')
    p.add_argument('--no-build', action='store_true', help='do not rebuild docs after syncing')
    p.add_argument('--json', action='store_true')
    args = p.parse_args(argv)

    old = json.load(open(DATA, encoding='utf-8'))

    if args.resign:
        old['meta']['content_sha256'] = content_hash(old['meta']['generation'], old['items'])
        json.dump(old, open(DATA, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
        open(DATA, 'a', encoding='utf-8').write('\n')
        print('content_sha256 = %s' % old['meta']['content_sha256'])
        return 0

    if not args.api and not args.source:
        p.error('give --from <export.json> or --api --file-id <id>')

    payload = read_source(args.source, args.file_id, args.api)
    generation, access, items = extract(payload)
    new_hash = content_hash(generation, items)
    same = (generation == old['meta']['generation'] and new_hash == old['meta']['content_sha256'])

    if args.check:
        behind = not same
        if args.json:
            print(json.dumps({'in_sync': not behind, 'page_generation': generation,
                              'repo_generation': old['meta']['generation'],
                              'page_hash': new_hash, 'repo_hash': old['meta']['content_sha256']},
                             ensure_ascii=False, indent=2))
        else:
            print('repo generation %s / page generation %s' % (old['meta']['generation'], generation))
            print('in sync' if not behind else 'BEHIND: the page changed, run the sync')
        return 2 if behind else 0

    data = merge_authored(old, generation, access, items)
    json.dump(data, open(DATA, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    open(DATA, 'a', encoding='utf-8').write('\n')

    if args.json:
        print(json.dumps({'synced': True, 'generation': generation, 'items': len(items),
                          'content_sha256': new_hash, 'changed': not same}, ensure_ascii=False, indent=2))
    else:
        print('synced: generation %s, %d items, %d automated'
              % (generation, len(items), len([i for i in items if i['automated']])))
        print('content_sha256 = %s' % new_hash)

    if not args.no_build:
        sys.path.insert(0, os.path.join(ROOT, 'tools'))
        import qc
        code = qc.build()
        if code:
            return code
    return 0


if __name__ == '__main__':
    sys.exit(main())
