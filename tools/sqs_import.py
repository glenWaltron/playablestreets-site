#!/usr/bin/env python3
"""Convert the Squarespace export (crawled HTML + ?format=json) into plain static HTML.

Usage: python3 sqs_import.py CRAWL_DIR OUT_DIR

CRAWL_DIR must contain html/<name>.html and json/<name>.json for each page
(name = URL path with "/" replaced by "_", "index" for the home page).
Writes pages to OUT_DIR/<path>/index.html, a list of images to download in
OUT_DIR/../import-images.json and a report in OUT_DIR/../import-report.json.
"""
import html as htmlmod
import json
import os
import re
import sys
from datetime import datetime, timezone
from urllib.parse import urlparse, unquote

from bs4 import BeautifulSoup, NavigableString, Tag, Comment

CRAWL, OUT = sys.argv[1], sys.argv[2]
SITE = 'https://www.playablestreets.com'

images = {}      # source url -> local path
report = {'videos': [], 'forms': [], 'embeds': [], 'code': [], 'unknown_blocks': [], 'pages': []}

# ---------------------------------------------------------------- helpers

def slugify(s):
    s = unquote(unquote(s)).lower()
    s = re.sub(r'[^a-z0-9.]+', '-', s).strip('-')
    return s or 'image'


def page_slug(path):
    return path.strip('/').replace('/', '-') or 'home'


def img_local(url, page):
    if not url:
        return None
    if url.startswith('//'):
        url = 'https:' + url
    url = url.split('?')[0]
    if 'squarespace' not in url:
        return url
    if url in images:
        return images[url]
    name = os.path.basename(urlparse(url).path) or 'image'
    base, ext = os.path.splitext(slugify(name))
    ext = ext.lower()
    if ext not in ('.jpg', '.jpeg', '.png', '.gif', '.webp'):
        ext = '.jpg'
    if ext == '.jpeg':
        ext = '.jpg'
    folder = '/images/' + page_slug(page)
    cand = f'{folder}/{base[:60]}{ext}'
    used = set(images.values())
    i = 2
    while cand in used:
        cand = f'{folder}/{base[:60]}-{i}{ext}'
        i += 1
    images[url] = cand
    return cand


def fix_href(href):
    if not href:
        return href
    href = href.strip()
    for pre in ('https://www.playablestreets.com', 'http://www.playablestreets.com',
                'https://playablestreets.com', 'http://playablestreets.com'):
        if href.startswith(pre):
            href = href[len(pre):] or '/'
            break
    if href in ('/home', '/home/'):
        href = '/'
    if href.startswith('/home#'):
        href = '/' + href[5:]
    if href.startswith('/s/'):
        report.setdefault('file_links', []).append(href)
        href = '/files/' + href[3:]
    return href

ALLOWED = {'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'a', 'strong', 'em', 'b', 'i', 'u', 'ul', 'ol', 'li',
           'br', 'blockquote', 'hr', 's', 'sup', 'sub', 'code', 'pre'}


def clean_rich(node, page):
    """Return cleaned inner HTML of a rich text container."""
    node = BeautifulSoup(str(node), 'html.parser')
    for t in node.find_all(['style', 'script', 'noscript']):
        t.decompose()
    for c in node.find_all(string=lambda s: isinstance(s, Comment)):
        c.extract()
    for t in list(node.find_all(True)):
        if t.name not in ALLOWED and t.name != 'img':
            t.unwrap()
            continue
        attrs = dict(t.attrs)
        t.attrs = {}
        style = attrs.get('style', '') or ''
        if t.name == 'a':
            t['href'] = fix_href(attrs.get('href', ''))
            if attrs.get('target') == '_blank':
                t['target'] = '_blank'
                t['rel'] = 'noopener'
        elif t.name == 'img':
            src = attrs.get('data-src') or attrs.get('src')
            t['src'] = img_local(src, page)
            t['alt'] = attrs.get('alt', '')
            t['loading'] = 'lazy'
        if 'text-align:center' in style.replace(' ', ''):
            t['class'] = 'center'
        elif 'text-align:right' in style.replace(' ', ''):
            t['class'] = 'right'
        if attrs.get('id') and t.name != 'a':
            t['id'] = attrs['id']
    # drop empty paragraphs at the very start/end only (Squarespace spacing)
    out = str(node).strip()
    out = re.sub(r'(<p>\s*</p>\s*)+$', '', out)
    out = re.sub(r'^(\s*<p>\s*</p>)+', '', out)
    return out


