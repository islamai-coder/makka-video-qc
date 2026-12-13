#!/usr/bin/env python3
"""Makka Phone video QC checklist — validate the data file and run checks.

No dependencies. Python 3.8+.

    python3 tools/qc.py validate                  # check data/checklist.json
    python3 tools/qc.py run-sheet --stage 3       # run sheet for one stage
    python3 tools/qc.py run-sheet --gate clip     # the automated clip gate
    python3 tools/qc.py run-sheet --stage 5 --json
    python3 tools/qc.py build                     # regenerate the YAML mirror and docs/
    python3 tools/qc.py stats

The live page is the source of truth; this repository is generated from it.
"""

import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data', 'checklist.json')
YAML = os.path.join(ROOT, 'data', 'checklist.yaml')
DOCS = os.path.join(ROOT, 'docs')

PRIORITIES = ('P0', 'P1', 'P2')
RESULT_KINDS = ('PASS/FAIL', 'FLAG')
GATES = ('clip', 'export')


# ---------------------------------------------------------------- loading

def load():
    with open(DATA, encoding='utf-8') as f:
        return json.load(f)


def items_of(data, stage=None, section=None, gate=None, priority=None):
    out = []
    for it in data['items']:
        if stage is not None and it['stage'] != stage:
            continue
        if section is not None and it['section'] != section:
            continue
        if gate is not None and it['gate'] != gate:
            continue
        if priority is not None and it['priority'] != priority:
            continue
        out.append(it)
    return out


# ---------------------------------------------------------------- validate

def validate(data):
    errors = []
    warns = []

    c = data.get('checklist', {})
    for key in ('id', 'title_ar', 'source_url', 'generation', 'item_count',
                'section_count', 'stage_count', 'automated_item_count'):
        if key not in c:
            errors.append('checklist.%s is missing' % key)

    stages = data.get('stages', [])
    sections = data.get('sections', [])
    gates = data.get('gates', {})
    items = data.get('items', [])

    stage_ns = [s['n'] for s in stages]
    if sorted(stage_ns) != list(range(1, len(stages) + 1)):
        errors.append('stages must be numbered 1..%d, got %s' % (len(stages), stage_ns))

    section_ids = [s['id'] for s in sections]
    if len(set(section_ids)) != len(section_ids):
        errors.append('duplicate section ids')

    for s in sections:
        if s['stage'] is not None and s['stage'] not in stage_ns:
            errors.append('section %s points at unknown stage %r' % (s['id'], s['stage']))
        actual = len([i for i in items if i['section'] == s['id']])
        if s.get('item_count') != actual:
            errors.append('section %s declares %s items, has %d' % (s['id'], s.get('item_count'), actual))

    for n in stage_ns:
        declared = [s['id'] for s in sections if s['stage'] == n]
        listed = next(s for s in stages if s['n'] == n).get('sections', [])
        if declared != listed:
            errors.append('stage %d section list %s does not match sections table %s'
                          % (n, listed, declared))

    # items
    seen_ids, seen_keys, seen_seq = {}, {}, set()
    for it in items:
        for key in ('key', 'section', 'stage', 'priority', 'id', 'result_kind',
                    'gate', 'gate_position', 'automated', 'text', 'detail', 'seq'):
            if key not in it:
                errors.append('item %r missing field %s' % (it.get('key'), key))
                break
        else:
            if it['key'] in seen_keys:
                errors.append('duplicate key %r' % it['key'])
            seen_keys[it['key']] = True
            if it['seq'] in seen_seq:
                errors.append('duplicate seq %r' % it['seq'])
            seen_seq.add(it['seq'])
            if it['id']:
                if it['id'] in seen_ids:
                    errors.append('duplicate item id %r' % it['id'])
                seen_ids[it['id']] = it
            if it['section'] not in section_ids:
                errors.append('item %r in unknown section %r' % (it['key'], it['section']))
            if it['stage'] is not None and it['stage'] not in stage_ns:
                errors.append('item %r in unknown stage %r' % (it['key'], it['stage']))
            if it['priority'] is not None and it['priority'] not in PRIORITIES:
                errors.append('item %r bad priority %r' % (it['key'], it['priority']))
            if it['result_kind'] not in RESULT_KINDS:
                errors.append('item %r bad result_kind %r' % (it['key'], it['result_kind']))
            if it['gate'] is not None and it['gate'] not in GATES:
                errors.append('item %r bad gate %r' % (it['key'], it['gate']))
            if it['gate'] and not it['automated']:
                errors.append('item %r is gated but not marked automated' % it['key'])
            if it['automated'] and not it['gate']:
                errors.append('item %r is automated but in no gate' % it['key'])
            if not it['text'].strip():
                errors.append('item %r has empty text' % it['key'])
            if not it['detail'].strip():
                warns.append('item %r has empty detail' % it['key'])
            # item text must stay exactly as written on the live page:
            # no latin/ascii punctuation smuggled in, no trimming
            if it['text'] != it['text'].strip():
                errors.append('item %r text has leading/trailing whitespace' % it['key'])

    # gates must resolve to real, automated items, in order, with no gaps
    for name in GATES:
        gate = gates.get(name)
        if not gate:
            errors.append('gate %r missing' % name)
            continue
        listed = [e['id'] for e in gate['items']]
        if [e['position'] for e in gate['items']] != list(range(1, len(listed) + 1)):
            errors.append('gate %r positions are not 1..%d' % (name, len(listed)))
        for gid in listed:
            it = seen_ids.get(gid)
            if it is None:
                errors.append('gate %r references unknown item id %r' % (name, gid))
            elif it['gate'] != name:
                errors.append('gate %r lists %r, but the item is in gate %r' % (name, gid, it['gate']))
        automated_here = [i['id'] for i in items if i['gate'] == name]
        if sorted(listed) != sorted(automated_here):
            errors.append('gate %r list and items disagree: %s vs %s'
                          % (name, listed, automated_here))

    automated = [i for i in items if i['automated']]
    declared = c.get('automated_item_count')
    if declared is not None and declared != len(automated):
        errors.append('checklist.automated_item_count is %s, found %d' % (declared, len(automated)))
    if c.get('item_count') is not None and c['item_count'] != len(items):
        errors.append('checklist.item_count is %s, found %d' % (c['item_count'], len(items)))
    if c.get('section_count') is not None and c['section_count'] != len(sections):
        errors.append('checklist.section_count is %s, found %d' % (c['section_count'], len(sections)))
    if c.get('stage_count') is not None and c['stage_count'] != len(stages):
        errors.append('checklist.stage_count is %s, found %d' % (c['stage_count'], len(stages)))

    counts = {}
    for p in PRIORITIES:
        counts[p] = len([i for i in items if i['priority'] == p])
    if c.get('priority_counts') and c['priority_counts'] != counts:
        errors.append('checklist.priority_counts is %s, found %s' % (c['priority_counts'], counts))

    return errors, warns


