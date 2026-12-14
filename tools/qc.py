#!/usr/bin/env python3
"""Makka Phone video QC checklist - validate the data, run checks, rebuild the docs.

Python 3.8+, standard library only. Nothing to install.

    python3 tools/qc.py validate                     # schema + structural checks
    python3 tools/qc.py stats                        # counts
    python3 tools/qc.py run-sheet --stage 3          # run sheet for one stage
    python3 tools/qc.py run-sheet --gate clip        # the automated clip gate
    python3 tools/qc.py run-sheet --stage 5 --results examples/stage-5-export.results.example.json
    python3 tools/qc.py check-item --id N44          # one item, in full
    python3 tools/qc.py check-item --id N44 --result FAIL --note "..." --out results.jsonl
    python3 tools/qc.py build                        # rebuild YAML mirror + docs + glossary
    python3 tools/qc.py build --check                # fail if generated files are stale

Every command takes --json for machine-readable output.
The live page is the source of truth; this repository is generated from it.
Arabic item text is the checklist's only wording and is never translated.
"""

import argparse
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data', 'checklist.json')
SCHEMA = os.path.join(ROOT, 'schema', 'checklist.schema.json')
DOCS = os.path.join(ROOT, 'docs')

PRIORITIES = ('P0', 'P1', 'P2')
RESULT_KINDS = ('PASS/FAIL', 'FLAG')
GATES = ('clip', 'export')
RESULTS = ('PASS', 'FAIL', 'SKIP', 'NOT-CHECKED', 'FLAG')


# ----------------------------------------------------------------- loading

