import html, re, os, sys

SITE = sys.argv[1]
STYLE = sys.argv[2]  # folder with draft texts
os.makedirs(os.path.join(SITE, 'research'), exist_ok=True)

HEAD = '''<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | Threshold Health Institute</title>
<meta name="description" content="{desc}">
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Source+Serif+4:opsz,wght@8..60,400;8..60,600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}styles.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="{root}index.html">
      <svg width="32" height="32" viewBox="0 0 32 32" aria-hidden="true"><rect x="1" y="1" width="30" height="30" fill="none" stroke="#0E1B2C" stroke-width="2"/><line x1="1" y1="20" x2="31" y2="20" stroke="#0B6E69" stroke-width="3"/></svg>
      Threshold Health Institute
    </a>
    <nav class="nav" aria-label="Main">
      <a href="{root}research.html">Research</a>
      <a href="{root}global-lessons.html">Global lessons</a>
      <a href="{root}approach.html">Our approach</a>
      <a href="{root}about.html">About</a>
      <a class="btn" href="mailto:hello@thresholdhealthinstitute.com">Contact</a>
    </nav>
  </div>
</header>
<main id="main">
'''
FOOT = '''</main>
<footer class="site-footer">
  <div class="wrap">
    <p>© 2026 Threshold Health Institute · Founded by Shammi Arora</p>
    <nav aria-label="Footer">
      <a href="{root}approach.html">Funding</a>
      <a href="mailto:hello@thresholdhealthinstitute.com">Contact</a>
      <a href="{root}privacy.html">Privacy</a>
    </nav>
  </div>
</footer>
<script src="{root}site.js"></script>
</body>
</html>
'''

def esc(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'\*(.+?)\*', r'<em>\1</em>', t)
    t = re.sub(r'(https?://[^\s<]+?)(\.?)(?=\s|$|;)', lambda m: f'<a href="{m.group(1)}">{m.group(1)}</a>{m.group(2)}', t)
    t = re.sub('[⁰¹²³⁴⁵⁶⁷⁸⁹]+', '', t)
    return t

def article(slug, kicker, title, date, desc, blocks, notes, bib):
    body = [f'<article class="article">', f'<p class="kicker">{kicker}</p>', f'<h1>{html.escape(title)}</h1>',
            f'<p class="byline">Shammi Arora · {date} · Threshold Health Institute</p>']
    for b in blocks:
        kind, val = b
        if kind == 'h': body.append(f'<h2>{html.escape(val)}</h2>')
        elif kind == 'p': body.append(f'<p>{esc(val)}</p>')
        elif kind == 'fig': body.append(val)
    body.append('<section class="bib"><h2>Bibliography</h2>' + ''.join(f'<p>{esc(x)}</p>' for x in bib) + '</section>')
    body.append('<p style="margin-top:40px"><a href="../research.html">← All research</a></p></article>')
    out = HEAD.format(title=html.escape(title), desc=html.escape(desc), root='../') + '\n'.join(body) + FOOT.format(root='../')
    open(os.path.join(SITE, 'research', slug + '.html'), 'w').write(out)

# ---------- charts (static SVG, same design as the doc charts) ----------
NAVY, TEAL, GREY, MUTED, GRID = '#0E1B2C', '#0B6E69', '#C4C6BC', '#5A6575', '#E6E6E1'

def funding_chart():
    rows = [('1950s', '1949/50 to 1959/60', 2.0, False), ('1980s', '1980/81 to 1990/91', 2.0, False),
            ('2000s', '1999/2000 to 2009/10', 6.3, False), ('2010s', '2010/11 to 2019/20', 1.4, False),
            ('Planned', '2025/26 to 2028/29', 2.3, True)]
    avg = 3.6
    left, right, y0, base = 64, 720, 80, 320
    band = (right - left) / len(rows); bw = band * 0.5
    y = lambda v: base - v / 7 * (base - y0 - 20)
    s = [f'<svg viewBox="0 0 760 380" role="img" aria-label="NHS funding has swung between boom and squeeze around a 3.6% average" font-family="Inter, sans-serif" font-size="12">',
         f'<text x="{left}" y="30" font-size="16" font-weight="600" fill="{NAVY}">NHS funding has swung between boom and squeeze around a 3.6% average</text>',
         f'<text x="{left}" y="52" fill="{MUTED}">Average real-terms growth in NHS funding, % a year, by period</text>',
         f'<line x1="{left}" x2="{right}" y1="{base}" y2="{base}" stroke="#9AA0A8"/>']
    for i, (p, lab, g, planned) in enumerate(rows):
        x = left + i * band + (band - bw) / 2; cx = left + i * band + band / 2
        fill = f'fill="{GREY}" fill-opacity="0.4" stroke="#9AA0A8" stroke-dasharray="4 3"' if planned else f'fill="{GREY}"'
        s.append(f'<rect x="{x:.1f}" y="{y(g):.1f}" width="{bw:.1f}" height="{base - y(g):.1f}" {fill}><title>{lab}: {g:.1f}% a year</title></rect>')
        s.append(f'<text x="{cx:.1f}" y="{y(g) - 8:.1f}" text-anchor="middle" font-size="13" font-weight="600" fill="{NAVY}">{g:.1f}%</text>')
        s.append(f'<text x="{cx:.1f}" y="{base + 18}" text-anchor="middle" fill="{NAVY}">{p}</text>')
        s.append(f'<text x="{cx:.1f}" y="{base + 34}" text-anchor="middle" font-size="11" fill="{MUTED}">{lab}</text>')
    s.append(f'<line x1="{left}" x2="{right}" y1="{y(avg):.1f}" y2="{y(avg):.1f}" stroke="{MUTED}" stroke-dasharray="5 4"/>')
    s.append(f'<text x="{right}" y="{y(avg) - 6:.1f}" text-anchor="end" fill="{MUTED}">Long-run average, {avg:.1f}%</text></svg>')
    return '\n'.join(s)

