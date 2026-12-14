"""Fail-closed checks for public checklist snapshots. Never log matched values."""
import hashlib
import html
import json
from pathlib import Path
import re
import unicodedata
from collections import Counter
from urllib.parse import unquote


class PublishHold(ValueError):
    pass


PATTERNS = {
    'url': r'(?i)(?:https?://|www\.)[^\s<>"`]+|(?<![a-zA-Z0-9_@.-])(?:[a-z\d-]+\.)+(?:com|org|net|ai|io|eg|app|dev|ly|me)/[^\s<>"`]+',
    'email': r'(?i)\b[A-Z0-9.!#$%&\'*/+=?^_`{|}~-]+@[A-Z0-9-]+(?:\.[A-Z0-9-]+)+',
    'handle': r'(?<![\w@])@[A-Za-z0-9_][A-Za-z0-9_.-]*',
    'credential': r'(?i)-----BEGIN [A-Z ]*PRIVATE KEY-----|(?:github_pat_|gh[pousr]_|AKIA|ASIA|AIza|sk-(?:proj-|live-|test-)?)[A-Za-z0-9_-]{12,}|(?:ssh-ed25519|ssh-rsa)\s+[A-Za-z0-9+/=]{20,}|eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}|\b(?:api[_ -]?key|token|password|secret)\s*[:=]\s*[\w./+=-]{8,}',
    'phone-or-long-number': r'(?<![\w.])\+?(?:[0-9][ .()-]?){9,}[0-9](?![\w.])',
    'identifier': r'(?<![\w-])(?=[A-Za-z0-9_-]{10,}(?![\w-]))(?=[A-Za-z0-9_-]*[0-9])(?=[A-Za-z0-9_-]*[A-Za-z])[A-Za-z0-9_-]+(?![\w-])',
    'account': r'(?i)\b(?:account|acct|user)[_ -]?(?:id|number|name)\s*[:=]\s*[^\s,;]+',
}
COMPILED = {kind: re.compile(pattern) for kind, pattern in PATTERNS.items()}
SHOP_PHONE = '01114568469'


def normalized(text):
    # Inspect a normalized copy only. The authoritative text is never changed.
    for _ in range(3):
        text = unquote(html.unescape(text))
    text = unicodedata.normalize('NFKC', text)
    return ''.join(str(unicodedata.decimal(c)) if c.isdecimal() else c
                   for c in text if unicodedata.category(c) != 'Cf')