def load(path=DATA):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def load_json(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


# --------------------------------------------------- schema (JSON Schema subset)
#
# Supported keywords: type, required, properties, additionalProperties(false),
# items, enum, const, pattern, minimum, maximum, minLength, minItems, $ref.
# Anything else in the schema file is ignored, and `qc.py validate` says so once
# if the schema uses a keyword this validator does not implement.

SUPPORTED = {'type', 'required', 'properties', 'additionalProperties', 'items', 'enum',
             'const', 'pattern', 'minimum', 'maximum', 'minLength', 'minItems', '$ref',
             '$defs', '$schema', '$id', 'title', 'description', 'definitions'}


def schema_validate(instance, schema, root=None, path='$'):
    root = root if root is not None else schema
    errors = []

    if '$ref' in schema:
        ref = schema['$ref']
        if not ref.startswith('#/'):
            return ['%s: unsupported $ref %s' % (path, ref)]
        target = root
        for part in ref[2:].split('/'):
            target = target.get(part, {})
        return schema_validate(instance, target, root, path)

    if 'const' in schema and instance != schema['const']:
        errors.append('%s: must be %r, got %r' % (path, schema['const'], instance))

    if 'enum' in schema and instance not in schema['enum']:
        errors.append('%s: %r is not one of %s' % (path, instance, schema['enum']))

    if 'type' in schema:
        types = schema['type'] if isinstance(schema['type'], list) else [schema['type']]
        if not _type_ok(instance, types):
            errors.append('%s: expected %s, got %s' % (path, '|'.join(types), _json_type(instance)))
            return errors

    if isinstance(instance, str):
        if 'minLength' in schema and len(instance) < schema['minLength']:
            errors.append('%s: shorter than %d characters' % (path, schema['minLength']))
        if 'pattern' in schema and not re.search(schema['pattern'], instance):
            errors.append('%s: %r does not match %s' % (path, instance[:60], schema['pattern']))

    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if 'minimum' in schema and instance < schema['minimum']:
            errors.append('%s: %r is below the minimum %r' % (path, instance, schema['minimum']))
        if 'maximum' in schema and instance > schema['maximum']:
            errors.append('%s: %r is above the maximum %r' % (path, instance, schema['maximum']))

    if isinstance(instance, list):
        if 'minItems' in schema and len(instance) < schema['minItems']:
            errors.append('%s: needs at least %d entries, has %d' % (path, schema['minItems'], len(instance)))
        if 'items' in schema:
            for i, item in enumerate(instance):
                errors.extend(schema_validate(item, schema['items'], root, '%s[%d]' % (path, i)))

    if isinstance(instance, dict):
        props = schema.get('properties', {})
        for key in schema.get('required', []):
            if key not in instance:
                errors.append('%s: missing required key %r' % (path, key))
        for key, value in instance.items():
            if key in props:
                errors.extend(schema_validate(value, props[key], root, '%s.%s' % (path, key)))
            elif schema.get('additionalProperties') is False:
                errors.append('%s: unexpected key %r' % (path, key))
            elif isinstance(schema.get('additionalProperties'), dict):
                errors.extend(schema_validate(value, schema['additionalProperties'], root, '%s.%s' % (path, key)))

    return errors


def _type_ok(instance, types):
    for t in types:
        if t == 'object' and isinstance(instance, dict):
            return True
        if t == 'array' and isinstance(instance, list):
            return True
        if t == 'string' and isinstance(instance, str):
            return True
        if t == 'integer' and isinstance(instance, int) and not isinstance(instance, bool):
            return True
        if t == 'number' and isinstance(instance, (int, float)) and not isinstance(instance, bool):
            return True
        if t == 'boolean' and isinstance(instance, bool):
            return True
        if t == 'null' and instance is None:
            return True
    return False


def _json_type(instance):
    if instance is None:
        return 'null'
    if isinstance(instance, bool):
        return 'boolean'
    if isinstance(instance, int):
        return 'integer'
    if isinstance(instance, float):
        return 'number'
    if isinstance(instance, str):
        return 'string'
    if isinstance(instance, list):
        return 'array'
    return 'object'


def unsupported_keywords(schema, found=None):
    found = set() if found is None else found
    if isinstance(schema, dict):
        for k, v in schema.items():
            if k in ('properties', '$defs', 'definitions'):
                for sub in v.values():
                    unsupported_keywords(sub, found)
                continue
            if k not in SUPPORTED and not k.startswith('x-'):
                found.add(k)
            unsupported_keywords(v, found)
    elif isinstance(schema, list):
        for v in schema:
            unsupported_keywords(v, found)
    return sorted(found)


# ------------------------------------------------------------- validation

def validate(data):
    """Schema check plus the structural rules the schema cannot express."""
    errors, warns = [], []

    schema = load_json(SCHEMA)
    unknown = unsupported_keywords(schema)
    if unknown:
        warns.append('schema uses keywords this validator ignores: %s' % ', '.join(unknown))
    errors.extend(schema_validate(data, schema))

    meta = data.get('meta', {})
    c = data.get('checklist', {})
    stages = data.get('stages', [])
    sections = data.get('sections', [])
    gates = data.get('gates', {})
    items = data.get('items', [])

    if meta.get('generation') != c.get('generation'):
        errors.append('meta.generation %r and checklist.generation %r disagree'
                      % (meta.get('generation'), c.get('generation')))
    if meta.get('generated_at') != c.get('generated_at'):
        errors.append('meta.generated_at and checklist.generated_at disagree')
    if meta.get('content_sha256') != content_hash(data):
        errors.append('meta.content_sha256 does not match the content; run: python3 tools/sync.py --resign')

    stage_ns = [s['n'] for s in stages]
    if stage_ns != list(range(1, len(stages) + 1)):
        errors.append('stages must be numbered 1..%d in order, got %s' % (len(stages), stage_ns))

    section_ids = [s['id'] for s in sections]
    if len(set(section_ids)) != len(section_ids):
        errors.append('duplicate section ids: %s' % section_ids)

    for s in sections:
        if s['stage'] is not None and s['stage'] not in stage_ns:
            errors.append('section %s points at unknown stage %r' % (s['id'], s['stage']))
        actual = len([i for i in items if i['section'] == s['id']])
        if s.get('item_count') != actual:
            errors.append('section %s declares %s items, has %d' % (s['id'], s.get('item_count'), actual))

    for st in stages:
        declared = [s['id'] for s in sections if s['stage'] == st['n']]
        if declared != st.get('sections', []):
            errors.append('stage %d section list %s does not match the sections table %s'
                          % (st['n'], st.get('sections'), declared))
        actual = len([i for i in items if i['stage'] == st['n']])
        if st.get('item_count') != actual:
            errors.append('stage %d declares %s items, has %d' % (st['n'], st.get('item_count'), actual))

    seen_ids, seen_keys, seen_seq = {}, {}, []
    for it in items:
        if it['key'] in seen_keys:
            errors.append('duplicate key %r' % it['key'])
        seen_keys[it['key']] = True
        seen_seq.append(it['seq'])
        if it['id']:
            if it['id'] in seen_ids:
                errors.append('duplicate item id %r' % it['id'])
            seen_ids[it['id']] = it
        if it['section'] not in section_ids:
            errors.append('item %r in unknown section %r' % (it['key'], it['section']))
        if it['stage'] is not None and it['stage'] not in stage_ns:
            errors.append('item %r in unknown stage %r' % (it['key'], it['stage']))
        if it['gate'] and not it['automated']:
            errors.append('item %r is gated but not marked automated' % it['key'])
        if it['automated'] and not it['gate']:
            errors.append('item %r is automated but in no gate' % it['key'])
        if it['automated'] and it['result_kind'] != 'PASS/FAIL':
            errors.append('item %r is automated but not PASS/FAIL' % it['key'])
        if it['text'] != it['text'].strip() or it['detail'] != it['detail'].strip():
            errors.append('item %r has leading or trailing whitespace; text must stay verbatim' % it['key'])
        for key in ('fix_ar', 'check_ar'):
            if key in it and it[key] != it[key].strip():
                errors.append('item %r has leading or trailing whitespace in %s' % (it['key'], key))

    if seen_seq != list(range(1, len(items) + 1)):
        errors.append('item seq must run 1..%d in order' % len(items))

    for name in GATES:
        gate = gates.get(name)
        if not gate:
            errors.append('gate %r missing' % name)
            continue
        listed = [e['id'] for e in gate['items']]
        if [e['position'] for e in gate['items']] != list(range(1, len(listed) + 1)):
            errors.append('gate %r positions are not 1..%d' % (name, len(listed)))
        for e in gate['items']:
            it = seen_ids.get(e['id'])
            if it is None:
                errors.append('gate %r references unknown item id %r' % (name, e['id']))
            elif it['gate'] != name:
                errors.append('gate %r lists %r, but that item is in gate %r' % (name, e['id'], it['gate']))
            elif it['gate_position'] != e['position']:
                errors.append('gate %r position %d for %r disagrees with the item (%r)'
                              % (name, e['position'], e['id'], it['gate_position']))
            if not e.get('tool'):
                errors.append('gate %r item %r has no tool' % (name, e['id']))
        if sorted(listed) != sorted(i['id'] for i in items if i['gate'] == name):
            errors.append('gate %r list and items disagree' % name)

    automated = [i for i in items if i['automated']]
    counts = {p: len([i for i in items if i['priority'] == p]) for p in PRIORITIES}
    for key, actual in (('item_count', len(items)), ('section_count', len(sections)),
                        ('stage_count', len(stages)), ('automated_item_count', len(automated))):
        if c.get(key) != actual:
            errors.append('checklist.%s is %s, found %d' % (key, c.get(key), actual))
    if c.get('priority_counts') != counts:
        errors.append('checklist.priority_counts is %s, found %s' % (c.get('priority_counts'), counts))

    if not data.get('glossary'):
        errors.append('glossary is empty')
    for g in data.get('glossary', []):
        if not g.get('term_en') or not g.get('definition_en'):
            errors.append('glossary term %r lacks its English side' % g.get('term_ar'))

    for st in stages:
        for key in ('what_ar', 'gate_ar', 'closes_when_ar', 'example_ar', 'name_en'):
            if not st.get(key):
                errors.append('stage %d has no %s' % (st['n'], key))

    return errors, warns


def content_hash(data):
    h = hashlib.sha256()
    h.update(str(data['meta']['generation']).encode())
    for it in data['items']:
        h.update('\x1f'.join([it['key'], it['id'] or '', it['section'], str(it['stage']),
                              it['priority'] or '', it['result_kind'], it['gate'] or '',
                              str(it['gate_position'] or ''), '1' if it['automated'] else '0',
                              it['text'], it['detail'], it.get('fix_ar', ''),
                              it.get('check_ar', '')]).encode())
    return h.hexdigest()


# ------------------------------------------------------------- run sheet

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


def load_results(path):
    if not path:
        return {}
    payload = load_json(path)
    return payload.get('results', payload)


def run_sheet(data, stage=None, section=None, gate=None, priority=None, results=None,
              as_json=False, video=None):
    results = results or {}
    items = items_of(data, stage=stage, section=section, gate=gate, priority=priority)
    sections = [s for s in data['sections'] if section is None or s['id'] == section]
    if stage is not None:
        sections = [s for s in sections if s['stage'] == stage]
    stage_obj = next((s for s in data['stages'] if s['n'] == stage), None) if stage else None

    if as_json:
        return json.dumps({
            'generation': data['meta']['generation'],
            'content_sha256': data['meta']['content_sha256'],
            'video': video,
            'stage': stage,
            'gate': gate,
            'count': len(items),
            'items': [{'seq': i['seq'], 'id': i['id'], 'key': i['key'], 'priority': i['priority'],
                       'section': i['section'], 'gate': i['gate'], 'gate_position': i['gate_position'],
                       'result_kind': i['result_kind'], 'text': i['text'], 'detail': i['detail'],
                       'result': (results.get(i['id']) or {}).get('result'),
                       'note': (results.get(i['id']) or {}).get('note')}
                      for i in items],
        }, ensure_ascii=False, indent=2)

    out = []
    if stage_obj:
        out.append('RUN SHEET · %s — %s' % (stage_obj['label_ar'], stage_obj['name_ar']))
    elif gate:
        out.append('RUN SHEET · %s' % data['gates'][gate]['label_ar'])
    else:
        out.append('RUN SHEET · كل البنود')
    out.append('%d بند · %d آلي · جيل %s'
               % (len(items), len([i for i in items if i['automated']]), data['meta']['generation']))
    if video:
        out.append('الفيديو: %s' % video)
    out.append('')

    for sec in sections:
        rows = [i for i in items if i['section'] == sec['id']]
        if not rows:
            continue
        out.append('## %s (%d)' % (sec['name_ar'], len(rows)))
        if stage_obj and sec['note_ar']:
            out.append(sec['note_ar'])
        for i in rows:
            r = results.get(i['id']) or {}
            mark = '[x]' if r.get('result') else '[ ]'
            tags = [i['priority'] or 'FLAG', 'آلي' if i['automated'] else 'بالعين']
            line = '%s %-10s %s — %s' % (mark, i['id'] or '—', ' · '.join(tags), i['text'])
            if r.get('result'):
                line += '  →  %s' % r['result']
            out.append(line)
            if r.get('note'):
                out.append('        %s' % r['note'])
        out.append('')

    automated = [i for i in items if i['automated']]
    if automated and gate is None:
        out.append('## البوابات الآلية في الاختيار ده')
        for name in GATES:
            rows = [i for i in automated if i['gate'] == name]
            if rows:
                out.append('%s: %d بند — %s' % (data['gates'][name]['label_ar'], len(rows),
                                                ', '.join(i['id'] for i in rows)))
        out.append('')

    if results:
        counts = {}
        for i in items:
            r = (results.get(i['id']) or {}).get('result')
            counts[r or 'NOT-CHECKED'] = counts.get(r or 'NOT-CHECKED', 0) + 1
        out.append('## النتيجة: %s' % ' · '.join('%s=%d' % (k, v) for k, v in sorted(counts.items())))
        blocking = [i['id'] for i in items
                    if i['priority'] == 'P0' and (results.get(i['id']) or {}).get('result') in (None, 'FAIL')]
        out.append('P0 مفتوحة أو فاشلة: %s' % (', '.join(blocking) if blocking else 'مفيش'))
        out.append('')
    out.append('سجّل لكل بند PASS أو FAIL أو «مش مفحوص» مع السبب. أي FAIL في P0 بيوقف التسليم.')
    return '\n'.join(out)


# ------------------------------------------------------------- check item

def find_item(data, ident):
    for it in data['items']:
        if it['id'] == ident or it['key'] == ident:
            return it
    return None


def check_item(data, ident, result=None, note=None, out_path=None, as_json=False):
    it = find_item(data, ident)
    if it is None:
        return None, 'no item with id or key %r' % ident
    if result and result not in RESULTS:
        return None, 'result must be one of %s' % ', '.join(RESULTS)
    if result in ('SKIP', 'NOT-CHECKED') and not note:
        return None, 'a skipped item needs a reason in --note'

    gate = data['gates'][it['gate']] if it['gate'] else None
    tool = None
    if gate:
        tool = next((e['tool'] for e in gate['items'] if e['id'] == it['id']), None)
    section = next(s for s in data['sections'] if s['id'] == it['section'])

    record = None
    if result:
        record = {'id': it['id'], 'key': it['key'], 'result': result, 'note': note,
                  'generation': data['meta']['generation'],
                  'content_sha256': data['meta']['content_sha256']}
        if out_path:
            with open(out_path, 'a', encoding='utf-8') as f:
                f.write(json.dumps(record, ensure_ascii=False) + '\n')

    if as_json:
        payload = {'item': it, 'section': section['name_ar'], 'section_en': section['name_en'],
                   'stage': it['stage'], 'gate': it['gate'], 'gate_label': gate['label_ar'] if gate else None,
                   'tool': tool, 'fix_ar': it.get('fix_ar'), 'check_ar': it.get('check_ar'),
                   'allowed_results': list(RESULTS), 'record': record}
        return json.dumps(payload, ensure_ascii=False, indent=2), None

    lines = ['%s · %s' % (it['id'] or it['key'], it['priority'] or 'FLAG'),
             '',
             it['text'],
             '',
             it['detail'],
             '']
    for key, label in (('fix_ar', 'الإصلاح'), ('check_ar', 'التأكد')):
        if it.get(key):
            lines += ['%s: %s' % (label, it[key]), '']
    lines += ['القسم: %s · المرحلة: %s' % (section['name_ar'], it['stage'] if it['stage'] else '—'),
              'البوابة: %s · الموضع: %s' % (gate['label_ar'] if gate else 'مش آلي',
                                            it['gate_position'] if it['gate_position'] else '—')]
    if tool:
        lines.append('الأداة: %s' % tool)
    lines.append('النتائج المسموحة: %s' % ', '.join(RESULTS))
    if record:
        lines += ['', 'اتسجل: %s%s' % (record['result'], (' — ' + note) if note else '')]
        if out_path:
            lines.append('في: %s' % out_path)
    return '\n'.join(lines), None


# ------------------------------------------------------------------ build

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


def header(data):
    return ('<!-- Generated from data/checklist.json by tools/qc.py build. Do not edit by hand. -->\n'
            '<!-- Source of truth: %s · generation %s · %s -->\n\n'
            % (data['meta']['source_url'], data['meta']['generation'], data['meta']['generated_at']))


def item_md(it, gate_tool=None):
    tag = it['priority'] or ('FLAG' if it['result_kind'] == 'FLAG' else '')
    head = '### ' + (it['id'] + ' · ' if it['id'] else '') + (tag + ' · ' if tag else '') + it['text']
    meta = ['آلي · بوابة ' + ('الكليب' if it['gate'] == 'clip' else 'التصدير') + ' · موضع %d' % it['gate_position']
            if it['gate'] else 'مراجعة بالعين']
    if gate_tool:
        meta.append('الأداة: `%s`' % gate_tool)
    if it['result_kind'] == 'FLAG':
        meta.append('علامة مراجعة بشرية، مش FAIL آلي')
    lines = [head, '', '*' + ' · '.join(meta) + '*', '', it['detail'], '']
    for key, label in (('fix_ar', 'الإصلاح'), ('check_ar', 'التأكد')):
        if it.get(key):
            lines += ['**%s:** %s' % (label, it[key]), '']
    return '\n'.join(lines)


def tools_by_id(data):
    out = {}
    for name in GATES:
        for e in data['gates'][name]['items']:
            out[e['id']] = e['tool']
    return out


def render_docs(data):
    files = {}
    hdr = header(data)
    tb = tools_by_id(data)
    idx = '[← الفهرس](../README.md)'

    for st in data['stages']:
        rows = items_of(data, stage=st['n'])
        auto = [i for i in rows if i['automated']]
        out = [hdr, '# %s — %s' % (st['label_ar'], st['name_ar']), '']
        out.append('**%d بند · %d آلي · جيل %s.** %s · [البوابات الآلية](automated-gates.md)\n'
                   % (st['item_count'], len(auto), data['meta']['generation'], idx))
        out += ['## إيه المرحلة دي', '', st['what_ar'], '', st['intro_ar'], '']
        if st['note_ar']:
            out += [st['note_ar'], '']
        out += ['## البوابة', '', st['gate_ar'], '']
        if auto:
            out += ['| # | البند | الموضع | الأداة |', '|---|---|---|---|']
            for i in auto:
                gate = data['gates'][i['gate']]
                out.append('| `%s` | %s | %s %d | `%s` |'
                           % (i['id'], i['text'], gate['label_ar'], i['gate_position'], tb[i['id']]))
            out.append('')
        out += ['## المرحلة بتتقفل إمتى', '', st['closes_when_ar'], '']
        out += ['## مثال', '', st['example_ar'], '', '---', '']
        for sid in st['sections']:
            sec = next(s for s in data['sections'] if s['id'] == sid)
            out += ['## %s · %d بند' % (sec['name_ar'], sec['item_count']), '']
            if sec['note_ar']:
                out += [sec['note_ar'], '']
            for it in items_of(data, section=sid):
                out.append(item_md(it, tb.get(it['id'])))
            out.append('---')
            out.append('')
        files['docs/%s.md' % st['doc']] = '\n'.join(out)

    refs = [i for i in data['items'] if i['section'] == 'refs']
    if refs:
        out = [hdr, '# أماكن المرجعيات', '',
               '**%d صف: فين كل أصل ومرجع.** %s\n' % (len(refs), idx),
               'قبل أي فيديو جديد، الأصل بيتلاقى هنا. أي حاجة ناقصة تتكتب بالنص، مش تتخمّن.\n', '---', '']
        for it in refs:
            out += ['### ' + it['text'], '', it['detail'], '']
        files['docs/references.md'] = '\n'.join(out)

    app = [i for i in data['items'] if i['section'] == 'appendix']
    if app:
        out = [hdr, '# ملحق: بنود الملحمة التاريخية', '',
               '**%d بنود.** البنود دي مش من طبائع ريلز الخدمات، فمش بتتفحص في الفيديوهات العادية. '
               'بتتفتح بس لو الفيلم تاريخي زي الملحمة. %s\n' % (len(app), idx), '---', '']
        for it in app:
            out.append(item_md(it, tb.get(it['id'])))
        files['docs/appendix.md'] = '\n'.join(out)

    by_id = {i['id']: i for i in data['items'] if i['id']}
    out = [hdr, '# البوابات الآلية', '', idx + '\n',
           'البوابة اتقسمت اتنين عشان العيب يتمسك بدري: بوابة الكليب بتتقاس على كل كليب متولّد قبل توليد '
           'اللي بعده، وبوابة التصدير بتتقاس على الملف النهائي.\n',
           'الحد اللي بيتقاس والنتيجة موجودين في تفصيل كل بند زي ما هو على الصفحة. عمود «الأداة» '
           'دليل تنفيذي، مش جزء من نص البند.\n',
           'أي FAIL في P0 من أي بوابة بيوقف التسليم. ميزانية الوقت: ٢٠ دقيقة للبوابة الآلية + ١٠ دقايق للعين؛ '
           'اللي بيفوت الميزانية يتسجل «مش مفحوص»، مش يعدي على الفاضي.\n', '---', '']
    for name in GATES:
        g = data['gates'][name]
        out += ['## %s — %d بند' % (g['label_ar'], len(g['items'])), '', g['when_ar'], '',
                '| # | البند | الرقم | الدرجة | الأداة |', '|---|---|---|---|---|']
        for e in g['items']:
            it = by_id[e['id']]
            out.append('| %d | %s | `%s` | %s | `%s` |'
                       % (e['position'], it['text'], e['id'], it['priority'] or 'FLAG', e['tool']))
        out.append('')
        for e in g['items']:
            it = by_id[e['id']]
            out += ['### %s · %s' % (e['id'], it['text']), '',
                    '*بوابة %s · موضع %d · %s*' % ('الكليب' if name == 'clip' else 'التصدير',
                                                   e['position'], it['priority'] or 'FLAG'), '',
                    '**الأداة:** `%s`' % e['tool'], '', it['detail'], '']
            for key, label in (('fix_ar', 'الإصلاح'), ('check_ar', 'التأكد')):
                if it.get(key):
                    out += ['**%s:** %s' % (label, it[key]), '']
        out.append('---')
        out.append('')
    files['docs/automated-gates.md'] = '\n'.join(out)

    if data.get('constants'):
        out = [hdr, '# الثوابت اللي ما تتغيرش', '', idx + '\n',
               'الأرقام دي متقاسة من الريل المعتمد، مش تقديرات. أي فيديو جديد يمشي عليها، ولو احتجنا نغير '
               'حاجة تتغير على الصفحة الحية الأول.\n', '| البند | القيمة |', '|---|---|']
        for row in data['constants']:
            out.append('| %s | %s |' % (row['label'], row['value']))
        if data.get('kit'):
            out += ['', '## كيت الثوابت — اللي بيتسلم مع كل مهمة فيديو', '']
            for i, k in enumerate(data['kit'], 1):
                out.append('%d. %s' % (i, k))
        files['docs/constants.md'] = '\n'.join(out) + '\n'

    out = [hdr, '# GLOSSARY · المصطلحات', '',
           'Every term the checklist uses, once, in Arabic and English. The Arabic is the checklist\'s own '
           'wording; the English is packaging so a reader or a tool that does not read Arabic can follow.\n',
           '| المصطلح | Term | التعريف | Definition |', '|---|---|---|---|']
    for g in data['glossary']:
        out.append('| %s | %s | %s | %s |' % (g['term_ar'], g['term_en'], g['definition_ar'], g['definition_en']))
    files['GLOSSARY.md'] = '\n'.join(out) + '\n'

    c = data['meta']
    yaml_text = ('# Makka Phone video QC checklist — machine-readable mirror of data/checklist.json\n'
                 '# Generated file. Do not edit by hand: change the live page, sync, then rebuild.\n'
                 '# Source of truth: %s (generation %s, %s)\n\n'
                 % (c['source_url'], c['generation'], c['generated_at'])
                 + yaml_dump(data) + '\n')
    files['data/checklist.yaml'] = yaml_text

    fixture = os.path.join(ROOT, 'examples', 'stage-5-export.results.example.json')
    if os.path.exists(fixture):
        payload = load_json(fixture)
        sheet = run_sheet(data, stage=payload.get('stage', 5), results=payload.get('results', {}),
                          video=payload.get('video'))
        files['examples/run-sheet-stage-5-export.example.md'] = (
            '<!-- Generated by tools/qc.py build from examples/stage-5-export.results.example.json. -->\n'
            '<!-- Illustrative example, not a real video report. -->\n\n'
            '# مثال ورقة شغل · المرحلة ٥ — التصدير\n\n'
            '> ده مثال توضيحي لشكل ورقة الشغل بعد الفحص، مش تقرير فيديو حقيقي. النتائج هنا مكتوبة كمثال، '
            'والبنود نفسها منقولة من القائمة زي ما هي.\n\n```\n' + sheet + '\n```\n')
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


# ------------------------------------------------------------------- CLI

def stats(data):
    c = data['checklist']
    out = ['%s — generation %s (%s)' % (c['title_ar'], c['generation'], c['generated_at']),
           '  البنود: %d في %d قسم و%d مراحل' % (c['item_count'], c['section_count'], c['stage_count']),
           '  الدرجات: ' + ' · '.join('%s=%s' % (k, v) for k, v in c['priority_counts'].items()),
           '  البوابات الآلية: %d' % c['automated_item_count']]
    for st in data['stages']:
        out.append('  %d. %-18s %3d بند  (%s)' % (st['n'], st['name_ar'], st['item_count'], st['name_en']))
    for name in GATES:
        g = data['gates'][name]
        out.append('  %s: %d بند' % (g['label_ar'], len(g['items'])))
    out.append('  محتوى الصفحة: %s' % data['meta']['content_sha256'][:16])
    return '\n'.join(out)


def main(argv=None):
    p = argparse.ArgumentParser(description='Makka Phone video QC checklist')
    sub = p.add_subparsers(dest='cmd')

    v = sub.add_parser('validate', help='schema + structural checks on data/checklist.json')
    v.add_argument('--json', action='store_true')

    s = sub.add_parser('stats', help='print counts')
    s.add_argument('--json', action='store_true')

    rs = sub.add_parser('run-sheet', help='print a checkable run sheet')
    rs.add_argument('--stage', type=int, help='stage number 1-6')
    rs.add_argument('--section', help='section id, e.g. edit-sound')
    rs.add_argument('--gate', choices=GATES, help='only the items of one automated gate')
    rs.add_argument('--priority', choices=PRIORITIES, help='only P0, P1 or P2')
    rs.add_argument('--results', help='a results file to fill the sheet with')
    rs.add_argument('--json', action='store_true')

    ci = sub.add_parser('check-item', help='show one item in full, and optionally record a result')
    ci.add_argument('--id', required=True, help='item id (N44, 58) or key')
    ci.add_argument('--result', choices=RESULTS, help='record a result for this item')
    ci.add_argument('--note', help='why, for FAIL or a skipped item')
    ci.add_argument('--out', help='append the record to this JSONL file')
    ci.add_argument('--json', action='store_true')

    b = sub.add_parser('build', help='regenerate data/checklist.yaml, docs/, GLOSSARY.md, examples/')
    b.add_argument('--check', action='store_true', help='fail if generated files are stale')

    args = p.parse_args(argv)
    data = load()

    if args.cmd == 'validate':
        errors, warns = validate(data)
        if args.json:
            print(json.dumps({'ok': not errors, 'errors': errors, 'warnings': warns,
                              'generation': data['meta']['generation'],
                              'content_sha256': data['meta']['content_sha256'],
                              'items': len(data['items'])}, ensure_ascii=False, indent=2))
        else:
            for w in warns:
                print('warn  ' + w)
            for e in errors:
                print('ERROR ' + e)
            if errors:
                print('\n%d error(s)' % len(errors))
            else:
                print('ok: %d items, %d sections, %d stages, %d automated, generation %s'
                      % (len(data['items']), len(data['sections']), len(data['stages']),
                         len([i for i in data['items'] if i['automated']]), data['meta']['generation']))
        return 1 if errors else 0

    if args.cmd == 'stats':
        if args.json:
            print(json.dumps({'generation': data['meta']['generation'],
                              'content_sha256': data['meta']['content_sha256'],
                              'checklist': data['checklist'],
                              'stages': [{'n': s['n'], 'name_ar': s['name_ar'], 'name_en': s['name_en'],
                                          'item_count': s['item_count']} for s in data['stages']],
                              'gates': {k: len(v['items']) for k, v in data['gates'].items()}},
                             ensure_ascii=False, indent=2))
        else:
            print(stats(data))
        return 0

    if args.cmd == 'run-sheet':
        if args.stage is not None and args.stage not in [s['n'] for s in data['stages']]:
            print('no such stage: %s' % args.stage)
            return 2
        if args.section is not None and args.section not in [s['id'] for s in data['sections']]:
            print('no such section: %s' % args.section)
            return 2
        results = load_results(args.results)
        print(run_sheet(data, stage=args.stage, section=args.section, gate=args.gate,
                        priority=args.priority, results=results, as_json=args.json))
        return 0

    if args.cmd == 'check-item':
        text, err = check_item(data, args.id, result=args.result, note=args.note,
                               out_path=args.out, as_json=args.json)
        if err:
            print(err)
            return 2
        print(text)
        return 0

    if args.cmd == 'build':
        return build(check=args.check)

    p.print_help()
    return 0


if __name__ == '__main__':
    sys.exit(main())