def esc(s):
    return htmlmod.escape(s or '', quote=True)

# ---------------------------------------------------------------- blocks

def block_kind(b):
    k = b.get('data-sqsp-block')
    if k:
        return k
    for c in b.get('class', []):
        if c.startswith('sqs-block-') and c not in ('sqs-block-content', 'sqs-block-website-component'):
            return c[10:]
    return '?'


def figure(src, alt, caption='', link=None, page=''):
    local = img_local(src, page)
    if not local:
        return ''
    img = f'<img src="{esc(local)}" alt="{esc(alt)}" loading="lazy">'
    if link:
        img = f'<a href="{esc(fix_href(link))}">{img}</a>'
    cap = f'<figcaption>{caption}</figcaption>' if caption else ''
    return f'<figure>{img}{cap}</figure>'


def first_img(b):
    img = b.find('img', attrs={'data-src': True}) or b.find('img', attrs={'data-image': True}) or b.find('img', src=True)
    if not img:
        return None, ''
    src = img.get('data-src') or img.get('data-image') or img.get('src')
    return src, img.get('alt', '')


def convert_block(b, page):
    k = block_kind(b)
    if k != 'code':
        for t in b.find_all(['style', 'script']):
            t.decompose()
    if k in ('text', 'html', 'website-component'):
        c = b.select_one('.sqs-html-content') or b.select_one('.sqs-block-content')
        if not c:
            return ''
        inner = clean_rich(c.decode_contents(), page)
        return f'<div class="text">{inner}</div>' if inner.strip() else ''
    if k in ('image', 'image-classic'):
        src, alt = first_img(b)
        cap_el = b.select_one('.image-caption') or b.select_one('figcaption')
        caption = clean_rich(cap_el.decode_contents(), page) if cap_el else ''
        caption = re.sub(r'^<p>(.*)</p>$', r'\1', caption, flags=re.S)
        a = b.find('a', href=True)
        # image card titles/buttons
        title_el = b.select_one('.image-title')
        sub_el = b.select_one('.image-subtitle')
        btn = b.select_one('.image-button a')
        extra = ''
        if title_el:
            extra += f'<div class="text">{clean_rich(title_el.decode_contents(), page)}</div>'
        if sub_el:
            extra += f'<div class="text">{clean_rich(sub_el.decode_contents(), page)}</div>'
        if btn:
            extra += f'<p class="button"><a href="{esc(fix_href(btn.get("href")))}">{esc(btn.get_text(" ", strip=True))}</a></p>'
        link = a.get('href') if a and not btn and a.get('href') not in (None, '', '#') else None
        return figure(src, alt, caption, link, page) + extra
    if k == 'gallery':
        out = []
        seen_src = set()
        for s in b.select('.slide'):
            img = s.find('img')
            if not img:
                continue
            src = img.get('data-src') or img.get('data-image') or img.get('src')
            if src in seen_src:
                continue
            seen_src.add(src)
            meta = s.select_one('.meta')
            cap = ''
            if meta:
                t = meta.select_one('.meta-title')
                d = meta.select_one('.meta-description')
                parts = []
                if t and t.get_text(strip=True):
                    parts.append(f'<strong>{esc(t.get_text(" ", strip=True))}</strong>')
                if d and d.get_text(strip=True):
                    parts.append(clean_rich(d.decode_contents(), page))
                cap = ' '.join(parts)
            link = s.get('data-click-through-url') or None
            out.append(figure(src, img.get('alt', ''), cap, link, page))
        if not out:
            for img in b.find_all('img'):
                out.append(figure(img.get('data-src') or img.get('src'), img.get('alt', ''), '', None, page))
        return '<div class="gallery">' + ''.join(out) + '</div>'
    if k == 'video':
        nv = b.select_one('.sqs-native-video')
        if nv:
            cfg = json.loads(nv.get('data-config-video') or '{}')
            sett = json.loads(nv.get('data-config-settings') or '{}')
            hls = (cfg.get('alexandriaUrl') or '').replace('{variant}', 'playlist.m3u8')
            report['videos'].append({'page': page, 'type': 'squarespace', 'hls': hls,
                                     'duration': cfg.get('durationSeconds'), 'settings': sett})
            ar = cfg.get('aspectRatio') or 16 / 9
            return (f'<div class="video video-pending" style="aspect-ratio:{ar:.4f}" '
                    f'data-squarespace-hls="{esc(hls)}" data-stream-id="">'
                    f'<!-- Squarespace hosted video: move to Cloudflare Stream, then put the Stream id in data-stream-id --></div>')
        w = b.select_one('.sqs-video-wrapper')
        if w and w.get('data-html'):
            frag = BeautifulSoup(w['data-html'], 'html.parser')
            ifr = frag.find('iframe')
            if ifr:
                src = ifr.get('src', '').replace('&amp;', '&')
                report['videos'].append({'page': page, 'type': w.get('data-provider-name') or 'embed', 'url': src})
                return (f'<div class="video"><iframe src="{esc(src)}" title="{esc(ifr.get("title", "Video"))}" '
                        f'loading="lazy" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen></iframe></div>')
        bj = json.loads(b.get('data-block-json') or '{}')
        url = bj.get('url') or ''
        report['videos'].append({'page': page, 'type': 'unknown', 'url': url})
        return f'<!-- video block could not be converted: {esc(url)} -->'
    if k == 'embed':
        bj = {}
        try:
            bj = json.loads(b.get('data-block-json') or '{}')
        except Exception:
            pass
        h = bj.get('html') or ''
        if not h:
            c = b.select_one('.sqs-embed-container') or b.select_one('.sqs-block-content')
            h = c.decode_contents() if c else ''
        frag = BeautifulSoup(h, 'html.parser')
        wrap = frag.find(attrs={'data-html': True})
        if wrap:
            h = wrap['data-html']
            frag = BeautifulSoup(h, 'html.parser')
        ifr = frag.find('iframe')
        if ifr and 'embedly.com' in ifr.get('src', ''):
            from urllib.parse import parse_qs
            q = parse_qs(urlparse('https:' + ifr['src'] if ifr['src'].startswith('//') else ifr['src']).query)
            if 'src' in q:
                ifr['src'] = q['src'][0]
            elif 'url' in q:
                ifr['src'] = q['url'][0]
        report['embeds'].append({'page': page, 'url': bj.get('url') or (ifr.get('src') if ifr else ''), 'html': h[:300]})
        if ifr:
            src = ifr.get('src', '')
            cls = 'video' if any(x in src for x in ('youtube', 'vimeo')) else 'embed'
            if cls == 'video':
                report['videos'].append({'page': page, 'type': 'embed', 'url': src})
            return (f'<div class="{cls}"><iframe src="{esc(src)}" title="{esc(ifr.get("title", "Embedded content"))}" '
                    f'loading="lazy" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen></iframe></div>')
        return f'<div class="embed">{h}</div>' if h.strip() else ''
    if k == 'code':
        c = b.select_one('.sqs-code-container') or b.select_one('.sqs-block-content')
        h = c.decode_contents().strip() if c else ''
        if re.fullmatch(r'(<p id="[^"]+">\s*</p>\s*)+', h):
            return h   # in page anchors
        if re.fullmatch(r'<a class="overlay-link"[^>]*>\s*</a>', h):
            return ''
        report['code'].append({'page': page, 'html': h[:500]})
        return f'<div class="embed">{h}</div>' if h else ''
    if k == 'button':
        a = b.find('a', href=True)
        if not a:
            return ''
        return f'<p class="button"><a href="{esc(fix_href(a["href"]))}">{esc(a.get_text(" ", strip=True))}</a></p>'
    if k == 'quote':
        q = b.find('blockquote')
        src = b.select_one('.source')
        if not q:
            return ''
        for sp in q.find_all('span'):
            if sp.get_text() in ('“', '”'):
                sp.decompose()
        qt = clean_rich(q.decode_contents(), page)
        cap = f'<figcaption>{esc(src.get_text(" ", strip=True))}</figcaption>' if src else ''
        return f'<figure class="quote"><blockquote>{qt}</blockquote>{cap}</figure>'
    if k == 'accordion':
        out = []
        for li in b.select('li.accordion-item'):
            t = li.select_one('.accordion-item__title')
            d = li.select_one('.accordion-item__description')
            out.append(f'<details><summary>{esc(t.get_text(" ", strip=True) if t else "")}</summary>'
                       f'{clean_rich(d.decode_contents(), page) if d else ""}</details>')
        return '<div class="accordion">' + ''.join(out) + '</div>'
    if k in ('line', 'horizontalrule'):
        return '<hr>'
    if k in ('spacer',):
        return ''
    if k in ('social-links', 'socialaccountlinks'):
        def lab(a):
            l = a.get('aria-label') or a.get_text(strip=True)
            return 'Patreon' if 'patreon' in a['href'] else l
        links = [f'<a href="{esc(a["href"])}" target="_blank" rel="noopener">{esc(lab(a))}</a>'
                 for a in b.find_all('a', href=True)]
        return '<p class="social">' + ' '.join(links) + '</p>'
    if k in ('summary', 'summary-v2'):
        out = []
        for it in b.select('.summary-item'):
            a = it.select_one('.summary-title a') or it.find('a', href=True)
            img = it.find('img')
            ex = it.select_one('.summary-excerpt')
            href = fix_href(a['href']) if a else '#'
            fig = ''
            if img:
                fig = f'<img src="{esc(img_local(img.get("data-src") or img.get("src"), page))}" alt="{esc(img.get("alt", ""))}" loading="lazy">'
            title = esc(a.get_text(" ", strip=True)) if a else ''
            out.append(f'<li><a href="{esc(href)}">{fig}<span class="card-title">{title}</span></a>'
                       f'{clean_rich(ex.decode_contents(), page) if ex else ""}</li>')
        return '<ul class="cards">' + ''.join(out) + '</ul>'
    if k in ('form', 'newsletter'):
        report['forms'].append({'page': page, 'kind': k})
        return f'<!-- Squarespace {k} block removed: needs a replacement (see MIGRATION.md) -->'
    report['unknown_blocks'].append({'page': page, 'kind': k})
    c = b.select_one('.sqs-block-content')
    txt = clean_rich(c.decode_contents(), page) if c else ''
    return f'<div class="text">{txt}</div>' if txt.strip() else ''