def waiting_chart():
    rows = [('Oct 25', 7.40), ('Nov', 7.31), ('Dec', 7.29), ('Jan 26', 7.25), ('Feb', 7.22), ('Mar', 7.11), ('Apr', 7.22),
            ('May', 7.28), ('Jun', 7.27), ('Jul', 7.33), ('Aug', 7.37), ('Sep', 7.38)]
    left, right, y0, base, lo, hi = 64, 720, 90, 330, 7.0, 7.5
    step = (right - left) / (len(rows) - 1)
    x = lambda i: left + i * step; y = lambda v: base - (v - lo) / (hi - lo) * (base - y0)
    mi = min(range(len(rows)), key=lambda i: rows[i][1])
    rise = round((rows[-1][1] - rows[mi][1]) * 1000)
    s = [f'<svg viewBox="0 0 760 380" role="img" aria-label="England\'s waiting list is rising again after a winter fall" font-family="Inter, sans-serif" font-size="12">',
         f'<text x="{left}" y="30" font-size="16" font-weight="600" fill="{NAVY}">England\'s waiting list is rising again after a winter fall</text>',
         f'<text x="{left}" y="52" fill="{MUTED}">Up about {rise},000 pathways since March; RTT pathways waiting to start treatment, millions</text>']
    for t in [7.0, 7.1, 7.2, 7.3, 7.4, 7.5]:
        s.append(f'<line x1="{left}" x2="{right}" y1="{y(t):.1f}" y2="{y(t):.1f}" stroke="{GRID}"/><text x="{left - 8}" y="{y(t) + 4:.1f}" text-anchor="end" fill="{MUTED}">{t:.1f}</text>')
    pts = [f'{x(i):.1f},{y(v):.1f}' for i, (_, v) in enumerate(rows)]
    s.append(f'<polyline points="{" ".join(pts[:mi + 1])}" fill="none" stroke="{GREY}" stroke-width="2.5"/>')
    s.append(f'<polyline points="{" ".join(pts[mi:])}" fill="none" stroke="{TEAL}" stroke-width="3"/>')
    for i, (m, v) in enumerate(rows):
        s.append(f'<circle cx="{x(i):.1f}" cy="{y(v):.1f}" r="4" fill="{TEAL if i >= mi else GREY}"><title>{m}: {v:.2f} million</title></circle>')
        s.append(f'<text x="{x(i):.1f}" y="{base + 20}" text-anchor="middle" fill="{MUTED}">{m}</text>')
    s.append(f'<text x="{x(0):.1f}" y="{y(rows[0][1]) - 12:.1f}" font-weight="600" fill="{NAVY}">{rows[0][1]:.2f}m</text>')
    s.append(f'<text x="{x(mi):.1f}" y="{y(rows[mi][1]) + 22:.1f}" text-anchor="middle" font-weight="600" fill="{NAVY}">{rows[mi][1]:.2f}m</text>')
    s.append(f'<text x="{x(len(rows) - 1):.1f}" y="{y(rows[-1][1]) - 12:.1f}" text-anchor="end" font-weight="600" fill="{TEAL}">{rows[-1][1]:.2f}m</text></svg>')
    return '\n'.join(s)

def fig(svg, cap):
    return f'<figure>{svg}<figcaption>{html.escape(cap)}</figcaption></figure>'

