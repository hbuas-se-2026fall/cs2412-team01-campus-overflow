#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 D8 打印包：封面（打印说明 + 分包页码）+ 五份个人贡献声明，合并为单个 PDF。

用法：
    python scripts/build_d8_print_pack.py

前置：五份 `docs/defense/D8-individual/<学号>-<姓名>-个人贡献声明.pdf` 已存在。
输出：`docs/defense/D8-individual/D8-个人贡献声明-打印包.pdf`（含书签，每人从新页开始）。
"""

from pathlib import Path
from pypdf import PdfReader, PdfWriter

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "docs" / "defense" / "D8-individual"
COVER_MD = DIR / "D8-打印说明.md"
OUT = DIR / "D8-个人贡献声明-打印包.pdf"

ORDER = [
    ("2022117240", "韦国超", "PO"),
    ("2024109211", "张博", "开发 / S3 SM"),
    ("2024110149", "陈阳", "开发 / S2 SM"),
    ("2024115546", "宾艺涵", "开发 / S1 SM"),
    ("2024117728", "冯先顺", "SM（S0/S4）"),
]


def build_cover(rows, total):
    lines = [
        "# 个人贡献声明（D8）打印包", "",
        "> 团队 cs2412-team01 · CampusOverflow · 版本 `v1.0-final`", "",
        "## 打印说明", "",
        "1. **A4 纵向、100% 缩放**（不要选「缩放到适合页面」，否则字号偏小）；",
        "2. 每份从新页开始，**只需本人在自己那份的第 7 部分签名**；",
        "3. 签名栏：`签名：＿＿＿＿＿＿ 日期：＿＿ 年 ＿＿ 月 ＿＿ 日`，用黑色签字笔手写；",
        "4. 签完后扫描或拍照转 PDF，文件名沿用 `学号-姓名-个人贡献声明.pdf`；",
        "5. **只上传教学平台，不要提交进仓库**——仓库是公开的，手写签名属于个人信息。", "",
        "## 分包页码", "",
        "| 学号 | 姓名 | 团队角色 | 页数 | 页码范围 |",
        "| :-- | :-- | :-- | --: | :-- |",
    ]
    for sid, name, role, n, start, end in rows:
        lines.append("| %s | %s | %s | %d | %d–%d |" % (sid, name, role, n, start + 1, end + 1))
    lines += [
        "", "> 页码含本封面，封面为第 1 页；正文共 %d 页。" % total, "",
        "## 交付要求", "",
        "- 材料提交截止：**2026-12-14 23:59**（教学平台）",
        "- 五份都须有本人手写签名；缺一份该成员的个人材料按「不合格」计",
        "- D9 同伴互评表在**答辩后 24 小时内**独立提交，不得组内传阅",
    ]
    COVER_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("封面源文件:", COVER_MD.name)


def main():
    rows = []
    total = 0
    for sid, name, role in ORDER:
        pdf = DIR / f"{sid}-{name}-个人贡献声明.pdf"
        if not pdf.exists():
            raise SystemExit("缺失 PDF：%s" % pdf.name)
        n = len(PdfReader(str(pdf)).pages)
        rows.append((sid, name, role, n, total, total + n - 1))
        total += n

    build_cover(rows, total)

    cover_pdf = DIR / "_cover.pdf"
    if not cover_pdf.exists():
        raise SystemExit(
            "缺少 %s —— 先把 D8-打印说明.md 用 scripts/md2docx.py 转 docx，再导出为 PDF 并命名为 _cover.pdf" % cover_pdf.name
        )

    writer = PdfWriter()
    for p in PdfReader(str(cover_pdf)).pages:
        writer.add_page(p)

    page_no = len(PdfReader(str(cover_pdf)).pages) + 1
    for sid, name, _role in ORDER:
        reader = PdfReader(str(DIR / f"{sid}-{name}-个人贡献声明.pdf"))
        writer.add_outline_item(title="%s %s" % (sid, name), page_number=page_no - 1)
        for p in reader.pages:
            writer.add_page(p)
        page_no += len(reader.pages)

    writer.add_metadata({
        "/Title": "D8 个人贡献声明（打印包）",
        "/Author": "cs2412-team01",
        "/Subject": "CampusOverflow v1.0-final 答辩材料 D8",
    })
    with open(OUT, "wb") as f:
        writer.write(f)

    print("已生成:", OUT.name, "共", len(writer.pages), "页")


if __name__ == "__main__":
    main()