def convert_classic(layout, page):
    """Classic sqs-layout: rows and columns."""
    out = []

    def walk(node):
        parts = []
        for ch in node.children:
            if not isinstance(ch, Tag):
                continue
            cls = ch.get('class', [])
            if 'sqs-block' in cls:
                parts.append(convert_block(ch, page))
            elif 'row' in cls:
                cols = [c for c in ch.children if isinstance(c, Tag) and 'col' in c.get('class', [])]
                rendered = [walk(c) for c in cols]
                rendered = [r for r in rendered if r.strip()]
                if len(rendered) > 1:
                    parts.append('<div class="row">' + ''.join(f'<div class="col">{r}</div>' for r in rendered) + '</div>')
                elif rendered:
                    parts.append(rendered[0])
            else:
                parts.append(walk(ch))
        return ''.join(parts)
    out.append(walk(layout))
    return ''.join(out)


def parse_areas(style_text):
    mobile, desktop = {}, {}
    parts = re.split(r'@media', style_text, maxsplit=1)
    for target, txt in ((mobile, parts[0]), (desktop, parts[1] if len(parts) > 1 else '')):
        for m in re.finditer(r'\.fe-block-([\w-]+)\s*\{[^}]*?grid-area:\s*(\d+)\s*/\s*(\d+)\s*/\s*(\d+)\s*/\s*(\d+)', txt):
            target[m.group(1)] = tuple(int(x) for x in m.group(2, 3, 4, 5))
    return mobile, desktop