# ---------------------------------------------------------------- run sheet

def gate_of(data, name):
    return data['gates'][name]


def run_sheet(data, stage=None, gate=None, section=None, priority=None, as_json=False):
    items = items_of(data, stage=stage, gate=gate, section=section, priority=priority)
    sections = [s for s in data['sections'] if section is None or s['id'] == section]
    if stage is not None:
        sections = [s for s in sections if s['stage'] == stage]

    if as_json:
        return json.dumps({
            'stage': stage,
            'gate': gate,
            'count': len(items),
            'items': [{'id': i['id'], 'key': i['key'], 'priority': i['priority'],
                       'section': i['section'], 'gate': i['gate'],
                       'result_kind': i['result_kind'], 'text': i['text']}
                      for i in items],
        }, ensure_ascii=False, indent=2)

    out = []
    if stage is not None:
        st = next(s for s in data['stages'] if s['n'] == stage)
        out.append('RUN SHEET · %s — %s' % (st['label_ar'], st['name_ar']))
        out.append('%d بند · %d قسم · %d آلي'
                   % (len(items), len([s for s in sections if items_of(data, section=s['id'])]),
                      len([i for i in items if i['automated']])))
        out.append('')
        if st['note_ar']:
            out.append(st['note_ar'])
            out.append('')
    elif gate is not None:
        g = gate_of(data, gate)
        out.append('RUN SHEET · %s — %d بند' % (g['label_ar'], len(g['items'])))
        out.append(g['when_ar'])
        out.append('')
    else:
        out.append('RUN SHEET · كل البنود — %d بند' % len(items))
        out.append('')

    for s in sections:
        rows = [i for i in items if i['section'] == s['id']]
        if not rows:
            continue
        out.append('## %s (%d)' % (s['name_ar'], len(rows)))
        if s['note_ar'] and stage is not None:
            out.append(s['note_ar'])
        for i in rows:
            marks = []
            if i['priority']:
                marks.append(i['priority'])
            if i['result_kind'] == 'FLAG':
                marks.append('FLAG')
            marks.append('آلي' if i['automated'] else 'بالعين')
            out.append('[ ] %-28s %s' % (i['id'] or '—', ' · '.join(marks) + ' — ' + i['text']))
        out.append('')

    automated = [i for i in items if i['automated']]
    if automated and gate is None:
        by_gate = {}
        for i in automated:
            by_gate.setdefault(i['gate'], []).append(i)
        out.append('## البوابات الآلية في الاختيار ده')
        for name in GATES:
            if name not in by_gate:
                continue
            g = gate_of(data, name)
            out.append('%s: %d بند — %s' % (g['label_ar'], len(by_gate[name]),
                                            ', '.join(i['id'] for i in by_gate[name])))
        out.append('')
    out.append('سجّل لكل بند PASS أو FAIL أو «مش مفحوص» مع السبب. أي FAIL في P0 بيوقف التسليم.')
    return '\n'.join(out)


