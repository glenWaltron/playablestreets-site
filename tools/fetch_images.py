#!/usr/bin/env python3
"""Download images listed in import-images.json at web size and re-encode.
Usage: fetch_images.py import-images.json SITE_DIR"""
import json, os, sys, io, subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
m = json.load(open(sys.argv[1])); site = sys.argv[2]
MAXW = 1600
def get(item):
    url, local = item
    dest = os.path.join(site, local.lstrip('/'))
    if os.path.exists(dest):
        return None
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    ext = os.path.splitext(local)[1]
    q = '?format=1000w' if ext == '.gif' else '?format=2500w'
    r = subprocess.run(['curl', '-sfL', '--max-time', '120', url + q], capture_output=True)
    if r.returncode != 0 or not r.stdout:
        r = subprocess.run(['curl', '-sfL', '--max-time', '120', url], capture_output=True)
        if r.returncode != 0:
            return f'FAIL {url}'
    data = r.stdout
    try:
        im = Image.open(io.BytesIO(data))
        if ext == '.gif':
            open(dest, 'wb').write(data); return None
        if im.width > MAXW:
            im = im.resize((MAXW, round(im.height * MAXW / im.width)), Image.LANCZOS)
        if ext == '.png':
            if im.mode not in ('RGBA', 'LA', 'P'):
                im = im.convert('RGB')
            im.save(dest, optimize=True)
        elif ext == '.webp':
            im.save(dest, quality=82)
        else:
            if im.mode != 'RGB':
                im = im.convert('RGB')
            im.save(dest, quality=82, optimize=True, progressive=True)
    except Exception as e:
        open(dest, 'wb').write(data)
        return f'RAW {url} {e}'
with ThreadPoolExecutor(8) as ex:
    for res in ex.map(get, m.items()):
        if res: print(res)