def convert_fluid(fe, page):
    style = ''.join(s.get_text() for s in fe.find_all('style', recursive=False))
    mobile, desktop = parse_areas(style)
    blocks = []
    for feb in fe.find_all('div', class_='fe-block', recursive=False):
        bid = next((c[9:] for c in feb.get('class', []) if c.startswith('fe-block-')), '')
        sq = feb.find('div', class_='sqs-block')
        if not sq:
            continue
        html = convert_block(sq, page)
        if not html.strip():
            continue
        d = desktop.get(bid) or mobile.get(bid) or (999, 1, 1000, 2)
        blocks.append((d, mobile.get(bid, d), html))
    if not blocks:
        return ''
    # group into horizontal bands by overlapping desktop rows
    blocks.sort(key=lambda x: (x[0][0], x[0][1]))
    groups = []
    for blk in blocks:
        r0, c0, r1, c1 = blk[0]
        if groups and r0 < groups[-1]['end']:
            groups[-1]['items'].append(blk)
            groups[-1]['end'] = max(groups[-1]['end'], r1)
        else:
            groups.append({'end': r1, 'items': [blk]})
    out = []
    for g in groups:
        items = sorted(g['items'], key=lambda x: (x[0][1], x[0][0]))
        cols = []
        for blk in items:
            r0, c0, r1, c1 = blk[0]
            if cols and c0 < cols[-1]['end']:
                cols[-1]['items'].append(blk)
                cols[-1]['end'] = max(cols[-1]['end'], c1)
            else:
                cols.append({'start': c0, 'end': c1, 'items': [blk]})
        if len(cols) == 1:
            out.extend(b[2] for b in sorted(cols[0]['items'], key=lambda x: x[0][0]))
        else:
            out.append('<div class="row">')
            for c in cols:
                width = max(1, c['end'] - c['start'])
                out.append(f'<div class="col" style="--span:{width}">' +
                           ''.join(b[2] for b in sorted(c['items'], key=lambda x: x[0][0])) + '</div>')
            out.append('</div>')
    return ''.join(out)


