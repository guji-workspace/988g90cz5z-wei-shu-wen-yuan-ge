"""detect.py 的版框偶尔只抓到一条横线（另一条太淡被 0.6×阈值滤掉），拆出 120 像素高的窄条。
这里不重解码：按全册版框高度的中位数，把「高度不足中位数 80%」的块，依据已找到的那条线落在区域上半还是下半，
判定是上框还是下框，另一端按中位高度补齐。输出补完的 diag（同格式，加 fixed 字段）。
用法: fix_blocks.py <diag.json> <out.json>"""
import sys, json, statistics as st
D = json.load(open(sys.argv[1]))
hs = [[b[3] - b[2] for b in (r['blocks'][i] for r in D if r['page'] >= 6) if b] for i in (0, 1)]
# 好块的高度：取高度分布的上半的中位数（避开被截短的）
def typ(v):
    v = sorted(v); return st.median(v[len(v) // 2:]) if v else 0
T = [typ(hs[0]), typ(hs[1])]
nfix = 0; nbad = 0
for r in D:
    for i in (0, 1):
        b = r['blocks'][i]
        if not b: continue
        y0, y1 = (0, r['ysplit']) if i == 0 else (r['ysplit'], r['H'])
        h = b[3] - b[2]
        if r['page'] >= 6 and h < 0.8 * T[i]:
            mid = (b[2] + b[3]) / 2
            if mid < (y0 + y1) / 2: b[3] = min(y1, b[2] + int(T[i]))
            else: b[2] = max(y0, b[3] - int(T[i]))
            r.setdefault('fixed', []).append(i); nfix += 1
        elif r['page'] >= 6 and h > 1.2 * T[i]: nbad += 1; r.setdefault('toolong', []).append(i)
json.dump(D, open(sys.argv[2], 'w'))
print('典型高度', T, '补齐', nfix, '过高', nbad)