# ---------- launch paper ----------
P = [p for p in open(os.path.join(STYLE, 'draft_v3.txt')).read().split('\n\n') if p.strip()]
assert len(P) == 17, len(P)
paper_blocks = [('h', 'Summary'), ('p', P[0]),
    ('h', '1948: the founding bargain'), ('p', P[1]), ('p', P[2]), ('p', P[3]),
    ('h', 'The early panic and the Guillebaud Report'), ('p', P[4]), ('p', P[5]),
    ('h', 'The long-run pattern'), ('p', P[6]), ('p', P[7]),
    ('h', 'Feast and famine'), ('p', P[8]),
    ('fig', fig(funding_chart(), 'Figure 1. Average real-terms growth in NHS funding by period. Sources: Health Foundation, UK NHS spending by decade (1950s figure approximate; 2010s is 2010/11 to 2019/20); planned figure from Health Foundation, England DHSC budget, 2025/26 to 2028/29, updated November 2026.')),
    ('p', P[9]), ('p', P[10]),
    ('h', 'The pandemic and after'), ('p', P[11]), ('p', P[12]), ('p', P[13]),
    ('h', 'The lesson: productivity is now the central question'), ('p', P[14]), ('p', P[15]), ('p', P[16])]
paper_notes = open(os.path.join(STYLE, 'paper_notes.txt')).read().strip().split('\n')
paper_bib = open(os.path.join(STYLE, 'paper_bib.txt')).read().strip().split('\n\n')
article('nhs-funding-history', 'Policy briefing · Value for money', 'Seventy-eight years of feast and famine: a short history of NHS funding',
        '28 November 2026', 'A short history of NHS funding since 1948, and why the timing of funding has mattered as much as its level.',
        paper_blocks, paper_notes, paper_bib)

# ---------- waiting list snapshot ----------
S = [p for p in open(os.path.join(STYLE, 'snap.txt')).read().split('\n\n') if p.strip()]
S_marked = open(os.path.join(STYLE, 'snap_marked.txt')).read().strip().split('\n\n')
snap_blocks = [('fig', fig(waiting_chart(), 'Figure 1. Referral to treatment pathways waiting to start treatment, England, October 2025 to September 2026, as first published each month. Source: NHS England RTT statistics, as reported by PA Media and COVER.'))] + [('p', p) for p in S_marked]
snap_notes = open(os.path.join(STYLE, 'snap_notes.txt')).read().strip().split('\n')
snap_bib = open(os.path.join(STYLE, 'snap_bib.txt')).read().strip().split('\n\n')
article('waiting-list-rising-again', 'Data snapshot · Productivity', 'The NHS waiting list is rising again', '28 November 2026',
        "England's elective waiting list has risen by about 270,000 pathways since March, despite record summer activity.",
        snap_blocks, snap_notes, snap_bib)

# ---------- flu commentary ----------
F = [p for p in open(os.path.join(STYLE, 'flu.txt')).read().split('\n\n') if p.strip()]
flu_bib = open(os.path.join(STYLE, 'flu_bib.txt')).read().strip().split('\n\n')
article('flu-jab-uptake', 'News commentary · Costing the shifts', 'Record flu jab numbers hide falling uptake among older people', '7 December 2026',
        "A record 17.4 million flu jabs this winter, but uptake among people aged 65 and over has fallen as England's early flu wave fills hospital beds.",
        [('p', p) for p in F], [], flu_bib)

# ---------- research library ----------
items = [
 ('2026-12-07', '7 December 2026', 'News commentary', 'shifts', 'Record flu jab numbers hide falling uptake among older people', 'research/flu-jab-uptake.html'),
 ('2026-11-28', '28 November 2026', 'Data snapshot', 'productivity', 'The NHS waiting list is rising again', 'research/waiting-list-rising-again.html'),
 ('2026-11-28b', '28 November 2026', 'Policy briefing', 'value', 'Seventy-eight years of feast and famine: a short history of NHS funding', 'research/nhs-funding-history.html'),
 ('2026-12-17', '17 December 2026', 'Global lesson', 'global', "Denmark's cancer fast-track pathways", None),
 ('2026-12-22', '22 December 2026', 'Data snapshot', 'productivity', 'The online GP boom', None),
 ('2026-12-24', '24 December 2026', 'Policy briefing', 'productivity', 'Is the 2% productivity target the right one?', None),
 ('2026-12-31', '31 December 2026', 'Global lesson', 'global', "New Zealand's PHARMAC and medicine prices", None),
]
themes = [('all', 'All'), ('productivity', 'NHS productivity'), ('shifts', 'Costing the shifts'), ('value', 'Value for money'), ('return', 'The wider return'), ('global', 'Global lessons')]
lis = []
for _, d, fmt, th, t, url in sorted(items, key=lambda r: r[0], reverse=True):
    label = dict(themes)[th]
    tag = fmt if th == 'global' else f'{fmt} · {label}'
    if url:
        lis.append(f'<li data-theme="{th}"><span class="date">{d}</span><div class="what"><span class="tag">{tag}</span><a href="{url}">{html.escape(t)}</a></div></li>')
    else:
        lis.append(f'<li data-theme="{th}" class="soon"><span class="date">Coming {d}</span><div class="what"><span class="tag">{tag}</span><span class="t">{html.escape(t)}</span></div></li>')