def convert_main(main, page):
    sections = []
    for sec in main.select('section.page-section'):
        parts = []
        bg = sec.select_one('.section-background img')
        if bg:
            parts.append('<div class="banner">' + figure(bg.get('data-src') or bg.get('src'), bg.get('alt', ''), '', None, page) + '</div>')
        bgv = sec.get('data-current-context') or ''
        if '&quot;native' in bgv or '"native' in bgv or 'videoSourceProvider": "native' in bgv:
            m = re.search(r'alexandriaUrl[^h]*(https://video\.squarespace-cdn\.com[^{]*)\{variant\}', bgv)
            if m:
                hls = m.group(1) + 'playlist.m3u8'
                report['videos'].append({'page': page, 'type': 'squarespace-background', 'hls': hls})
                parts.append(f'<div class="video video-pending" style="aspect-ratio:1.7778" data-squarespace-hls="{esc(hls)}" '
                             f'data-stream-id="" data-background="true"><!-- Squarespace background video: move to Cloudflare Stream --></div>')
        fe = sec.select_one('div.fluid-engine')
        if fe:
            parts.append(convert_fluid(fe, page))
        else:
            for lay in sec.select('div.sqs-layout'):
                parts.append(convert_classic(lay, page))
            if not sec.select('div.sqs-layout'):
                # other section types (gallery sections, list sections)
                imgs = sec.select('img[data-src]')
                if imgs:
                    parts.append('<div class="gallery">' + ''.join(
                        figure(i.get('data-src'), i.get('alt', ''), '', None, page) for i in imgs) + '</div>')
                txt = sec.select('.list-item-content__title, .list-item-content__description, .list-section-title, .gallery-section-title')
                for t in txt:
                    parts.append(f'<div class="text">{clean_rich(t.decode_contents(), page)}</div>')
        body = ''.join(p for p in parts if p)
        if body.strip():
            sections.append(f'<section>\n{body}\n</section>')
    return '\n'.join(sections)

# ---------------------------------------------------------------- page shell

NAV = [
    ('PS Works', [('/coldvoice', 'ColdVoice'), ('/the-musical-plants', 'The Musical Plants'), ('/reflection', 'Reflection'),
                  ('/sounding-stories', 'Sounding Stories'), ('/islands', 'The Last Islands'), ('/kidstruments', 'Kidstruments LIVE'),
                  ('/cubbytown', 'Cubbytown'), ('/hugme', 'Hug Me!'), ('/reach-out-sounds', 'Reach Out Sounds'), ('/clippy', 'CLIPPY'),
                  ('/skylines-storylines', 'Skylines &amp; Storylines'), ('/exquisite-stories', 'Exquisite Stories'),
                  ('/collab-o-mations', 'Collab O Mations'), ('/faces-and-places', 'Faces and Places'), ('/clocks', 'Clocks'),
                  ('/placemaking', 'Placemaking Projects'), ('/playableweb', 'Playable Web'), ('/burrow', 'BURROW')]),
    ('About', [('/about-the-playable-streets-team', 'Our team &amp; mission'), ('/crfac-signup', 'CREATIVE FACILITATORS'),
               ('/associated-artists', 'Associated Artists'), ('/training-internships', 'Training &amp; Internships'),
               ('/contact', 'Contact'), ('/about-artistic-director-glen-walton', 'Artistic Director'), ('/blog', 'Blog'),
               ('/press', 'PRESS HIGHLIGHTS')]),
    ('PS Presents...', [('/endling', 'Endling by Barking Spider Creative'), ('/musical-chairs-by-io', 'Musical Chairs By IO'),
                        ('/soundtouch', 'AGED CARE')]),
]