# ---------------------------------------------------------------- build

def yval(v, indent):
    pad = ' ' * indent
    if isinstance(v, bool):
        return 'true' if v else 'false'
    if v is None:
        return 'null'
    if isinstance(v, (int, float)):
        return str(v)
    s = str(v)
    if '\n' in s:
        body = '\n'.join(pad + '  ' + ln if ln else '' for ln in s.split('\n'))
        return '|-\n' + body
    return json.dumps(s, ensure_ascii=False)


def yaml_dump(obj, indent=0):
    out = []
    pad = ' ' * indent
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, (dict, list)) and v:
                out.append('%s%s:' % (pad, k))
                out.append(yaml_dump(v, indent + 2))
            elif isinstance(v, (dict, list)):
                out.append('%s%s: %s' % (pad, k, '{}' if isinstance(v, dict) else '[]'))
            else:
                out.append('%s%s: %s' % (pad, k, yval(v, indent)))
    elif isinstance(obj, list):
        for v in obj:
            if isinstance(v, dict):
                first = True
                for k, vv in v.items():
                    prefix = '%s- %s: ' % (pad, k) if first else '%s  %s: ' % (pad, k)
                    if isinstance(vv, (dict, list)) and vv:
                        out.append(prefix.rstrip())
                        out.append(yaml_dump(vv, indent + 4))
                    elif isinstance(vv, (dict, list)):
                        out.append(prefix + ('{}' if isinstance(vv, dict) else '[]'))
                    else:
                        out.append(prefix + yval(vv, indent + 4))
                    first = False
            else:
                out.append('%s- %s' % (pad, yval(v, indent)))
    return '\n'.join(out)


HEADER = ('<!-- Generated from data/checklist.json by tools/qc.py build. Do not edit by hand. -->\n'
          '<!-- Source of truth: %s -->\n\n')


def item_md(it):
    if it['priority']:
        tag = it['priority']
    elif it['result_kind'] == 'FLAG':
        tag = 'FLAG'
    else:
        tag = ''
    head = '### ' + (it['id'] + ' · ' if it['id'] else '') + (tag + ' · ' if tag else '') + it['text']
    meta = []
    if it['gate']:
        meta.append('آلي · بوابة ' + ('الكليب' if it['gate'] == 'clip' else 'التصدير')
                    + ' · موضع %d' % it['gate_position'])
    else:
        meta.append('مراجعة بالعين')
    if it['result_kind'] == 'FLAG':
        meta.append('علامة مراجعة بشرية، مش FAIL آلي')
    return '\n'.join([head, '', '*' + ' · '.join(meta) + '*', '', it['detail'], ''])


def section_md(data, sec, rows, level='##'):
    parts = ['%s %s · %d بند' % (level, sec['name_ar'], len(rows)), '']
    if sec['note_ar']:
        parts += [sec['note_ar'], '']
    for it in rows:
        parts.append(item_md(it))
    return '\n'.join(parts) + '\n'