btns = ''.join(f'<button type="button" data-filter="{k}" aria-pressed="{"true" if k == "all" else "false"}">{v}</button>' for k, v in themes)
lib = f'''<section class="article" style="max-width:960px">
<p class="kicker">Research</p>
<h1>All publications</h1>
<p>Briefings, data snapshots and global lessons from Threshold Health Institute, newest first. Every piece lists its sources in a full bibliography.</p>
<div class="filters" role="group" aria-label="Filter by theme">{btns}</div>
<ul class="library" id="library">{''.join(lis)}</ul>
<p id="empty" style="display:none;margin-top:24px">Nothing published under this theme yet. <a href="mailto:hello@thresholdhealthinstitute.com">Get in touch</a> if you would like to hear when it is.</p>
</section>
<script>
document.querySelectorAll('.filters button').forEach(function (b) {{
  b.addEventListener('click', function () {{
    var f = b.getAttribute('data-filter'), shown = 0;
    document.querySelectorAll('.filters button').forEach(function (x) {{ x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); }});
    document.querySelectorAll('#library li').forEach(function (li) {{
      var on = f === 'all' || li.getAttribute('data-theme') === f; li.style.display = on ? '' : 'none'; if (on) shown++;
    }});
    document.getElementById('empty').style.display = shown ? 'none' : '';
  }});
}});
</script>
'''
open(os.path.join(SITE, 'research.html'), 'w').write(HEAD.format(title='Research', desc='All publications from Threshold Health Institute.', root='') + lib + FOOT.format(root=''))
print('built')

# ---------- section pages (Global lessons, Our approach, About) ----------
import json
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sections.json')))
secs = D['secs']
glob_list = [(d, t, u) for _, d, fmt, th, t, u in items if th == 'global']
gl = ''.join(f'<li data-theme="global"{"" if u else " class=soon"}><span class="date">{("" if u else "Coming ")}{d}</span><div class="what"><span class="tag">Global lesson</span>' + (f'<a href="{u}">{html.escape(t)}</a>' if u else f'<span class="t">{html.escape(t)}</span>') + '</div></li>' for d, t, u in glob_list)
extra = {
 'global': f'<section class="article" style="max-width:960px"><p class="kicker">Global lessons series</p><h1>What the NHS can learn from abroad</h1><p>Short, costed studies of how other health systems tackle the problems the NHS faces, and whether their answers would work here.</p><ul class="library">{gl}</ul></section>',
 'approach': '',
 'about': '<section class="white"><div class="wrap section split"><div class="left"><p class="eyebrow">The name</p><h2 class="h2">Why Threshold?</h2></div><div class="right principles"><div><h3>A health economics idea</h3><p>When NICE decides whether the NHS should pay for a treatment, it compares the cost of each extra year of good health with a threshold. Below it, the treatment is usually judged good value.</p></div><div><h3>A question for the whole NHS</h3><p>The same logic applies far beyond new drugs: every pound spent on staff, buildings or services should clear the bar of buying as much health as possible.</p></div><div><h3>Independent by design</h3><p>No party line and no commercial interest: just the evidence, set out with its sources so readers can check it.</p></div><div><h3>Built for decision makers</h3><p>Short, readable analysis for the officials and journalists who shape how NHS money is spent.</p></div></div></div></section>',
}
pages = [('global-lessons', 'Global lessons', 'global', 'What other health systems do better, what it costs, and whether it would work in the NHS.'),
         ('approach', 'Our approach', 'approach', 'How Threshold Health Institute works: non-partisan, openly funded and fully referenced.'),
         ('about', 'About', 'about', 'About Shammi Arora and Threshold Health Institute.')]
for slug, title, key, desc in pages:
    body = secs[key] + extra[key]
    open(os.path.join(SITE, slug + '.html'), 'w').write(HEAD.format(title=title, desc=html.escape(desc), root='') + body + FOOT.format(root=''))
print('pages built')

# ---------- sitemap.xml and robots.txt (help Google find every page) ----------
BASE = 'https://thresholdhealthinstitute.com/'
urls = [''] + [p + '.html' for p in ('research', 'global-lessons', 'approach', 'about', 'privacy')]
urls += [u for _, _, _, _, _, u in items if u]
open(os.path.join(SITE, 'sitemap.xml'), 'w').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join(f'  <url><loc>{BASE}{u}</loc></url>\n' for u in urls) + '</urlset>\n')
open(os.path.join(SITE, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n')
print('sitemap built')
