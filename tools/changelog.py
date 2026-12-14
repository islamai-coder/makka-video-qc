#!/usr/bin/env python3
"""Tamper-evident change log for the checklist data: append one hashed entry per change, verify the chain.

Every change to data/checklist.json gets exactly one entry: what changed, the
generation it produced, the content hash of the data at that moment, who or what
made it, when, the hash of the previous entry and the hash of this one. Editing
an entry, reordering them or deleting one in the middle breaks the chain. The
newest seq and hash are also kept in data/changelog.head, so deleting the newest
entries is caught too.

    python3 tools/changelog.py append --note "…" --actor islam
    python3 tools/changelog.py verify          # exit 0 in one piece, 1 on any break
    python3 tools/changelog.py verify --json

Python 3.8+, standard library only. Nothing to install.
"""

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data', 'checklist.json')
LOG = os.path.join(ROOT, 'data', 'changelog.jsonl')
GENESIS = '0' * 64
FIELDS = ('seq', 'ts', 'generation', 'items', 'content_sha256', 'actor', 'note', 'prev', 'hash')


# ------------------------------------------------------------- entries

def entry_hash(entry):
    """sha256 of the entry without its own hash, in one fixed serialization."""
    body = {k: entry[k] for k in FIELDS if k != 'hash'}
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(',', ':'),
                                     ensure_ascii=False).encode('utf-8')).hexdigest()


def read_entries(path):
    """Every entry as (line number, object), plus the parse error of any line that is not one."""
    entries, errors = [], []
    if not os.path.exists(path):
        return entries, errors
    with open(path, encoding='utf-8') as f:
        for number, line in enumerate(f, 1):
            if not line.strip():
                continue
            try:
                entries.append((number, json.loads(line)))
            except ValueError:
                errors.append('line %d is not valid JSON' % number)
    return entries, errors


# shortcut: the head anchor sits in the same repo as the log, so a rewrite that
# fixes both is not caught here; git history is the anchor for that, and verify()
# still catches a checklist change made with no entry.
def head_path(path):
    return os.path.splitext(path)[0] + '.head'


def read_head(path):
    with open(head_path(path), encoding='utf-8') as f:
        return json.load(f)


def write_head(path, entry):
    with open(head_path(path), 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps({'seq': entry['seq'], 'hash': entry['hash']}, sort_keys=True) + '\n')


def chain_errors(entries):
    """The chain alone: numbering, linkage, and each entry's own hash."""
    errors, prev = [], GENESIS
    for expected, (line, entry) in enumerate(entries, 1):
        missing = [k for k in FIELDS if k not in entry]
        if missing:
            errors.append('entry %d (line %d) is missing %s' % (expected, line, ', '.join(missing)))
        if entry.get('seq') != expected:
            errors.append('entry %d (line %d) says seq %r; the log must run 1..n in order'
                          % (expected, line, entry.get('seq')))
        if prev is not None and entry.get('prev') != prev:
            errors.append('entry %d (line %d) does not link to the entry before it' % (expected, line))
        if not missing and entry_hash(entry) != entry['hash']:
            errors.append('entry %d (line %d) was edited: its hash does not match its content'
                          % (expected, line))
        prev = entry.get('hash')
    return errors


def verify(path=LOG, data_path=DATA):
    """Every reason the log cannot be trusted, as plain strings. Empty means it is intact."""
    entries, errors = read_entries(path)
    if not os.path.exists(path):
        return ['no change log at %s' % path]
    if not entries and not errors:
        return ['the change log is empty']
    errors.extend(chain_errors(entries))
    if not entries:
        return errors

    last = entries[-1][1]
    head = read_head(path) if os.path.exists(head_path(path)) else None
    if head is None:
        errors.append('the head anchor %s is missing' % head_path(path))
    elif (head.get('seq'), head.get('hash')) != (last.get('seq'), last.get('hash')):
        errors.append('the head anchor says seq %r but the log ends at seq %r: the newest entries were removed'
                      % (head.get('seq'), last.get('seq')))

    # A checklist that changed with no entry to match is a change nobody logged.
    if not os.path.exists(data_path):
        return errors + ['no checklist data at %s' % data_path]
    with open(data_path, encoding='utf-8') as f:
        data = json.load(f)
    if last.get('content_sha256') != data['meta']['content_sha256']:
        errors.append('data/checklist.json changed since entry %s; append an entry for it' % last.get('seq'))
    if last.get('generation') != data['meta']['generation']:
        errors.append('data/checklist.json is at generation %r, the log stops at %r'
                      % (data['meta']['generation'], last.get('generation')))
    return errors


def append(note, *, actor=None, path=LOG, data_path=DATA, ts=None):
    """Add one entry for the checklist as it stands now. Refuses to extend a broken chain."""
    entries, errors = read_entries(path)
    errors.extend(chain_errors(entries))
    if errors:
        raise SystemExit('the log is broken, not appending: ' + errors[0])

    with open(data_path, encoding='utf-8') as f:
        data = json.load(f)
    last = entries[-1][1] if entries else None
    entry = {
        'seq': last['seq'] + 1 if last else 1,
        'ts': ts or datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'generation': data['meta']['generation'],
        'items': data['checklist']['item_count'],
        'content_sha256': data['meta']['content_sha256'],
        'actor': actor or os.environ.get('GIT_AUTHOR_NAME') or 'unspecified',
        'note': note,
        'prev': last['hash'] if last else GENESIS,
    }
    entry['hash'] = entry_hash(entry)
    with open(path, 'a', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(entry, ensure_ascii=False, sort_keys=True) + '\n')
    write_head(path, entry)
    return entry


# ------------------------------------------------------------------- CLI

def main(argv=None):
    p = argparse.ArgumentParser(description='Tamper-evident change log for the checklist data')
    sub = p.add_subparsers(dest='cmd')

    a = sub.add_parser('append', help='add one entry for the checklist as it stands now')
    a.add_argument('--note', required=True, help='what changed, in one line')
    a.add_argument('--actor', help='who or what made the change (default: git author, else unspecified)')
    a.add_argument('--file', default=LOG, help='log file (default data/changelog.jsonl)')
    a.add_argument('--json', action='store_true')

    v = sub.add_parser('verify', help='check the whole chain; exit 1 on any break')
    v.add_argument('--file', default=LOG, help='log file (default data/changelog.jsonl)')
    v.add_argument('--json', action='store_true')

    args = p.parse_args(argv)

    if args.cmd == 'append':
        entry = append(args.note, actor=args.actor, path=args.file)
        if args.json:
            print(json.dumps(entry, ensure_ascii=False, indent=2))
        else:
            print('appended entry %d · generation %s · %d items · %s'
                  % (entry['seq'], entry['generation'], entry['items'], entry['hash'][:16]))
        return 0

    if args.cmd == 'verify':
        errors = verify(args.file)
        if args.json:
            print(json.dumps({'ok': not errors, 'errors': errors, 'entries': len(read_entries(args.file)[0]),
                              'file': args.file}, ensure_ascii=False, indent=2))
        else:
            for e in errors:
                print('ERROR ' + e)
            if errors:
                print('\n%d break(s): the log cannot be trusted.' % len(errors))
            else:
                entries = read_entries(args.file)[0]
                last = entries[-1][1]
                print('ok: %d entries, chain intact, head %s at generation %s'
                      % (len(entries), last['hash'][:16], last['generation']))
        return 1 if errors else 0

    p.print_help()
    return 0


if __name__ == '__main__':
    sys.exit(main())
