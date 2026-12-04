"""殆知阁 jsonl → 本书分册计划（按卷首切，每册约 TARGET 个 djvu 页，不跨 Commons 册）。
用法: make_vols_plan.py <jsonl目录> <书名> <Commons册号,逗号> <out.json> [target=50]
输出 [{no, vol, start, end, pages, rolls}]；djvu 页范围只含该书（附书与书衣不收）。"""
import json, sys
src, book, vols, out = sys.argv[1:5]
T = int(sys.argv[5]) if len(sys.argv) > 5 else 50
plan = []
for vol in vols.split(','):
    pages = {}   # djvu -> [roll names in order]
    for l in open(f'{src}/{vol}.jsonl', encoding='utf-8'):
        d = json.loads(l)
        if (d.get('book') or {}).get('name') != book: continue
        r = (d.get('roll') or {}).get('name') or ('(封)' if d.get('cover') else '')
        pages.setdefault(d['djvu'], [])
        if not pages[d['djvu']] or pages[d['djvu']][-1] != r: pages[d['djvu']].append(r)
    ps = sorted(pages)
    cur = []; prev_last = None
    def flush():
        global cur
        if cur:
            rolls = []
            for p in cur:
                for r in pages[p]:
                    if not rolls or rolls[-1] != r: rolls.append(r)
            plan.append({'vol': vol, 'start': cur[0], 'end': cur[-1], 'pages': cur[-1] - cur[0] + 1, 'rolls': rolls})
        cur = []
    for p in ps:
        first = pages[p][0]
        newroll = prev_last is not None and first != prev_last
        n = (cur[-1] - cur[0] + 1) if cur else 0
        if cur and ((n >= T and newroll) or n >= T + 20): flush()
        cur.append(p); prev_last = pages[p][-1]
    flush()
# 同一 Commons 册末尾不足 20 页的碎册并入前一册
i = 1
while i < len(plan):
    if plan[i]['pages'] < 20 and plan[i-1]['vol'] == plan[i]['vol']:
        a, b = plan[i-1], plan[i]; a['end'] = b['end']; a['pages'] = a['end'] - a['start'] + 1
        for r in b['rolls']:
            if a['rolls'][-1] != r: a['rolls'].append(r)
        del plan[i]
    else: i += 1
for i, x in enumerate(plan, 1): x['no'] = i
json.dump(plan, open(out, 'w'), ensure_ascii=False, indent=1)
print(book, len(plan), 'vols; pages/vol', min(x['pages'] for x in plan), max(x['pages'] for x in plan), 'total', sum(x['pages'] for x in plan))
