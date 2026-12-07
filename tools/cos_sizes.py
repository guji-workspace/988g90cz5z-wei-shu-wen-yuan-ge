# 出 `guji source pagemeta --src-sizes` 用的源图宽高表（文渊阁 Commons DjVu；源件从 R2 取）。
"""出 pagemeta 的 --src-sizes：python sizes.py <书id> <册> <out.json>"""
import sys, json, re, subprocess
from pathlib import Path
from guji_manager.cli_source import _src
from guji_manager._cv import sources as S
from guji_manager.datastore.cos_tier import fetch_source
bid, vol, out = sys.argv[1:4]
src = _src(); t = S.read_table(src, bid, vol, None)
cache = Path.home() / '.cache' / 'guji-source'; cache.mkdir(parents=True, exist_ok=True)
recs = {r['key']: r for r in t['sources']}
need = {}
for p in t['pages']:
    k, _, rest = p['src'].partition(':'); m = re.match(r'(.+)_(\d+)\.tif$', rest)
    need.setdefault(k, set()).add((p['src'], int(m.group(2))))
res = {}
for k, items in need.items():
    rec = recs[k]; f = cache / rec['file']
    if not f.exists(): fetch_source(src, rec, f)
    for sid, pg in sorted(items, key=lambda x: x[1]):
        o = subprocess.run(['djvused', '-e', f'select {pg}; size', str(f)], capture_output=True, text=True).stdout
        w, h = map(int, re.findall(r'width=(\d+) height=(\d+)', o)[0]); res[sid] = [w, h]
Path(out).write_text(json.dumps(res)); print(bid, vol, len(res), 'sizes')
