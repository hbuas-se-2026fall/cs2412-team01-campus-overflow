#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把答辩材料的 Markdown 转成 docx（供 LibreOffice 再转 PDF）。

支持：# 标题、段落、- / 1. 列表、| 表格 |、``` 代码块、> 引用、**粗体**、`代码`。
版式：A4、宋体小四、1.5 倍行距、表题居上、代码块等宽字体。

用法：python md2docx.py 输入.md 输出.docx ["文档标题"]
"""
import re
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

CJK = "宋体"
MONO = "Courier New"


def set_run_font(run, name=CJK, size=12, bold=None, mono=False):
    run.font.name = MONO if mono else name
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = rpr.makeelement(qn("w:rFonts"), {})
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), name)


INLINE = re.compile(r"(\*\*.+?\*\*|`[^`]+`)")
CODE = re.compile(r"(`[^`]+`)")


def add_code_aware(paragraph, text, size, bold):
    """把一段文本里的 `code` 拆出来，其余按普通文本加。"""
    for piece in CODE.split(text):
        if not piece:
            continue
        if piece.startswith("`") and piece.endswith("`") and len(piece) > 2:
            run = paragraph.add_run(piece[1:-1])
            set_run_font(run, size=size - 1, bold=bold, mono=True)
            run.font.color.rgb = RGBColor(0xB0, 0x30, 0x30)
        else:
            run = paragraph.add_run(piece)
            set_run_font(run, size=size, bold=bold)


def add_rich_text(paragraph, text, size=12, bold=False):
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            add_code_aware(paragraph, part[2:-2], size, bold)
        else:
            add_code_aware(paragraph, part, size, bold)


def build(md_path, out_path, title=None):
    lines = open(md_path, encoding="utf-8").read().splitlines()
    doc = Document()

    # 页面与默认样式
    for section in doc.sections:
        section.page_height, section.page_width = Cm(29.7), Cm(21.0)
        section.top_margin = section.bottom_margin = Cm(2.5)
        section.left_margin = section.right_margin = Cm(2.2)
    normal = doc.styles["Normal"]
    normal.font.name = CJK
    normal.font.size = Pt(12)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), CJK)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(3)

    i = 0
    first_h1 = True
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # 代码块
        if stripped.startswith("```"):
            i += 1
            block = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                block.append(lines[i])
                i += 1
            i += 1
            for code_line in block or [""]:
                p = doc.add_paragraph()
                p.paragraph_format.line_spacing = 1.0
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.left_indent = Cm(0.5)
                run = p.add_run(code_line if code_line else " ")
                set_run_font(run, size=9, mono=True)
            doc.add_paragraph().paragraph_format.space_after = Pt(0)
            continue

        # 表格
        if stripped.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|$", lines[i + 1].strip()):
            header = [c.strip() for c in stripped.strip("|").split("|")]
            rows = []
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            table = doc.add_table(rows=1, cols=len(header))
            table.style = "Table Grid"
            table.autofit = True
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            table.rows[0]._tr.get_or_add_trPr().append(
                table.rows[0]._tr.makeelement(qn("w:tblHeader"), {}))
            for idx, cell_text in enumerate(header):
                cell = table.rows[0].cells[idx]
                cell.text = ""
                add_rich_text(cell.paragraphs[0], cell_text, size=10, bold=True)
            for row in rows:
                tr = table.add_row()
                tr._tr.get_or_add_trPr().append(tr._tr.makeelement(qn("w:cantSplit"), {}))
                cells = tr.cells
                for idx, cell_text in enumerate(row[: len(header)]):
                    cells[idx].text = ""
                    add_rich_text(cells[idx].paragraphs[0], cell_text, size=10)
            doc.add_paragraph().paragraph_format.space_after = Pt(0)
            continue

        # 标题
        m = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if m:
            level, text = len(m.group(1)), m.group(2).strip()
            if level == 1 and first_h1:
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = p.add_run(text)
                set_run_font(run, size=20, bold=True)
                p.paragraph_format.space_after = Pt(12)
                first_h1 = False
            else:
                size = {1: 16, 2: 14, 3: 13, 4: 12}.get(level, 12)
                p = doc.add_paragraph()
                run = p.add_run(text)
                set_run_font(run, size=size, bold=True)
                p.paragraph_format.space_before = Pt(10)
                p.paragraph_format.space_after = Pt(4)
                p.paragraph_format.keep_with_next = True
            i += 1
            continue

        # 引用
        if stripped.startswith(">"):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.6)
            add_rich_text(p, stripped.lstrip("> ").strip(), size=10.5)
            for run in p.runs:
                run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
            i += 1
            continue

        # 列表
        m = re.match(r"^(\s*)([-*·]|\d+\.)\s+(.*)$", line)
        if m:
            depth = len(m.group(1)) // 2
            p = doc.add_paragraph(style="List Bullet" if m.group(2) in "-*·" else "List Number")
            p.paragraph_format.left_indent = Cm(0.6 + 0.6 * depth)
            p.paragraph_format.line_spacing = 1.4
            add_rich_text(p, m.group(3))
            i += 1
            continue

        # 分隔线
        if re.match(r"^-{3,}$", stripped):
            i += 1
            continue

        # 空行
        if not stripped:
            i += 1
            continue

        # 普通段落
        p = doc.add_paragraph()
        add_rich_text(p, stripped)
        i += 1

    if title:
        doc.core_properties.title = title
    doc.save(out_path)
    print("saved:", out_path)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
