#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""结构检查：页数、越界、文字溢出估算。"""

import os
import sys
import unicodedata
from pathlib import Path
from pptx import Presentation
from pptx.util import Emu

ROOT = Path(__file__).resolve().parents[1]
PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs" / "final" / "campus-overflow.pptx"
if not PATH.exists():
    raise SystemExit("找不到 %s（先跑 scripts/build_ppt.py 生成）" % PATH)
prs = Presentation(PATH)
SW, SH = prs.slide_width, prs.slide_height
print("幻灯片尺寸: %.2f x %.2f 英寸" % (SW / 914400, SH / 914400))
print("页数:", len(prs.slides))
print()

EMU_IN = 914400


def text_width_pt(txt, size_pt):
    """粗略估算：全角字符 1.0 字宽，半角 0.55。"""
    w = 0.0
    for ch in txt:
        ea = unicodedata.east_asian_width(ch)
        w += 1.0 if ea in ("W", "F") else 0.55
    return w * size_pt


issues = []
for idx, slide in enumerate(prs.slides, start=1):
    n_shapes = 0
    for sh in slide.shapes:
        n_shapes += 1
        # 越界检查
        left, top = sh.left or 0, sh.top or 0
        w = sh.width or 0
        h = sh.height or 0
        if left < 0 or top < 0 or left + w > SW + 10000 or top + h > SH + 10000:
            issues.append("P%d 形状越界: %s (%.2f,%.2f %.2fx%.2f in)" % (
                idx, sh.shape_type, left / EMU_IN, top / EMU_IN, w / EMU_IN, h / EMU_IN))
        if not sh.has_text_frame:
            continue
        tf = sh.text_frame
        box_w_in = (w / EMU_IN) if w else 0
        box_h_in = (h / EMU_IN) if h else 0
        if box_w_in == 0:
            continue
        total_lines = 0
        max_size = 0
        for p in tf.paragraphs:
            txt = "".join(r.text for r in p.runs)
            if not txt:
                continue
            size = max((r.font.size.pt for r in p.runs if r.font.size), default=12)
            max_size = max(max_size, size)
            width_pt = text_width_pt(txt, size)
            box_w_pt = box_w_in * 72
            total_lines += max(1, int(width_pt / max(box_w_pt, 1)) + 1)
        need_h_in = total_lines * (max_size * 1.45) / 72 if max_size else 0
        if box_h_in and need_h_in > box_h_in * 1.15:
            issues.append("P%d 文字可能溢出: 需 %.2f in / 盒子 %.2f in ｜ 首行「%s」" % (
                idx, need_h_in, box_h_in, tf.text.split("\n")[0][:24]))
    print("P%02d  形状 %d 个  备注行数 %d" % (idx, n_shapes, len(slide.notes_slide.notes_text_frame.text)))

print()
if issues:
    print("=== 需要人工确认的 %d 处 ===" % len(issues))
    for i in issues:
        print(" ", i)
else:
    print("=== 未发现越界或明显溢出 ===")

print()
print("图片:")
for idx, slide in enumerate(prs.slides, start=1):
    for sh in slide.shapes:
        if sh.shape_type == 13:
            print("  P%d 图片 %.2f x %.2f in @ (%.2f, %.2f)" % (
                idx, sh.width / EMU_IN, sh.height / EMU_IN, sh.left / EMU_IN, sh.top / EMU_IN))