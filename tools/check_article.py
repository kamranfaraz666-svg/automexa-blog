#!/usr/bin/env python3
"""Check an article.json before committing. Exits 1 with a list of problems if anything is wrong.

Usage: python3 tools/check_article.py articles/<slug>/article.json
"""
import json, pathlib, re, sys
from html.parser import HTMLParser

ALLOWED = {'p', 'h2', 'h3', 'h4', 'ul', 'ol', 'li', 'strong', 'em', 'b', 'i', 'a', 'blockquote', 'br',
           'table', 'thead', 'tbody', 'tr', 'th', 'td', 'code', 'figure', 'figcaption'}
CATEGORIES = {'AI News', 'How-To', 'Industries', 'AI Tools', 'Weekly Roundup'}
BANNED = ['guaranteed', 'game-changer', 'game changer', 'revolutionary', "in today's fast-paced",
          'hipaa compliant', 'hipaa-compliant', 'lorem ipsum', '[insert', 'TODO']


class Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.bad, self.links, self.h2, self.text = set(), [], 0, []

    def handle_starttag(self, tag, attrs):
        if tag not in ALLOWED:
            self.bad.add(tag)
        if tag == 'h2':
            self.h2 += 1
        if tag == 'a':
            self.links.append(dict(attrs).get('href', ''))

    def handle_data(self, d):
        self.text.append(d)


def main(path):
    p = pathlib.Path(path)
    problems = []
    try:
        a = json.loads(p.read_text())
    except Exception as e:
        print('NOT VALID JSON:', e)
        return 1
    slug = p.parent.name
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+){1,10}', slug):
        problems.append(f'slug "{slug}" must be lowercase words joined by hyphens')
    t = a.get('title', '')
    if not (20 <= len(t) <= 70):
        problems.append(f'title length {len(t)} (want 20-70, ideally under 65)')
    d = a.get('description', '')
    if not (110 <= len(d) <= 170):
        problems.append(f'description length {len(d)} (want 140-160)')
    if a.get('category') not in CATEGORIES:
        problems.append(f'category must be one of {sorted(CATEGORIES)}')
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', a.get('date', '')):
        problems.append('date must be YYYY-MM-DD')
    if not a.get('image_query') or len(a.get('image_query', '').split()) > 4:
        problems.append('image_query must be 1-4 simple visual words (e.g. "team meeting")')
    if len(a.get('image_queries') or []) < 2:
        problems.append('give 2-3 fallback photo searches in image_queries')
    if not a.get('image_alt'):
        problems.append('image_alt missing')
    fb = p.parent / a.get('image_fallback', 'cover-fallback.png')
    if not fb.is_file():
        problems.append(f'fallback image {fb.name} not found (run tools/make_cover.py)')
    srcs = a.get('sources') or []
    if len(srcs) < 3:
        problems.append('need at least 3 sources')
    for s in srcs:
        if not str(s.get('url', '')).startswith('https://'):
            problems.append(f'source URL must start with https:// : {s.get("url")}')
    body = a.get('body_html', '')
    tp = Tags()
    tp.feed(body)
    if tp.bad:
        problems.append(f'tags not allowed in body_html: {sorted(tp.bad)}')
    words = len(' '.join(tp.text).split())
    if not (900 <= words <= 1800):
        problems.append(f'body is {words} words (want 1,000-1,500)')
    if not re.match(r'\s*<h2>\s*Key takeaways\s*</h2>\s*<ul>', body, re.I):
        problems.append('body_html must start with <h2>Key takeaways</h2><ul> and 3 bullets')
    m = re.search(r'<h2>\s*Frequently asked questions\s*</h2>(.*)$', body, re.I | re.S)
    if not m:
        problems.append('end with <h2>Frequently asked questions</h2> and 3-4 <h3>question</h3><p>answer</p> pairs')
    else:
        pairs = re.findall(r'<h3>(.*?)</h3>\s*<p>(.*?)</p>', m.group(1), re.S)
        if not (3 <= len(pairs) <= 5):
            problems.append(f'FAQ has {len(pairs)} question/answer pairs (want 3-4)')
        if '<h2' in m.group(1):
            problems.append('the FAQ must be the last section')
    kw = (a.get('keyword') or '').strip().lower()
    if not kw:
        problems.append('keyword missing')
    else:
        first100 = ' '.join(' '.join(tp.text).split()[:130]).lower()
        if kw not in t.lower() and not all(w in t.lower() for w in kw.split()):
            problems.append(f'primary keyword "{kw}" should appear in the title')
        if kw not in first100 and not all(w in first100 for w in kw.split()):
            problems.append(f'primary keyword "{kw}" should appear in the first 100 words')
    if not a.get('keyword_data'):
        problems.append('keyword_data missing (Ubersuggest numbers or "not checked")')
    outbound = [l for l in tp.links if l.startswith('https://') and 'goautomexa.com' not in l]
    if len(outbound) < 3:
        problems.append(f'only {len(outbound)} inline links to sources (want at least 3)')
    if tp.h2 < 3:
        problems.append(f'only {tp.h2} <h2> sections (want 3-6)')
    internal = [l for l in tp.links if l.startswith('/')]
    if len(internal) < 2:
        problems.append('add 2-3 internal links (e.g. /ai-chatbot, /services, /contact)')
    for l in sorted(set(tp.links)):
        if not (l.startswith('https://') or re.fullmatch(r'/[a-z0-9/_-]*', l)):
            problems.append(f'bad link: {l}')
    low = (t + ' ' + d + ' ' + ' '.join(tp.text)).lower()
    for b in BANNED:
        if b.lower() in low:
            problems.append(f'remove banned phrase: "{b}"')
    idx = json.loads((p.parent.parent.parent / 'index.json').read_text())
    if not any(e.get('slug') == slug for e in idx.get('articles', [])):
        problems.append('slug not listed in index.json')
    others = [e['slug'] for e in idx.get('articles', []) if e.get('slug') != slug and not e.get('unpublish')]
    if others and not any(l.startswith('/blog/') and l[6:].strip('/') in others for l in internal):
        problems.append('link to at least one earlier related article (/blog/<slug> from index.json)')
    if problems:
        print('PROBLEMS:\n- ' + '\n- '.join(problems))
        return 1
    print(f'OK: {slug} ({words} words, {len(srcs)} sources, {tp.h2} sections)')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