def render_docs(data):
    """Return {relative path: text} for every generated document."""
    files = {}
    src = data['checklist']['source_url']
    hdr = HEADER % src
    index = '[← الفهرس](../README.md)'

    for st in data['stages']:
        rows = items_of(data, stage=st['n'])
        out = [hdr, '# %s — %s' % (st['label_ar'], st['name_ar']), '']
        out.append('**%d بند في %d قسم.** %s · [البوابات الآلية](../docs/automated-gates.md)\n'
                   % (st['item_count'], len(st['sections']), index))
        out += [st['intro_ar'], '']
        if st['note_ar']:
            out += [st['note_ar'], '']
        out.append('---\n')
        for sid in st['sections']:
            sec = next(s for s in data['sections'] if s['id'] == sid)
            out.append(section_md(data, sec, items_of(data, section=sid)))
            out.append('---\n')
        files['docs/%s.md' % st['doc']] = '\n'.join(out)

    refs = [i for i in data['items'] if i['section'] == 'refs']
    if refs:
        out = [hdr, '# أماكن المرجعيات', '',
               '**%d صف: فين كل أصل ومرجع.** %s\n' % (len(refs), index),
               'قبل أي فيديو جديد، الأصل بيتلاقى هنا. أي حاجة ناقصة تتكتب بالنص، مش تتخمّن.\n', '---\n']
        for it in refs:
            out += ['### ' + it['text'], '', it['detail'], '']
        files['docs/references.md'] = '\n'.join(out)

    app = [i for i in data['items'] if i['section'] == 'appendix']
    if app:
        out = [hdr, '# ملحق: بنود الملحمة التاريخية', '',
               '**%d بنود.** البنود دي مش من طبائع ريلز الخدمات، فمش بتتفحص في الفيديوهات العادية. '
               'بتتفتح بس لو الفيلم تاريخي زي الملحمة. %s\n' % (len(app), index), '---\n']
        for it in app:
            out.append(item_md(it))
        files['docs/appendix.md'] = '\n'.join(out)

    by_id = {i['id']: i for i in data['items'] if i['id']}
    out = [hdr, '# البوابات الآلية', '', index + '\n',
           'البوابة اتقسمت اتنين عشان العيب يتمسك بدري: بوابة الكليب بتتقاس على كل كليب متولّد قبل توليد '
           'اللي بعده، وبوابة التصدير بتتقاس على الملف النهائي. الخرج جدول فيه رقم كل بند والحد والقياس '
           'والنتيجة: PASS أو FAIL أو «مش مفحوص» مع السبب.\n',
           'أي FAIL في P0 من أي بوابة بيوقف التسليم. ميزانية الوقت: ٢٠ دقيقة للبوابة الآلية + ١٠ دقايق للعين؛ '
           'اللي بيفوت الميزانية يتسجل «مش مفحوص»، مش يعدي على الفاضي.\n', '---\n']
    for name in GATES:
        g = data['gates'][name]
        out += ['## %s — %d بند' % (g['label_ar'], len(g['items'])), '', g['when_ar'], '',
                '| # | البند | الرقم | الدرجة | الحد / اللي بيتقاس |', '|---|---|---|---|---|']
        for e in g['items']:
            it = by_id[e['id']]
            out.append('| %d | %s | `%s` | %s | %s |'
                       % (e['position'], e['label'], e['id'], it['priority'] or 'FLAG', it['text']))
        out.append('')
    files['docs/automated-gates.md'] = '\n'.join(out)

    if data.get('constants'):
        out = [hdr, '# الثوابت اللي ما تتغيرش', '', index + '\n',
               'الأرقام دي متقاسة من الريل المعتمد، مش تقديرات. أي فيديو جديد يمشي عليها، ولو احتجنا نغير '
               'حاجة تتغير على الصفحة الحية الأول.\n',
               '| البند | القيمة |', '|---|---|']
        for row in data['constants']:
            out.append('| %s | %s |' % (row['label'], row['value']))
        if data.get('kit'):
            out += ['', '## كيت الثوابت — اللي بيتسلم مع كل مهمة فيديو', '']
            for i, k in enumerate(data['kit'], 1):
                out.append('%d. %s' % (i, k))
        files['docs/constants.md'] = '\n'.join(out) + '\n'

    c = data['checklist']
    yaml_text = ('# Makka Phone video QC checklist — machine-readable mirror of data/checklist.json\n'
                 '# Generated file. Do not edit by hand: change the live page, then regenerate.\n'
                 '# Source of truth: %s (generation %s)\n\n'
                 % (c['source_url'], c['generation'])
                 + yaml_dump(data) + '\n')
    files['data/checklist.yaml'] = yaml_text
    return files