def digest(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def scan(text, *, integrity_hash='', approved_phone=False, reference_hashes=(), accepted=None):
    text = normalized(text)
    urls = list(COMPILED['url'].finditer(text))
    hits = Counter()
    for url in urls:
        reference = url.group().rstrip(')،.,;:!?)]}')
        if digest(reference) in reference_hashes:
            if accepted is not None:
                accepted.add(digest(reference))
            continue
        domain = url.group().lower()
        if re.search(r'(?://|^)(?:www\.)?(?:drive|docs)\.google\.com/', domain):
            hits['drive-or-docs-reference'] += 1
        elif re.search(r'(?://|^)files\.instinct\.com/', domain):
            hits['hosted-page-reference'] += 1
        else:
            hits['unapproved-url'] += 1
    for kind, regex in COMPILED.items():
        if kind == 'url':
            continue
        for m in regex.finditer(text):
            value = m.group()
            if kind in ('identifier', 'phone-or-long-number'):
                if any(u.start() <= m.start() < u.end() for u in urls):
                    continue
                if re.fullmatch(r'N[0-9]+', value):
                    continue
                if kind == 'identifier':
                    if re.fullmatch(r'stage-[1-6]-[a-z]+(?:-[a-z]+)*', value):
                        continue
                    if re.fullmatch(r'MAKKA_(?:[0-9]{8}|YYYYMMDD)_v[0-9]{2}', value):
                        continue
                    if re.fullmatch(r'(?:[a-z]+[-_])*[a-z]+(?:-[0-9]{1,4}(?:x[0-9]{3,4}|s)?|[0-9]|_v[0-9]{1,2})', value):
                        suffix = text[m.end():m.end()+5].lower()
                        if suffix.startswith(('.jpg', '.png', '.srt', '.mp4', '.zip', '.ar.s')):
                            continue
                    if re.fullmatch(r'(?:cover-text-[0-9]{1,2}|hook-frame[0-9]|makka_reel_style_kit_v[0-9]{1,2})', value):
                        continue
                    if value == 'content_sha256':
                        continue
                if integrity_hash and value == integrity_hash:
                    continue
                if approved_phone and value == SHOP_PHONE:
                    continue
            hits[kind] += 1
    return hits


def scan_outputs(data, generated):
    """Check the projected JSON plus every rendered artifact before writing."""
    findings = []
    accepted = set()
    approvals = json.loads(Path(__file__).with_name('approved_references.json').read_text(encoding='utf-8'))
    allowed = approvals['fields']
    all_refs = {h for entry in allowed.values() for h in entry.get('references', [])}
    # Repeat occurrences are permitted only in generated output, which is built
    # from the individually reviewed candidate fields below.
    fingerprint = data['meta']['content_sha256']

    def record(text, where, phone=False, generated_output=False, stable=None):
        entry = allowed.get(stable or where, {})
        exact = digest(text) == entry.get('field_sha256')
        refs = all_refs if generated_output else entry.get('references', []) if exact else ()
        phone = phone or (exact and entry.get('published_shop_phone', False))
        if exact and entry.get('known_text_identifiers'):
            for token_hash in entry['known_text_identifiers']:
                text = COMPILED['identifier'].sub(lambda m: ' ' * len(m.group()) if digest(m.group()) == token_hash else m.group(), text)
        if generated_output:
            known_tokens = {h for e in allowed.values() for h in e.get('known_text_identifiers', [])}
            text = COMPILED['identifier'].sub(lambda m: ' ' * len(m.group()) if digest(m.group()) in known_tokens else m.group(), text)
        for kind, count in sorted(scan(text, integrity_hash=fingerprint, approved_phone=phone,
                                       reference_hashes=refs, accepted=None if generated_output else accepted).items()):
            findings.append((where, kind, count))

    def visit(obj, path=(), phone=False, stable=None):
        if isinstance(obj, dict):
            for key, value in obj.items():
                # Unknown keys are rejected by schema first; don't log the key itself.
                if key not in {'content_sha256'}:
                    record(str(key), '/'.join(path) + '/[key]')
                allow = (len(path) == 2 and path[0] == 'constants' and key == 'value'
                         and obj.get('label') == 'شريط الاتصال')
                item_field = ('items/' + obj['key'] + '/' + key
                              if len(path) == 2 and path[0] == 'items' else None)
                if item_field and key == 'key' and re.fullmatch(r'[a-z]+(?:-[a-z0-9]+)*', value):
                    if len(value) <= 24 and sum(c.isdigit() for c in value) <= 2:
                        continue
                visit(value, path + (key,), allow, item_field)
        elif isinstance(obj, list):
            for i, value in enumerate(obj):
                visit(value, path + (str(i),), phone)
        elif isinstance(obj, (str, int)) and not isinstance(obj, bool):
            record(str(obj), '/'.join(path), phone, stable=stable)

    visit(data)
    for path, text in generated.items():
        # In the derived YAML and constants document, the authoritative JSON pass
        # already accounts for this shop phone in its exact field.
        record(text, path, True, generated_output=True)
    return findings, len(accepted)


def export_shape(payload, collections):
    """Reject unknown fields/children rather than silently dropping them."""
    def fields(obj, required, optional, label):
        if not isinstance(obj, dict) or not required <= obj.keys() <= required | optional:
            raise PublishHold('unexpected or missing fields in ' + label)

    fields(payload, {'access', 'generation', 'data', 'url'},
           {'fileId', 'draftRevisionId', 'publishedRevisionId'}, 'export envelope')
    fields(payload['data'], {'nodes', 'values', 'seq'}, set(), 'export data')
    if payload['data']['values'] != {} or type(payload['data']['seq']) is not int:
        raise PublishHold('unexpected export values or sequence')
    nodes = payload['data']['nodes']
    if not isinstance(nodes, dict):
        raise PublishHold('export nodes must be an object')
    expected = set(collections) | {'root'}
    refs = []
    for i, (key, node) in enumerate(nodes.items()):
        where = 'export node index %d' % i
        fields(node, {'type', 'props', 'children'}, set(), where)
        wanted = ('Region' if key == 'root' else 'Collection' if key in expected else 'Item')
        children = node['children']
        if node['type'] != wanted or not isinstance(children, list):
            raise PublishHold('unexpected node type or children in ' + where)
        if wanted == 'Item':
            fields(node['props'], {'title', 'detail', 'done'}, {'fix_ar', 'check_ar'}, where + ' properties')
            if (not isinstance(node['props']['title'], str) or
                    not isinstance(node['props']['detail'], str) or
                    type(node['props']['done']) is not bool):
                raise PublishHold('unexpected item property types in ' + where)
            for key in ('fix_ar', 'check_ar'):
                if key in node['props'] and not isinstance(node['props'][key], str):
                    raise PublishHold('unexpected repair line type in ' + where)
        else:
            fields(node['props'], set(), set(), where + ' properties')
        if wanted == 'Collection':
            if not all(isinstance(c, str) for c in children):
                raise PublishHold('unexpected child identifiers in ' + where)
            refs.extend(children)
        elif children:
            raise PublishHold('unexpected nested children in ' + where)
    if (not expected <= nodes.keys() or len(set(refs)) != len(refs) or
            set(refs) != nodes.keys() - expected):
        raise PublishHold('export sections or item membership changed; review needed')
