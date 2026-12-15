#!/usr/bin/env python3
"""Convert opaque PNGs to JPG, dedupe identical images, rewrite HTML references. Usage: postprocess.py SITE_DIR"""
import os, sys, hashlib, re
from PIL import Image
site = sys.argv[1]
ren = {}
imgroot = os.path.join(site, 'images')
for dp, _, fs in os.walk(imgroot):
    for f in fs:
        p = os.path.join(dp, f)
        if not f.endswith('.png') or 'site' in dp.split(os.sep)[-1:]:
            continue
        im = Image.open(p)
        has_alpha = im.mode in ('RGBA', 'LA') or (im.mode == 'P' and 'transparency' in im.info)
        if has_alpha:
            a = im.convert('RGBA').getchannel('A')
            if a.getextrema()[0] < 250:
                continue
        q = p[:-4] + '.jpg'
        i = 2
        while os.path.exists(q):
            q = p[:-4] + f'-{i}.jpg'; i += 1
        im.convert('RGB').save(q, quality=82, optimize=True, progressive=True)
        os.remove(p)
        ren['/' + os.path.relpath(p, site)] = '/' + os.path.relpath(q, site)
# dedupe
seen = {}
for dp, _, fs in sorted(os.walk(imgroot)):
    for f in sorted(fs):
        p = os.path.join(dp, f)
        h = hashlib.sha1(open(p, 'rb').read()).hexdigest()
        rel = '/' + os.path.relpath(p, site)
        if h in seen:
            os.remove(p)
            ren[rel] = seen[h]
        else:
            seen[h] = rel
# resolve chains
def final(x):
    while x in ren: x = ren[x]
    return x
ren = {k: final(k) for k in ren}
pat = re.compile('|'.join(re.escape(k) for k in sorted(ren, key=len, reverse=True))) if ren else None
for dp, _, fs in os.walk(site):
    for f in fs:
        if f.endswith('.html'):
            p = os.path.join(dp, f); s = open(p).read()
            if pat:
                s2 = pat.sub(lambda m: ren[m.group(0)], s)
                if s2 != s: open(p, 'w').write(s2)
print(len(ren), 'renamed/deduped')
