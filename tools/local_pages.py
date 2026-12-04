"""不写库：把某几册的半叶页图按拆页表裁出来存成 <out>/<册>/<页>.png（与登记用同一套 build_from_zip，sha 一致）。
用法: local_pages.py <djvu目录> <splits目录> <plan.vp.json> <out目录> <册号,逗号> [--pages 1,5,9]（缺省出整册）"""
import sys, json
from pathlib import Path
from guji_manager.datastore import sources as S
from guji_manager import cli_source as C
djd, spd, plan, out, vols = sys.argv[1:6]
only = None
if '--pages' in sys.argv: only = {int(x) for x in sys.argv[sys.argv.index('--pages') + 1].split(',')}
vp = json.load(open(plan)); want = {int(x) for x in vols.split(',')}
zips = {}
for no, name, a, b in vp:
    if no not in want: continue
    z = Path(djd) / f'leaves_{name}.zip'
    if name not in zips:
        if not z.exists(): S.djvu_to_zip(Path(djd) / f'{name}.djvu', z)
        zips[name] = z
    n = S.djvu_count(Path(djd) / f'{name}.djvu')
    rows = [dict(r, vol=f'{no:02d}') for r in json.load(open(Path(spd) / f'splits_{name}.json')) if a <= r['ia_leaf'] <= b]
    skip = set(range(1, n + 1)) - set(range(a, b + 1))
    pages, blobs = S.build_from_zip(z, splits=C._load_splits(rows, f'{no:02d}'), skip=skip)
    d = Path(out) / f'{no:02d}'; d.mkdir(parents=True, exist_ok=True)
    for p in pages:
        if only and p['page'] not in only: continue
        (d / f"{p['page']}.png").write_bytes(blobs[p['sha256']])
    print(f'册{no:02d}: {len(pages)} 页 → {d}', flush=True)