FOOTER = '''<footer class="site-footer">
  <div class="footer-inner">
    <p>Playable Streets live and work on unceded first nations land Bunurong Land - Dromana on the Mornington Peninsula, Gunaikurnai land - Balook, Gippsland and the Wurundjeri lands of Naarm. We pay our respects to Elders past, present and emerging. We also <a href="https://paytherent.net.au/" target="_blank" rel="noopener">pay the rent</a> &nbsp;and encourage others who can to do so.</p>
    <p>Playable Streets present work nationally and internationally, please get in touch if you would like to find out more.</p>
    <p>Visit <a href="https://www.patreon.com/c/PlayableStreets" target="_blank" rel="noopener">PATREON</a> to support Playable Streets’ mission to&nbsp;to bring participatory artworks to as many people as possible and develop new works that are engaging, thought provoking, and sustainable.</p>
    <p class="footer-links"><a href="/contact">CONTACT</a> <a href="/about-the-playable-streets-team">ABOUT</a></p>
    <p class="copyright">© Playable Streets™ Pty Ltd 2025</p>
  </div>
</footer>'''


def nav_html():
    groups = []
    for label, links in NAV:
        items = ''.join(f'<li><a href="{h}">{t}</a></li>' for h, t in links)
        groups.append(f'<li class="has-menu"><details><summary>{label}</summary><ul>{items}</ul></details></li>')
    groups.append('<li><a href="/contact">Say hello</a></li>')
    return ('<header class="site-header">\n  <a class="logo" href="/"><img src="/images/site/playable-streets-logo.png" alt="Playable Streets" width="120" height="120"></a>\n'
            '  <nav aria-label="Main">\n    <ul class="menu">' + ''.join(groups) + '</ul>\n  </nav>\n</header>')


def shell(title, description, og_image, body, path):
    canonical = SITE + (path if path != '/' else '/')
    og = f'\n  <meta property="og:image" content="{SITE}{esc(og_image)}">' if og_image and og_image.startswith('/') else ''
    return f'''<!doctype html>
<html lang="en-AU">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <link rel="canonical" href="{canonical}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">{og}
  <link rel="icon" href="/images/site/favicon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;700&family=Poppins:ital,wght@0,400;0,600;1,400&display=swap">
  <link rel="stylesheet" href="/css/style.css">
</head>
<body>
{nav_html()}
<main>
{body}
</main>
{FOOTER}
</body>
</html>
'''


def write_page(path, content):
    rel = path.strip('/')
    d = os.path.join(OUT, rel) if rel else OUT
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'index.html'), 'w') as f:
        f.write(content)


def meta_from(soup, d):
    title = soup.title.get_text(strip=True) if soup.title else ''
    m = soup.find('meta', attrs={'name': 'description'})
    desc = m.get('content', '') if m else ''
    ogi = soup.find('meta', attrs={'property': 'og:image'})
    return title, desc, (ogi.get('content') if ogi else None)


