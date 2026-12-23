"""Rebuild the bilingual practice index. Pass a companion source directory to refresh from TeX and the published PDF."""
from collections import Counter
from hashlib import sha256
from html import escape
import argparse
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / 'public'
PDF = PUBLIC / 'resources/macau-school-math-competition-2019-2026/solution-companion.pdf'
RECORDS = ROOT / 'scripts/topic-practice.json'
ARCHIVE = 'teaching/macau-school-math-competition'
TOPICS = {
    103: ('algebra', '代數與方程', 'Algebra and equations'),
    64: ('number-theory', '數論', 'Number theory'),
    48: ('geometry', '幾何與三角', 'Geometry and trigonometry'),
    44: ('inequalities', '不等式與最優化', 'Inequalities and optimisation'),
    36: ('games', '組合與博弈', 'Combinatorics and games'),
    26: ('analysis', '數列、函數與分析', 'Sequences, functions, and analysis'),
    3: ('mixed', '混合／基礎', 'Mixed or foundational'),
}


def need(ok, detail):
    if not ok:
        raise ValueError(detail)


def extract(source, fingerprint):
    aux = (source / 'public-companion.aux').read_text('utf8')
    mapped = (source / 'appendices/knowledge-map.tex').read_text('utf8')
    refs = re.findall(r'\\newlabel\{q:([^:]+):(\d+)\}\{\{.*?\}\{(\d+)\}', aux)
    body = subprocess.check_output(['pdftotext', '-layout', str(PDF), '-']).decode('utf8')
    headings = [(p, m[1]) for p, page in enumerate(body.split('\f'))
                for m in re.finditer(r'Question\s+(\d+)\s+題目\s*\1\b', page)]
    need(len(refs) == len(headings) == 214, 'Unexpected question count')
    rows = {}
    shifted = 0
    for (division, q, anchor), (page, visible) in zip(refs, headings):
        # The PDF has a cover.  A label can be left on the preceding page.
        need(q == visible and 0 <= page - int(anchor) <= 1, (division, q, page, anchor))
        shifted += int(page != int(anchor))
        year, level = division.rsplit('-', 1)
        rows[f'{division}:{q}'] = [year, level, int(q), page, []]
    for section in mapped.split(r'\subsection*')[1:]:
        n = int(re.search(r'\((\d+) questions\)', section)[1])
        for key in re.findall(r'\\hyperref\[q:([^\]]+)\]', section):
            rows[key][-1].append(TOPICS[n][0])
    print(f'Verified {len(rows)} headings, corrected {shifted} label pages')
    return {'pdfSha256': fingerprint, 'rows': list(rows.values())}


def validate(data, fingerprint):
    need(data['pdfSha256'] == fingerprint, 'Rebuild with --source after updating the companion')
    rows = data['rows']
    need(len(set(tuple(r[:3]) for r in rows)) == len(rows) == 214, 'Missing or repeated question')
    need(all(tags and len(tags) == len(set(tags)) for *_, tags in rows), 'Bad topic assignment')
    counts = Counter(tag for *_, tags in rows for tag in tags)
    need(counts == {v[0]: n for n, v in TOPICS.items()}, counts)
    need(len({(r[0], r[1]) for r in rows}) == 16, 'Division count')


