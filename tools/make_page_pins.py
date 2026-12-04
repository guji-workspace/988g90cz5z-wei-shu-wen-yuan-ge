# -*- coding: utf-8 -*-
"""汉书：生成 align_ref 的页钉位表 page_pins.jsonl（改自史记 make_page_pins.py）。
输入：殆知阁 jsonl 目录（取每条记录的 id/page/djvu）、整理本 hanshu_wyg_daizhige.txt（半叶头 `#@ <id> <页> h0|h1`）、
vols_plan.json、splits_<文件>.json（mk_splits 输出）。
对应规则：殆知阁一条记录＝一个开：页码尾 a＝上开、b＝下开；一张图（djvu 一叶）分上开（a 右半 h0、b 左半 h1）、
下开（c 右 h0、d 左 h1）；册内第 k 页＝该册叶范围内拆页表的第 k 行。没有对应整理本开的页不钉。
用法：make_page_pins.py <jsonl目录> <整理本> <vols_plan.json> <splits目录> <out.jsonl>"""
import json, sys, os
src, corpus, plan, spdir, out, BOOKNAME = sys.argv[1:7]
heads = {}
for ln in open(corpus, encoding='utf-8'):
    if ln.startswith('#@'):
        h = ln[2:].strip(); rid, page, hh = h.split()
        heads[(rid, hh)] = h
rec = {}                         # (文件, djvu, 'a'|'b') → id
for n in sorted({x[1] for x in json.load(open(plan, encoding='utf-8'))}):
    for l in open(os.path.join(src, f'{n}.jsonl'), encoding='utf-8'):
        d = json.loads(l)
        if (d.get('book') or {}).get('name') != BOOKNAME or d.get('cover') or not d.get('cols'): continue
        rec[(n, d['djvu'], d['page'][-1])] = d['id']
sp = {n: json.load(open(os.path.join(spdir, f'splits_{n}.json'), encoding='utf-8')) for n in {x[1] for x in json.load(open(plan, encoding='utf-8'))}}
n_pin = n_all = 0
with open(out, 'w', encoding='utf-8') as f:
    for vol, n, a, b in json.load(open(plan, encoding='utf-8')):
        rows = [r for r in sp[n] if a <= r['ia_leaf'] <= b]
        for k, r in enumerate(rows, 1):
            n_all += 1
            part = r['canvas_seq'][-1]
            rid = rec.get((n, r['ia_leaf'], 'b' if part in 'cd' else 'a'))
            head = heads.get((rid, 'h0' if part in 'ac' else 'h1')) if rid else None
            if head:
                f.write(json.dumps({'book': f'{int(vol):02d}', 'page': k, 'head': head}, ensure_ascii=False) + '\n'); n_pin += 1
print(f'钉 {n_pin}/{n_all} 页 → {out}')