def fmt_date(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime('%-d %B %Y')

# ---------------------------------------------------------------- run

SKIP = {'home', 'home-1', 'ps-channel-1_blog-post-title-one-2mk5g', 'ps-channel-1_blog-post-title-two-cmym7',
        'ps-channel-1_blog-post-title-four-58dm7', 'duet-arts'}

collections = {}
for fn in sorted(os.listdir(os.path.join(CRAWL, 'json'))):
    name = fn[:-5]
    if name in SKIP:
        continue
    try:
        d = json.load(open(os.path.join(CRAWL, 'json', fn)))
    except Exception:
        continue
    soup = BeautifulSoup(open(os.path.join(CRAWL, 'html', name + '.html')).read(), 'html.parser')
    title, desc, ogi = meta_from(soup, d)
    coll = d.get('collection') or {}
    item = d.get('item')
    if name == 'index':
        path = '/'
    elif item:
        path = item['fullUrl']
    else:
        path = coll.get('fullUrl') or '/' + name
    page = path
    if path != '/' and (title.startswith('Your participatory arts co.') or not title):
        title = f"{(item or coll).get('title', '').strip()} | Playable Streets"
    page = path
    og_local = img_local(ogi, page) if ogi else None
    if item:
        body = BeautifulSoup('<div class="sqs-layout">' + (item.get('body') or '') + '</div>', 'html.parser')
        content = convert_classic(body.find('div', class_='sqs-layout'), page)
        thumb = img_local(item.get('assetUrl'), page) if item.get('assetUrl') and 'squarespace' in item.get('assetUrl') else None
        coll_path = coll.get('fullUrl')
        collections.setdefault(coll_path, {'title': coll.get('title'), 'items': [], 'type': coll.get('typeName')})
        collections[coll_path]['items'].append({'path': path, 'title': item.get('title'), 'date': item.get('publishOn') or item.get('addedOn'),
                                                 'thumb': thumb, 'excerpt': item.get('excerpt') or '',
                                                 'categories': item.get('categories') or []})
        date = fmt_date(item['publishOn']) if item.get('publishOn') and coll.get('typeName', '').startswith('blog-single') else ''
        meta = f'<p class="post-date">{date}</p>' if date else ''
        back = f'<p class="back"><a href="{coll_path}">← {esc(coll.get("title"))}</a></p>'
        body_html = f'<article class="post">\n<h1>{esc(item.get("title"))}</h1>{meta}\n{content}\n{back}\n</article>'
    else:
        if coll.get('typeName', '').startswith('blog'):
            continue  # collection index pages built below
        main = soup.find('main')
        body_html = convert_main(main, page)
    write_page(path, shell(title, desc, og_local, body_html, path))
    report['pages'].append({'path': path, 'title': title, 'name': name})

# collection index pages
for cpath, c in collections.items():
    name = cpath.strip('/')
    try:
        d = json.load(open(os.path.join(CRAWL, 'json', name + '.json')))
        soup = BeautifulSoup(open(os.path.join(CRAWL, 'html', name + '.html')).read(), 'html.parser')
        title, desc, ogi = meta_from(soup, d)
        if title.startswith('Your participatory arts co.'):
            title = f"{c['title']} | Playable Streets"
        intro = ''
        main = soup.find('main')
        # any page sections above/below the collection list
        for sec in main.select('section.page-section'):
            if sec.select_one('.blog-item, .blog-basic-grid, .blog-single-column, .blog-side-by-side'):
                continue
            intro += convert_main(BeautifulSoup('<main>' + str(sec) + '</main>', 'html.parser').main, cpath)
    except Exception:
        title, desc, intro = c['title'], '', ''
    items = sorted(c['items'], key=lambda x: -(x['date'] or 0))
    is_blog = (c['type'] or '').startswith('blog-single')
    lis = []
    for it in items:
        img = f'<img src="{esc(it["thumb"])}" alt="" loading="lazy">' if it['thumb'] else ''
        date = f'<span class="post-date">{fmt_date(it["date"])}</span>' if is_blog and it['date'] else ''
        cats = f'<span class="card-meta">{esc(", ".join(it["categories"]))}</span>' if not is_blog and it['categories'] else ''
        ex = clean_rich(it['excerpt'], cpath) if it['excerpt'] else ''
        lis.append(f'<li><a href="{it["path"]}">{img}<span class="card-title">{esc(it["title"])}</span></a>{date}{cats}{ex}</li>')
    body_html = f'{intro}\n<section>\n<h1>{esc(c["title"])}</h1>\n<ul class="cards{" post-list" if is_blog else ""}">' + '\n'.join(lis) + '</ul>\n</section>'
    write_page(cpath, shell(title or c['title'], desc, None, body_html, cpath))
    report['pages'].append({'path': cpath, 'title': title, 'name': name})

json.dump(images, open(os.path.join(OUT, '..', 'import-images.json'), 'w'), indent=1)
json.dump(report, open(os.path.join(OUT, '..', 'import-report.json'), 'w'), indent=1)
print(len(report['pages']), 'pages,', len(images), 'images,', len(report['videos']), 'videos')
