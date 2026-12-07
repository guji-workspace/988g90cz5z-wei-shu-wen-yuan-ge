# 先行册借库首跑统计（读沙箱 products/<册>/char_decide）：放行率（整册、满页≥140 格）、待审格与首条原因、低放行页。路径按本机沙箱写，复用时改。
"""先行册借库首跑统计：python stats.py <id> <册> [page_kinds 来自册yaml]"""
import json, sys, glob, collections, yaml, os
bid, v = sys.argv[1], sys.argv[2]
P = f'/home/user/sb/{bid}/products/{v}'
by = yaml.safe_load(open(os.path.expanduser(f'~/.guji-data/main/{bid}/books/{v}.yaml')))
pk = by.get('page_kinds') or {}
special = {p for k, ps in pk.items() for p in (ps or [])}
tot = collections.Counter(); body = collections.Counter(); reasons = collections.Counter()
low = []; npages = 0; nfail = 0
for f in sorted(glob.glob(f'{P}/char_decide/p*.json')):
    d = json.load(open(f)); d = d.get('char_decide', d); p = d['page']; npages += 1
    a, r = d['n_auto'], d['n_review']
    tot['auto'] += a; tot['review'] += r; tot['excl'] += d.get('n_excluded', 0)
    if p not in special and a + r >= 140: body['auto'] += a; body['review'] += r; body['pages'] += 1
    for c in d['columns']:
        for ch in c['chars']:
            if not ch.get('admit'):
                for x in (ch.get('doubts') or ['(无说明)'])[:1]: reasons[("库 unsure" if x.startswith("库 unsure") else x.split("：")[0][:30])] += 1
    if a + r and a / (a + r) < 0.9: low.append((p, a, a + r))
pages_all = len(glob.glob(f'/home/user/ws/{bid}/data_full/{v}/*.png'))
rate = lambda c: c['auto'] / max(1, c['auto'] + c['review'])
print(json.dumps({'book': bid, 'vol': v, 'pages_img': pages_all, 'pages_decided': npages,
  'cells': tot['auto'] + tot['review'], 'auto': tot['auto'], 'review': tot['review'], 'excluded': tot['excl'],
  'admit_all': round(rate(tot), 4), 'admit_body': round(rate(body), 4), 'body_pages': body['pages'], 'special_pages': sorted(special),
  'low_pages(<90%)': low, 'review_reasons': reasons.most_common(12)}, ensure_ascii=False, indent=1))
