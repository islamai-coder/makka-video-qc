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

Exit codes: 0 ok, 1 error, 2 out of date (--check).
"""

import argparse
import hashlib
import json
import os
import re
import sys

import qc
from publish_guard import PublishHold, export_shape, scan_outputs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data', 'checklist.json')
SOURCE_URL = 'https://files.instinct.com/ubjqwt45icd5'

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


def read_source(path):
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
            fix_ar, check_ar = props.get('fix_ar'), props.get('check_ar')
            if fix_ar and check_ar:
                # The page shows the repair lines inside the item's detail so the row
                # keeps its check circle; the repository keeps them as their own fields.
                block = 'الإصلاح: %s\nالتأكد: %s' % (fix_ar, check_ar)
                if not detail.endswith('\n\n' + block):
                    raise SystemExit('the repair block of %s does not match its fix_ar/check_ar' % node_id)
                detail = detail[:-len(block) - 2]
            seq += 1
            item = {'seq': seq, 'key': node_id, 'id': None, 'section': coll, 'stage': stage,
                    'priority': None, 'result_kind': 'PASS/FAIL', 'gate': None,
                    'gate_position': None, 'automated': False, 'text': title, 'detail': detail}
            if fix_ar and check_ar:
                item['fix_ar'] = fix_ar
                item['check_ar'] = check_ar
            m = TITLE_RE.fullmatch(title)
            if m:
                item['id'] = m.group(1).strip()
                item['priority'] = m.group(2)
                item['text'] = m.group(3)
            else:
                m = FLAG_RE.fullmatch(title)
                if m:
                    item['id'] = m.group(1)
                    item['result_kind'] = 'FLAG'
                    item['text'] = m.group(2)
                elif coll != 'refs':
                    raise SystemExit('cannot read the title of %s/%s: %r' % (coll, node_id, 'unrecognized format'))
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
                              it['text'], it['detail'], it.get('fix_ar', ''),
                              it.get('check_ar', '')]).encode())
    return h.hexdigest()


def merge_authored(old, generation, access, items):
    """Keep everything that is not the page's own content: stage notes, tools, glossary, constants."""
    by_key = {i['key']: i for i in old.get('items', [])}
    # The repair lines are authored in this repository, not on the page, so a
    # sync carries them over by key or they would be wiped on the next run.
    for it in items:
        for key in ('fix_ar', 'check_ar'):
            if by_key.get(it['key'], {}).get(key):
                it[key] = by_key[it['key']][key]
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
    p.add_argument('--check', action='store_true', help='exit 2 for safe drift, 1 for a publish hold')
    p.add_argument('--json', action='store_true')
    args = p.parse_args(argv)

    def hold(reason, findings=()):
        if args.json:
            print(json.dumps({'ok': False, 'status': 'publish_hold', 'reason': reason,
                              'findings': [dict(path=p, category=k, count=n)
                                           for p, k, n in findings]}, ensure_ascii=False))
        else:
            print('PUBLISH HOLD: ' + reason, file=sys.stderr)
            for path, category, count in findings:
                print('  %s: %s (%d)' % (path, category, count), file=sys.stderr)
        return 1

    if not args.source:
        p.error('give --from <export.json> or --from -')

    try:
        old = qc.load()
        payload = read_source(args.source)
        export_shape(payload, [section[0] for section in SECTIONS])
        if payload['url'] != SOURCE_URL:
            return hold('The export does not match the configured source.')
        generation, access, items = extract(payload)
        if generation < old['meta']['generation']:
            return hold('The export is older than the repository snapshot.')
        data = merge_authored(old, generation, access, items)
        schema_errors = qc.schema_validate(data, qc.load_json(qc.SCHEMA))
        if schema_errors:
            return hold('The candidate does not match the checklist schema (%d errors).' % len(schema_errors))
        errors, warnings = qc.validate(data)
        if errors or warnings:
            return hold('The candidate failed checklist validation (%d errors, %d warnings).'
                        % (len(errors), len(warnings)))
        rendered = qc.render_docs(data)
        findings, approved_references = scan_outputs(data, rendered)
        if findings:
            return hold('Unapproved material in the candidate. No files were changed.', findings)
    except PublishHold as e:
        return hold(str(e))
    except (Exception, SystemExit):
        return hold('Could not read, project, or render a valid checklist export.')

    new_hash = data['meta']['content_sha256']
    same = data == old

    if args.check:
        behind = not same
        if args.json:
            print(json.dumps({'in_sync': not behind, 'page_generation': generation,
                              'repo_generation': old['meta']['generation'],
                              'page_hash': new_hash, 'repo_hash': old['meta']['content_sha256'],
                              'approved_reference_spellings': approved_references, 'findings': []},
                             ensure_ascii=False, indent=2))
        else:
            print('repo generation %s / page generation %s' % (old['meta']['generation'], generation))
            print('Publish guard passed: %d approved reference spellings, 0 findings.' % approved_references)
            print('in sync' if not behind else 'BEHIND: the page changed, run the sync')
        return 2 if behind else 0

    from pathlib import Path
    outputs = rendered.copy()
    outputs['data/checklist.json'] = json.dumps(data, ensure_ascii=False, indent=2) + '\n'
    for rel, text in outputs.items():
        path = Path(ROOT, rel)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('w', encoding='utf-8', newline='\n') as stream:
            stream.write(text)

    if args.json:
        print(json.dumps({'synced': True, 'generation': generation, 'items': len(items),
                          'content_sha256': new_hash, 'changed': not same,
                          'approved_reference_spellings': approved_references, 'findings': []}, ensure_ascii=False, indent=2))
    else:
        print('synced: generation %s, %d items, %d automated'
              % (generation, len(items), len([i for i in items if i['automated']])))
        print('content_sha256 = %s' % new_hash)

    return 0


if __name__ == '__main__':
    sys.exit(main())
