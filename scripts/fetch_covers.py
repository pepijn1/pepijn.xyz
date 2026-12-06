# Looks up Open Library covers for books in _data/to_read.yml that have none
# in _data/covers.json, and writes the medium-size cover URLs back to it.
# Run by .github/workflows/covers.yml; safe to run again (skips known titles).
import concurrent.futures as cf
import json
import re
import time
import urllib.parse
import urllib.request

import yaml

groups = yaml.safe_load(open('_data/to_read.yml'))
books = [(b['title'], b.get('author', '')) for g in groups for b in g['books']]
covers = json.load(open('_data/covers.json'))


def get(url):
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'pepijn.xyz cover lookup'})
            with urllib.request.urlopen(req, timeout=40) as r:
                return r.read()
        except Exception:
            time.sleep(2 + attempt * 3)
    return None


def lookup(book):
    title, author = book
    clean = title.split(':')[0]
    first_author = re.sub(r'\(ed\.\)|,? translated by.*', '', re.split(r' & |, ', author)[0]).strip()
    queries = [
        f"title={urllib.parse.quote(clean)}" + (f"&author={urllib.parse.quote(first_author)}" if first_author else ''),
        f"q={urllib.parse.quote((clean + ' ' + first_author).strip())}",
    ]
    for q in queries:
        raw = get(f"https://openlibrary.org/search.json?{q}&limit=5&fields=cover_i")
        if raw:
            for doc in json.loads(raw).get('docs', []):
                if doc.get('cover_i'):
                    return title, doc['cover_i']
    return title, None


todo = [b for b in books if b[0] not in covers]
added = 0
with cf.ThreadPoolExecutor(4) as ex:
    for title, cover_id in ex.map(lookup, todo):
        if cover_id:
            covers[title] = f"https://covers.openlibrary.org/b/id/{cover_id}-M.jpg"
            added += 1

open('_data/covers.json', 'w').write(json.dumps(covers, ensure_ascii=False, indent=1) + '\n')
print(f"Added {added} covers; {len(todo) - added} of {len(todo)} looked-up books have none.")
