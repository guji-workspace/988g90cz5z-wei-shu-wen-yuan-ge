"""生成一部书的工作区文件（books/、config/book_defaults.yaml、corpus/、workspace.yaml 的 glyph_lib），照汉书配置改。
用法: setup_ws.py <id> <书名繁> <拼音前缀> <标题> <plan.vp.json> <splits目录> <work目录> <ws输出目录> <Commons册号,逗号>"""
import sys, json, shutil, subprocess
from pathlib import Path
bid, name, py, title, plan, spd, work, ws, files = sys.argv[1:10]
ws = Path(ws); work = Path(work); vp = json.load(open(plan)); files = files.split(',')
for d in ('books', 'config', 'corpus/daizhige'): (ws / d).mkdir(parents=True, exist_ok=True)
width = 2 if len(vp) < 100 else 3
(ws / 'workspace.yaml').write_text(f"""id: {bid}
# 字形库：文渊阁整套共用一个 group（用户 11-26 定）；借组库 glyphlib-wyg-v1，不写 pin、不写 scope（同汉书 11-28 GM2 口径）。
glyph_lib:
  text_check: report
  borrow:
    - {{from: glyphlib-wyg-v1}}
""", encoding='utf-8')
(ws / 'config/book_defaults.yaml').write_text(f"""# 《{name}》文淵閣四庫全書本：全部册共用。半叶八行、每行 21 字（殆知阁 geom：cap 21、ncol 8），照汉书书级配置改（开书体检 2026-12-04）。
book_id: {bid}
book_title: {title}
volume_width: {width}
edition: keben
expected_cols: 8
chars_per_line: 21
ink: {{}}                   # 新书缺省二值（用户 11-17 定）
src_w: 1600               # 国内书影宽（文渊阁整套 1600，用户 11-26 定）
cos_iou_min: 0.87         # 同汉书：小注密，1600 宽 IoU 偏低、摆位分达标
groups: {{config: wenyuange@7, glyph: [wyg]}}
frame_declared: {{top: 2, bottom: 2}}
references:
  - file: {py}_wyg_daizhige.txt
    quality: best
    label: 殆知阁文渊阁光盘版（{'、'.join(files)}，只取《{name}》，不录附书）
    line_is_column: true
    form: column
params:
  border_detect:
    vline_track: false      # 同汉书（CV0 12-01：关界行弯线跟踪 cut-2d 更好）
    crop_fix: true
  border_detect_gate:
    grid_width_tol: 0.2
  align_ref:
    page_pins: page_pins.jsonl
    coord_relaxed: true
    coord_dp: true
    coord_dp_flat: true
    coord_dp_skip_cost: 0.6
    coord_legacy_line_guard: true
    coord_ref_hint: true
    coord_circle_ext: true
  cell_shrink:
    inner_frame_cross_stop: true
  char_decide:
    symbol_shape: "○"
  row_segment:
    roster_title_anchor: {name}
    roster_ref_corpus: daizhige
    roster_ref_pins: page_pins.jsonl
""", encoding='utf-8')
for no, f, a, b in vp:
    rows = [r for r in json.load(open(Path(spd) / f'splits_{f}.json')) if a <= r['ia_leaf'] <= b]
    n = len(rows); v = f'{no:02d}'
    dev = sorted({max(1, round(n * k / 7)) for k in range(1, 7)})
    if no == 1: dev = [1, 2, 3, 4, 12, 30]   # 卷首：校官名页、提要、序、目录
    (ws / f'books/{v}.yaml').write_text(f"""# 《{name}》文淵閣本第 {no} 册：Commons 文淵閣四庫全書 {f}冊.djvu 第 {a}–{b} 页，一页拆四个半叶，共 {n} 页。
id: "{v}"
title: {name} 第{no}册
raw_dir: data_full/{v}
raw_pattern: "{{page}}.png"
cv_version: "0.10.31"
dev_set: {dev}
notes: "开书体检（2026-12-04）初稿；先行册待定。"
params:
  row_segment:
    layout_prior: corpus/daizhige/layout_slots.jsonl
""", encoding='utf-8')
shutil.copy(work / f'out/{py}_witness.txt', ws / f'corpus/{py}_wyg_daizhige.txt')
shutil.copy(work / f'out/{py}_page_pins.jsonl', ws / 'corpus/page_pins.jsonl')
for f in files: shutil.copy(work / f'dzg/{f}.jsonl', ws / f'corpus/daizhige/{f}.jsonl')
print('ok', ws, len(vp), '册')