def update(rows, zh, check):
    loc = 'zh/' if zh else ''
    archive = PUBLIC / loc / ARCHIVE
    index = archive / 'index.html'
    old = index.read_text('utf8')
    films = {}
    script = '<script defer src="/math-olympiad/directory/clip-anchor.js"></script>'
    for p in archive.glob('*-senior/index.html'):
        html = p.read_text('utf8')
        films[p.parent.name] = set(map(int, re.findall(r'id="question-(\d+)"', html)))
        if script not in html:
            need(not check and '</head>' in html, f'Rebuild {p}')
            p.write_text(html.replace('</head>', script + '</head>', 1), 'utf8', newline='\n')
    need(sum(map(len, films.values())) == 42, 'Unexpected film count')
    film_keys = {(f'{y}-{d}', q) for y, d, q, *_ in rows}
    need(all((k, q) in film_keys for k in films for q in films[k]), 'Unmatched clip')
    records = [[y, d, q, p, tags, q in films.get(f'{y}-{d}', set())] for y, d, q, p, tags in rows]
    pdf = '/math-olympiad/' + PDF.relative_to(PUBLIC).as_posix()
    official = json.loads(PDF.with_name('manifest.json').read_text('utf-8-sig'))['official_source']['archive_url']
    def t(cn, en):
        return cn if zh else en
    def options(pairs):
        return ''.join(f'<option value="{v}">{name}</option>' for v, name in pairs)
    years = options((y, y.replace('-', '/')) for y in sorted({r[0] for r in rows}, reverse=True))
    labels = options([('junior', t('初中組','Junior')), ('senior',t('高中組','Senior'))])
    buttons = ''.join(f'<button type="button" data-topic="{slug}" aria-pressed="false">{t(cn,en)} <span>{n}</span></button>'
                      for n, (slug, cn, en) in TOPICS.items())
    heading = t('按知識點跨年練習', 'Practise by topic across years')
    hint = t('選擇一個知識點，再按年份或組別縮小範圍。同一題可以屬於多個範疇。',
             'Choose a topic, then narrow by year or division. A problem can belong to several topics.')
    block = f'''<div id="mc-practice" data-pdf="{pdf}" data-source="{escape(official)}">
<p>{hint}</p>
<a class="mc-map" href="{pdf}#page=243">{t('查看讀本知識地圖（第 242 頁）','Knowledge map in the companion (p. 242)')} ↗</a>
<div class="mc-interactive" hidden>
<div class="mc-topics" role="group" aria-labelledby="mc-topics-title">{buttons}</div>
<div class="mc-practice-controls">
<label>{t('年份','Year')}<select id="mc-year"><option value="">{t('全部年份','All years')}</option>{years}</select></label>
<label>{t('組別','Division')}<select id="mc-level"><option value="">{t('全部組別','All divisions')}</option>{labels}</select></label>
<button id="mc-reset" type="button">{t('重設','Reset')}</button></div>
<p id="mc-summary" role="status"></p>
<ul id="mc-results" aria-labelledby="mc-summary"></ul>
<button id="mc-more" type="button" hidden>{t('顯示所有相符題目','Show all matching problems')}</button>
</div>
<script type="application/json" id="mc-rows">{json.dumps(records,separators=(',',':'))}</script>
<script defer src="/math-olympiad/directory/topic-practice.js"></script>
</div>'''
    pattern = r'(<section [^>]*aria-labelledby="mc-topics-title"[^>]*>.*?<h2 id="mc-topics-title"[^>]*>).*?</section>'
    new, n = re.subn(pattern, lambda m: m[1]+heading+'</h2></div>'+block+'</section>', old, flags=re.S)
    need(n == 1, str(index))
    css = '<link rel="stylesheet" href="/math-olympiad/directory/topic-practice.css">'
    if css not in new:
        new = new.replace('</head>', css+'</head>', 1)
    need(css in new, 'Missing styles')
    if check:
        need(old == new, f'Rebuild {index}')
    elif old != new:
        index.write_text(new, 'utf8', newline='\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    fingerprint = sha256(PDF.read_bytes()).hexdigest()
    data = extract(args.source, fingerprint) if args.source else json.loads(RECORDS.read_text('utf8'))
    validate(data, fingerprint)
    if args.source:
        if args.check:
            need(data == json.loads(RECORDS.read_text('utf8')), 'Source records mismatch')
        else:
            RECORDS.write_text(json.dumps(data, separators=(',', ':')) + '\n', 'utf8', newline='\n')
    for lang in (False, True):
        update(data['rows'], lang, args.check)
    print('214 questions / 324 tags / 42 videos / both languages')