def build(check=False):
    data = load()
    errors, warns = validate(data)
    if errors:
        for e in errors:
            print('ERROR ' + e)
        print('\n%d error(s): not writing anything.' % len(errors))
        return 1
    files = render_docs(data)
    changed = []
    for rel, text in files.items():
        path = os.path.join(ROOT, rel)
        old = None
        if os.path.exists(path):
            with open(path, encoding='utf-8') as f:
                old = f.read()
        if old == text:
            continue
        changed.append(rel)
        if not check:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(text)
    if check:
        if changed:
            print('generated files are stale, run: python3 tools/qc.py build')
            for rel in changed:
                print('  ' + rel)
            return 1
        print('generated files are up to date (%d files)' % len(files))
        return 0
    if changed:
        print('wrote %d file(s):' % len(changed))
        for rel in changed:
            print('  ' + rel)
    else:
        print('already up to date (%d files)' % len(files))
    return 0


# ---------------------------------------------------------------- main

def stats(data):
    c = data['checklist']
    out = ['%s — generation %s (%s)' % (c['title_ar'], c['generation'], c['generated_at']),
           '  البنود: %d في %d قسم و%d مراحل' % (c['item_count'], c['section_count'], c['stage_count']),
           '  الدرجات: ' + ' · '.join('%s=%s' % (k, v) for k, v in c['priority_counts'].items()),
           '  البوابات الآلية: %d' % c['automated_item_count']]
    for st in data['stages']:
        out.append('  %d. %-18s %3d بند' % (st['n'], st['name_ar'], st['item_count']))
    for name in GATES:
        g = data['gates'][name]
        out.append('  %s: %d بند' % (g['label_ar'], len(g['items'])))
    return '\n'.join(out)


def main(argv=None):
    p = argparse.ArgumentParser(description='Makka Phone video QC checklist')
    sub = p.add_subparsers(dest='cmd')

    sub.add_parser('validate', help='check data/checklist.json for structural errors')
    sub.add_parser('stats', help='print counts')

    rs = sub.add_parser('run-sheet', help='print a checkable run sheet')
    rs.add_argument('--stage', type=int, help='stage number 1-6')
    rs.add_argument('--section', help='section id, e.g. edit-sound')
    rs.add_argument('--gate', choices=GATES, help='only the items of one automated gate')
    rs.add_argument('--priority', choices=PRIORITIES, help='only P0, P1 or P2')
    rs.add_argument('--json', action='store_true', help='machine-readable output')

    b = sub.add_parser('build', help='regenerate data/checklist.yaml and docs/ from the data')
    b.add_argument('--check', action='store_true', help='fail if generated files are stale')

    args = p.parse_args(argv)
    data = load()

    if args.cmd == 'validate':
        errors, warns = validate(data)
        for w in warns:
            print('warn  ' + w)
        for e in errors:
            print('ERROR ' + e)
        if errors:
            print('\n%d error(s)' % len(errors))
            return 1
        print('ok: %d items, %d sections, %d stages, %d automated'
              % (len(data['items']), len(data['sections']), len(data['stages']),
                 len([i for i in data['items'] if i['automated']])))
        return 0

    if args.cmd == 'stats':
        print(stats(data))
        return 0

    if args.cmd == 'run-sheet':
        if args.stage is not None and args.stage not in [s['n'] for s in data['stages']]:
            print('no such stage: %s' % args.stage)
            return 2
        if args.section is not None and args.section not in [s['id'] for s in data['sections']]:
            print('no such section: %s' % args.section)
            return 2
        print(run_sheet(data, stage=args.stage, gate=args.gate, section=args.section,
                        priority=args.priority, as_json=args.json))
        return 0

    if args.cmd == 'build':
        return build(check=args.check)

    p.print_help()
    return 0


if __name__ == '__main__':
    sys.exit(main())
