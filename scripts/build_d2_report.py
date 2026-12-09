#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 D2 项目总结报告（按《答辩资料模板》模板 B 的 8 章 + 2 附录结构）。"""

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "defense" / "D2-项目总结报告.docx"
ARCH = ROOT / "docs" / "final" / "architecture.png"

doc = Document()

# ── 页面与基础样式 ─────────────────────────────
sec = doc.sections[0]
sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
sec.left_margin = sec.right_margin = Cm(2.3)
sec.top_margin = sec.bottom_margin = Cm(2.1)

normal = doc.styles["Normal"]
normal.font.name = "宋体"
normal.font.size = Pt(12)
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
pf = normal.paragraph_format
pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
pf.space_after = Pt(2)

for name, size in (("Heading 1", 16), ("Heading 2", 14), ("Heading 3", 12.5)):
    st = doc.styles[name]
    st.font.name = "黑体"
    st._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = RGBColor(0x1B, 0x20, 0x27)
    st.paragraph_format.space_before = Pt(10 if name == "Heading 1" else 8)
    st.paragraph_format.space_after = Pt(6)


def H(text, level=1):
    return doc.add_heading(text, level=level)


def P(text, bold=False, size=12, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=True, space_after=6):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    if indent:
        p.paragraph_format.first_line_indent = Pt(24)
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.bold = bold
    r.font.name = "宋体"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    return p


def BULLET(text, size=11.5):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.font.name = "宋体"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    return p


def CAPTION(text, before=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6 if before else 2)
    p.paragraph_format.space_after = Pt(8 if before else 6)
    r = p.add_run(text)
    r.font.size = Pt(10)
    r.font.name = "宋体"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    return p


def TABLE(headers, rows, widths=None, font=9.5, caption=None):
    if caption:
        CAPTION(caption, before=True)
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(font)
        r.font.name = "宋体"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(str(val))
            r.font.size = Pt(font)
            r.font.name = "宋体"
            r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    if widths:
        for i, w in enumerate(widths):
            for row in t.rows:
                row.cells[i].width = Cm(w)
    return t


def CODE(lines):
    for ln in lines:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Pt(18)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        r = p.add_run(ln)
        r.font.name = "Consolas"
        r.font.size = Pt(9.5)
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def PAGEBREAK():
    doc.add_page_break()


# ══════════════ 封面 ══════════════
for _ in range(3):
    doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("《软件工程》课程团队项目")
r.font.size = Pt(16)
r.font.name = "宋体"
r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("项目总结报告")
r.font.size = Pt(34)
r.bold = True
r.font.name = "黑体"
r._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("PROJECT SUMMARY REPORT")
r.font.size = Pt(12)
r.font.name = "Times New Roman"

for _ in range(2):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("CampusOverflow")
r.font.size = Pt(26)
r.bold = True
r.font.name = "黑体"
r._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("校园问答平台")
r.font.size = Pt(18)
r.font.name = "宋体"
r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

for _ in range(4):
    doc.add_paragraph()

info = [
    ("团队编号", "cs2412-team01"),
    ("团队名称", "CampusOverflow 开发组"),
    ("指导教师", "＿＿＿＿＿＿＿＿"),
    ("专业班级", "＿＿＿＿＿＿＿＿"),
    ("仓库地址", "github.com/hbuas-se-2026fall/cs2412-team01-campus-overflow"),
    ("版本标签", "v1.0-final"),
    ("提交日期", "2026 年 12 月 14 日"),
]
t = doc.add_table(rows=0, cols=2)
t.alignment = WD_TABLE_ALIGNMENT.CENTER
for k, v in info:
    cells = t.add_row().cells
    cells[0].width = Cm(4.2)
    cells[1].width = Cm(9.5)
    for cell, text, bold in ((cells[0], k, True), (cells[1], v, False)):
        cell.text = ""
        pp = cell.paragraphs[0]
        rr = pp.add_run(text)
        rr.font.size = Pt(12)
        rr.bold = bold
        rr.font.name = "宋体"
        rr._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

PAGEBREAK()

# ══════════════ 文档信息 ══════════════
H("文档信息", 1)
H("团队成员", 2)
TABLE(["序号", "学号", "姓名", "Scrum 角色", "GitHub 账号", "主要负责模块"],
      [["1", "＿＿＿＿", "韦国超", "产品负责人 PO", "jingmo2233", "Identity 上下文、凭证与安全、发布"],
       ["2", "＿＿＿＿", "冯先顺", "Scrum Master", "fxs0917", "质量门禁、CI/CD、部署与演示"],
       ["3", "＿＿＿＿", "陈阳", "开发", "yttt697", "Reputation / Discovery 上下文"],
       ["4", "＿＿＿＿", "宾艺涵", "开发", "XY1897", "Q&A 上下文、集成与端到端测试"],
       ["5", "＿＿＿＿", "张博", "开发", "llll-b01", "前端、排行榜与通知"]],
      widths=[1.3, 2.4, 2.0, 3.0, 2.6, 5.0],
      caption="表 0-1　团队成员与分工")

H("修订记录", 2)
TABLE(["版本", "日期", "修订内容", "修订人"],
      [["v0.1", "2026-12-09", "按模板 B 完成初稿（8 章 + 2 附录）", "韦国超"],
       ["v1.0", "2026-12-14", "答辩提交版：补全度量数据、修正引用", "韦国超"]],
      widths=[1.8, 3.0, 10.0, 2.6],
      caption="表 0-2　修订记录")

H("阅读说明", 2)
P("本报告是需求、设计、过程与测试的总入口。详细的过程记录见 D3 敏捷过程证据包，"
  "完整测试用例与覆盖率报告见 D4 测试报告，协作数据与 Code Review 实例见 D5 Git 协作报告。"
  "本报告在相应位置标注出处，不重复罗列。设计与实现描述均与仓库 v1.0-final 标签的代码一致。")

PAGEBREAK()

# ── 目录 ─────────────────────────────
H("目　　录", 1)
_p = doc.add_paragraph()
_r = _p.add_run()
_fld = OxmlElement("w:fldSimple")
_fld.set(qn("w:instr"), 'TOC \\o "1-3" \\h \\z \\u')
_inner = OxmlElement("w:r")
_t = OxmlElement("w:t")
_t.text = "右键此处选择「更新域 → 更新整个目录」以生成目录"
_inner.append(_t)
_fld.append(_inner)
_r._r.addnext(_fld)

# 让 Word 打开时自动更新域
_settings = doc.settings.element
_uf = OxmlElement("w:updateFields")
_uf.set(qn("w:val"), "true")
_settings.append(_uf)

PAGEBREAK()

# ══════════════ 1 项目概述 ══════════════
H("1　项目概述", 1)

H("1.1　产品愿景", 2)
P("CampusOverflow 为课程场景提供一个可检索、可沉淀的问答与声誉系统：让一个班里重复出现的提问被"
  "整理成可复用的知识，让教师与助教的回答留下权威标记，而不是散落在几百条群聊消息里。")

H("1.2　目标用户与使用场景", 2)
TABLE(["用户角色", "描述", "典型使用场景"],
      [["学生（提问者）", "本校在读学生，注册后需管理员认证身份", "发布带标签与课程归属的问题；采纳一个回答；为回答悬赏积分"],
       ["学生（回答者）", "同一门课的其他学生", "浏览待解决问题；回答并附代码块；投票评价他人内容"],
       ["助教 / 教师", "课程管理者", "认证优质回答；编辑或删除课程内不当内容；发起悬赏"],
       ["管理员", "系统管理员", "认证学生身份；创建教职工账号；禁用违规账号并使其立即下线"]],
      widths=[3.2, 5.4, 7.8],
      caption="表 1-1　用户角色与典型使用场景")

H("1.3　功能完成情况", 2)
P("任务书规定的必做模块共 8 项，全部完成；选做模块共 6 项，完成 5 项，未完成的 1 项在第 8 章说明原因。")
TABLE(["功能模块", "类型", "状态", "负责人", "对应用户故事"],
      [["用户注册与登录", "初始版本提供", "复用并扩展", "韦国超", "PB-05"],
       ["问题发布、编辑与删除", "必做", "完成", "宾艺涵", "PB-06 / PB-12 / PB-13"],
       ["回答与评论", "必做", "完成", "宾艺涵", "PB-09 / PB-15"],
       ["标签与分类浏览", "必做", "完成", "张博", "PB-07 / PB-16"],
       ["搜索（中英文 + 筛选排序）", "必做", "完成", "陈阳", "PB-31 / PB-32"],
       ["个人主页与通知", "必做", "完成", "张博", "PB-27 / PB-34 / PB-36"],
       ["投票（赞/踩/改投/撤销）", "必做", "完成", "宾艺涵", "PB-11 / PB-22"],
       ["采纳答案", "必做", "完成", "宾艺涵", "PB-10 / PB-21"],
       ["声望积分与账本", "必做", "完成", "陈阳", "PB-20 / PB-21 / PB-22"],
       ["悬赏（冻结与结算）", "选做", "完成", "陈阳", "PB-24 / PB-25"],
       ["徽章与排行榜", "选做", "完成", "陈阳 / 张博", "PB-23 / PB-26"],
       ["管理页（认证/建号/禁用）", "选做", "完成", "张博 / 韦国超", "PB-47 / PB-40"],
       ["Grafana 运维面板", "选做", "完成", "冯先顺", "PB-44"],
       ["通知 SSE 实时推送", "选做", "完成", "陈阳 / 宾艺涵", "PB-43"],
       ["前端体验优化（分页/骨架屏/Markdown 预览）", "选做", "未完成", "——", "PB-42"]],
      widths=[5.6, 2.6, 1.9, 2.6, 3.7],
      caption="表 1-2　功能模块完成情况")

PAGEBREAK()

# ══════════════ 2 团队组织与开发过程 ══════════════
H("2　团队组织与开发过程", 1)

H("2.1　角色分工", 2)
P("团队 5 人，PO 与 SM 由固定成员担任，未轮值。成员学号与负责模块见「文档信息」页。")
TABLE(["Sprint", "产品负责人（PO）", "Scrum Master", "开发者"],
      [["Sprint 0", "韦国超", "冯先顺", "陈阳、宾艺涵、张博"],
       ["Sprint 1", "韦国超", "冯先顺", "陈阳、宾艺涵、张博"],
       ["Sprint 2", "韦国超", "冯先顺", "陈阳、宾艺涵、张博"],
       ["Sprint 3", "韦国超", "冯先顺", "陈阳、宾艺涵、张博"],
       ["Sprint 4", "韦国超", "冯先顺", "陈阳、宾艺涵、张博"]],
      widths=[2.6, 4.2, 4.2, 5.4],
      caption="表 2-1　各 Sprint 角色分工")

P("说明：本仓库 2026-10-22 的初始提交（a0cacc5，305 个文件、12,194 行）是从团队原仓库 "
  "campus-overflow-team-01 导入的初始代码，属于项目脚手架而非个人产出。"
  "GitHub 的 Contributors 统计会把这一次提交计入提交者名下（占其提交行的 58%），"
  "因此本报告与 D5 的个人贡献统计一律采用「排除初始导入的新增代码行 + 合并 PR 数 + 评审次数」三口径，"
  "原始提交数仅作参考。")

H("2.2　迭代总览", 2)
P("项目共 5 个迭代：Sprint 0 为启动迭代（工程骨架与协作工具链），Sprint 1–3 为功能迭代，"
  "Sprint 4 为稳定化与发布迭代。每个迭代末尾都有可运行的增量，并打出版本标签。")
TABLE(["Sprint", "起止日期", "Sprint 目标", "计划点数", "完成点数", "完成率"],
      [["Sprint 0", "10-19 ~ 10-22", "仓库、分支保护、CI 骨架、上下文映射", "13", "5", "38%"],
       ["Sprint 1", "10-21 ~ 11-05", "问答闭环：发布、回答、投票、采纳", "43", "43", "100%"],
       ["Sprint 2", "11-06 ~ 11-19", "声誉、悬赏、徽章、排行榜", "42", "42", "100%"],
       ["Sprint 3", "11-20 ~ 12-03", "搜索、通知、管理页、质量门禁", "31", "31", "100%"],
       ["Sprint 4", "12-04 ~ 12-16", "SSE、部署验收、答辩材料", "13", "13", "100%"],
       ["合计", "—", "—", "142", "134", "94.4%"]],
      widths=[2.4, 3.6, 6.2, 2.2, 2.2, 1.8],
      caption="表 2-2　迭代总览")
P("Sprint 0 的完成率仅 38%，原因是启动迭代把「仓库与 CI」和「领域建模」拆得过细，"
  "实际只交付了仓库与一键环境（PB-02、PB-05），其余 8 点顺延到 Sprint 1。"
  "这个偏差在 S1 计划会上被显式修正：承诺点数从 13 提到 43，并连续三个迭代满额完成。")

P("速度（velocity）变化为 43 → 42 → 31 → 13 点。Sprint 3 主动把承诺从 42 降到 31 点，"
  "留出约 25% 缓冲用于端到端联调与缺陷修复，这是本项目最重要的一次过程决策："
  "该迭代的 9 条 PBI 全部按期交付，且 `e2e` 首次进入 CI。")

CAPTION("图 2-1　各 Sprint 燃尽与速度变化（S1 逐日数据见 D3-agile/burndown/sprint-1.csv）", before=True)

P("需要说明的是：Sprint 1 的燃尽图有完整逐日数据（43 → 19 → 11 → 0），Sprint 2–4 只记录了首日值，"
  "逐日采集不完整。这是本项目在过程度量上的短板，已列入第 8 章的遗留问题。")

P("按上述三口径统计的个人贡献如下（数据口径 2026-12-09，脚本与明细见 D5）：")
TABLE(["成员（Git 身份）", "提交数（不含合并）", "新增代码行（排除初始导入）", "代码行占比", "说明"],
      [["韦国超（jingmo2233）", "66", "8,741", "35.8%", "扣除 10-22 的初始导入 12,194 行"],
       ["陈阳（yttt697）", "33", "6,173", "25.2%", "Reputation / Discovery 上下文"],
       ["宾艺涵（XY1897 + xy1897）", "28", "3,731", "15.3%", "同一人的两个 Git 身份，已合并"],
       ["冯先顺（fxs0917）", "32", "3,298", "13.5%", "质量门禁、CI、部署与材料"],
       ["张博（tiantian + llll-b01 + zhangbo）", "23", "2,505", "10.2%", "三个 Git 身份，已合并"]],
      widths=[4.6, 2.8, 3.6, 2.2, 4.8],
      caption="表 2-3　个人贡献（排除初始导入）",
      font=8.5)
P("结论：排除初始导入后，最高占比 35.8%、最低 10.2%，没有出现「一人包揽」的情况。"
  "直接用 GitHub Contributors 的 49.3% 会显著高估 PO 的产出，原因就是那一次导入提交。",
  indent=True)

H("2.3　过程改进", 2)
TABLE(["序号", "发现的问题", "改进行动", "落实 Sprint", "效果（数据）"],
      [["1", "S1 后期出现「代码写完但没进 CI」，回归靠人工发现",
        "把端到端测试接入 CI 的 `e2e` job，作为 PR 必需检查", "Sprint 3",
        "S3 之后 PR 合并前必经 e2e；e2e 稳定为 `Tests run: 6`，连续 10 次运行通过"],
       ["2", "`develop → main` 同步反复撤销审批，返工 4 次",
        "发布改走冻结分支 `release/*`，并固定使用 merge commit", "Sprint 4",
        "同步 PR 一次批完（#170/#180/#188），不再出现「批准后又被 dismiss」"]],
      widths=[1.2, 5.4, 5.2, 2.2, 5.2],
      caption="表 2-4　回顾会改进行动及落实情况")
P("完整的会议记录、出勤与站会记录见 D3 敏捷过程证据包；两次改进行动的原始回顾见 "
  "docs/retro/sprint-3.md 与 docs/retro/sprint-4.md。")

PAGEBREAK()

# ══════════════ 3 需求分析 ══════════════
H("3　需求分析", 1)

H("3.1　用户故事地图", 2)
P("产品待办列表共 48 条用户故事，按四个限界上下文组织为四列，纵向按发布优先级（MoSCoW）排列：")
TABLE(["上下文", "故事数", "主要用户活动", "代表故事"],
      [["Identity", "8", "注册登录、加入课程、个人资料、角色与禁用", "PB-05 / PB-40 / PB-41 / PB-47"],
       ["Q&A", "13", "提问、回答、评论、投票、采纳、标签、编辑与软删除", "PB-06 / PB-10 / PB-11 / PB-13"],
       ["Reputation", "11", "声望账本、徽章、悬赏、排行榜、对账", "PB-20 / PB-22 / PB-24 / PB-26"],
       ["Discovery", "10", "搜索与投影、通知与 SSE、相关问题推荐", "PB-31 / PB-32 / PB-34 / PB-36"],
       ["工程与流程", "6", "仓库与 CI、一键环境、演示数据、发布", "PB-01 / PB-04 / PB-46"]],
      widths=[3.0, 2.0, 7.2, 4.4],
      caption="表 3-1　用户故事地图（按上下文）")
P("优先级分布：Must 30 条、Should 13 条、Could 4 条、Won't 1 条。完整列表与状态见 "
  "D3-agile/product-backlog.md，追溯矩阵见 D3-agile/traceability.md。")

H("3.2　核心用户故事与验收标准", 2)
TABLE(["编号", "用户故事", "验收标准（Given-When-Then）", "优先级", "点数"],
      [["PB-06", "作为学生，我可以发布带标签、可关联课程的问题",
        "Given 已登录且已通过身份认证；When 提交标题（≥10 字）、正文（≥20 字）与 1–5 个标签；"
        "Then 问题出现在该课程列表首位，标签可点击筛选", "Must", "5"],
       ["PB-10", "作为提问者或课程管理者，我可以采纳一个最佳答案",
        "Given 我是该问题提问者且问题尚未采纳；When 点击「采纳」；Then 该答案标记已采纳并置顶，"
        "回答者声望 +15（自问自答不加分）；同一问题重复采纳返回 409", "Must", "5"],
       ["PB-11", "作为用户，我可以对他人的问题/回答投票、改投或撤销",
        "Given 我不是内容作者；When 投赞成票；Then 作者声望 +10 且每天正向投票所得累计不超过 200；"
        "再次点击同方向则撤销、点击反方向则改投，分数按差值变化", "Must", "5"],
       ["PB-24", "作为课程管理者，我可以为问题发起悬赏并冻结积分",
        "Given 我有课程管理者角色且可用积分 ≥ 悬赏额；When 发起 10–500 分、1–14 天的悬赏；"
        "Then 可用积分减少、冻结积分增加，问题卡片出现倒计时；同一问题不能同时有两个进行中的悬赏", "Must", "3"],
       ["PB-31", "作为用户，我可以用中英文关键词搜索并筛选排序",
        "Given 搜索投影已随事件更新；When 输入「跳表」并选择按相关度排序；Then 返回命中问题列表；"
        "输入单个汉字时返回 422（DIS-1001），避免全表扫描", "Must", "5"],
       ["PB-40", "作为管理员，我可以禁用违规账号并使其立即下线",
        "Given 我是管理员；When 禁用某账号；Then 该账号状态变为禁用，其全部会话被删除，"
        "原 Cookie 请求 `/api/v1/auth/me` 返回 401", "Should", "5"]],
      widths=[1.6, 5.2, 8.4, 1.5, 1.2],
      caption="表 3-2　核心用户故事与验收标准",
      font=8.5)

H("3.3　非功能需求", 2)
TABLE(["编号", "类别", "需求描述", "度量指标", "验证方法"],
      [["NFR-01", "性能", "问题列表接口在常规负载下响应及时", "读路径 ≥ 900 RPS，p95 < 20 ms", "k6 压测（D4 §压测）"],
       ["NFR-02", "性能", "发帖等写操作不阻塞用户", "写路径 ≥ 150 RPS，p95 < 100 ms", "k6 压测（load-test-write.md）"],
       ["NFR-03", "安全", "会话失效即时生效", "禁用后下一次请求即 401，无 TTL 窗口", "DisableUserSessionRevocationIT"],
       ["NFR-04", "安全", "越权操作被拒绝", "非作者编辑/删除返回 403，数据不变", "集成测试 IT-Q-03"],
       ["NFR-05", "安全", "密码与敏感字段不明文落库", "密码 BCrypt，邮箱 HMAC 后入库", "代码审查 + 迁移脚本"],
       ["NFR-06", "可维护性", "领域层覆盖率受门禁约束", "领域层行覆盖率 ≥ 75%，构建失败即阻断", "JaCoCo `haltOnFailure`"],
       ["NFR-07", "可维护性", "架构依赖方向不可越界", "8 条 ArchUnit 规则全部以测试形式执行", "`mvn test -pl co-bootstrap`"],
       ["NFR-08", "可靠性", "跨上下文事件可重放且不重复计分", "同一事件重复投递后账本不变", "ReputationReplayIdempotencyTest"],
       ["NFR-09", "可运维性", "部署失败可回滚", "回滚后仍可登录，旧版本镜像保留", "deploy.sh rollback 演练"]],
      widths=[1.8, 2.2, 5.6, 4.4, 3.6],
      caption="表 3-3　非功能需求（均可度量）",
      font=9)

PAGEBREAK()

# ══════════════ 4 系统设计 ══════════════
H("4　系统设计", 1)

H("4.1　总体架构", 2)
P("系统采用模块化单体：一个 Spring Boot 部署单元，内部按四个限界上下文物理分包，"
  "上下文之间只能通过 `*-api` 接口或集成事件通信。工程共 27 个 Maven 模块，"
  "每个上下文按六边形分层拆为 domain / application / infrastructure / interfaces 四个子模块。")
if ARCH.exists():
    doc.add_picture(str(ARCH), width=Cm(15.5))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    CAPTION("图 4-1　限界上下文映射（源：docs/ddd/context-map.md，自动渲染）", before=False)
else:
    CAPTION("图 4-1　限界上下文映射（此处插入 docs/final/architecture.png）", before=True)

TABLE(["层次", "技术", "版本", "选型理由"],
      [["前端", "React + TypeScript + Vite", "React 18 / Vite 5", "构建快、类型契约清晰，与后端 API 解耦"],
       ["后端", "Java + Spring Boot", "JDK 21 / Boot 3.4.5", "团队已熟悉；JDK 21 提供虚拟线程与 records"],
       ["持久化", "MySQL（InnoDB）", "8.0", "事务与唯一约束承担幂等；ngram 全文索引支持中文"],
       ["缓存与会话", "Redis", "7", "会话共享（多实例）、问题列表读缓存"],
       ["测试", "JUnit 5 / Testcontainers / Playwright", "—", "真实容器起 MySQL 与 Redis，避免 mock 漂移"],
       ["构建与部署", "Maven + Docker Compose + GitHub Actions", "—", "一条命令起全套；CI 四道门禁"]],
      widths=[2.4, 5.0, 2.8, 7.4],
      caption="表 4-1　技术选型")
P("关键取舍：不引入 Elasticsearch（用 MySQL ngram 全文索引，ADR-005），不引入分布式事务"
  "（用事务性发件箱，ADR-002），不使用 JWT（用服务端会话，ADR-003）。三条都在 4.6 节展开。")

H("4.2　与初始版本的集成", 2)
P("教师提供的初始版本只包含注册、登录与基础用户模型。本团队在此之上扩展，未破坏原有链路：")
TABLE(["初始版本组件", "复用方式", "本团队的修改", "回归验证"],
      [["`User` 实体与 `id_user` 表", "扩展",
        "新增 `verified`、`disabled_at`、`college`、`class_name` 字段与角色枚举值 TEACHER/TA",
        "`UserTest`、`UserRegistrationServiceTest`"],
       ["注册与登录接口", "直接复用",
        "仅在返回体补充 `verified` 等字段，请求契约不变", "`CampusOverflowFlowIT` 登录链路"],
       ["会话与鉴权机制", "扩展",
        "Redis 会话增加按 principal 反查（`SpringSessionRevoker`），支持禁用即下线", "`DisableUserSessionRevocationIT`"],
       ["原有测试用例", "直接复用",
        "一条未改，全部保留在全量测试中", "`mvn test` 中 identity 模块 100% 通过"]],
      widths=[4.2, 2.2, 6.6, 4.6],
      caption="表 4-2　初始版本组件的复用与修改")
P("证明原有功能未被破坏的方式有三层：单元测试（`co-identity-*` 共 315 个可执行行、覆盖率 85%–96%）、"
  "集成测试（登录、登出、会话失效）、端到端测试（`CampusOverflowFlowIT` 的注册→登录→提问→回答→采纳全链路）。")

H("4.3　领域模型与数据库设计", 2)
P("数据库按上下文前缀隔离，共 15 张表。核心表与关键约束如下：")
TABLE(["表名", "说明", "主要字段", "索引与约束"],
      [["`id_user`", "用户（初始版本扩展）", "username, display_name, email_hash, role, verified, disabled_at",
        "UK(username)、UK(display_name)、UK(email_hash)"],
       ["`id_course` / `id_course_member`", "课程与选课关系", "code, term / course_id, user_id, role",
        "UK(code, term)、UK(course_id, user_id)"],
       ["`qa_question`", "问题", "course_id, author_id, title, body, accepted_answer_id, deleted_at",
        "IDX(course_id, created_at)"],
       ["`qa_answer`", "回答", "question_id, author_id, body, endorsed_by, deleted_at", "IDX(question_id)"],
       ["`qa_vote`", "投票记录", "voter_id, target_type, target_id, value", "UK(voter_id, target_type, target_id)"],
       ["`qa_tag` / `qa_question_tag`", "标签与关联", "name / question_id, tag", "PK(name)、PK(question_id, tag)"],
       ["`rep_account` / `rep_ledger`", "账户与账本", "user_id, score, frozen / event_id, user_id, reason, delta",
        "UK(event_id, user_id, reason)"],
       ["`rep_bounty` / `rep_badge`", "悬赏与徽章", "question_id, sponsor_id, points, status / user_id, badge_code",
        "UK(user_id, badge_code)"],
       ["`dis_search_doc`", "搜索投影", "question_id, title, body, tags, score", "PK(question_id)"],
       ["`dis_notification`", "通知", "recipient_id, source_event_id, type, read_at",
        "UK(source_event_id, recipient_id)"],
       ["`outbox_event` / `processed_event`", "发件箱与消费位点", "event_id, payload, published_at / event_id, consumer",
        "UK(event_id)、PK(event_id, consumer)"],
       ["`audit_log`", "审计日志", "actor_id, action, target, created_at", "IDX(created_at)"]],
      widths=[4.4, 3.2, 6.4, 3.6],
      caption="表 4-3　核心数据表与约束",
      font=8.5)
P("三个唯一键承担幂等职责：`rep_ledger` 的 `(event_id, user_id, reason)` 保证同一事件不会重复记账；"
  "`processed_event` 的 `(event_id, consumer)` 记录消费位点；`dis_notification` 的 "
  "`(source_event_id, recipient_id)` 保证同一事件不会重复通知。")

H("4.4　接口设计", 2)
P("RESTful 约定：资源用复数名词，动作用子资源表达（如 `POST /api/v1/questions/{id}/accept`）；"
  "全部接口以 `/api/v1` 前缀版本化；写操作要求 CSRF 令牌；统一响应格式为：")
CODE(['{', '  "code": 0,', '  "message": "ok",', '  "data": { }', '}'])
P("错误码按「上下文前缀 + 四位数字」编码，四位数字中首位表示类别：1 为领域规则校验，2 为状态冲突，"
  "3 为权限，4 为应用层与资源。全仓共 48 个错误码，CI 中有脚本（`scripts/check-error-codes.py`）"
  "校验代码与文档是否一致。")
TABLE(["错误码段", "HTTP", "含义", "典型场景"],
      [["`ID-1xxx`", "400 / 422", "身份与课程的领域规则校验", "用户名非法、密码强度不足、课程编码重复"],
       ["`ID-2xxx`", "409", "唯一性冲突", "创建教职工账号时工号/昵称/邮箱重复（ID-2001）"],
       ["`ID-3xxx`", "403", "权限", "非管理员调用管理接口"],
       ["`QA-1xxx`", "400 / 422", "问答领域校验", "标题不足 10 字（QA-1001）、标签超过 5 个（QA-1005）"],
       ["`QA-2xxx`", "409", "状态冲突", "重复采纳（QA-2002）"],
       ["`QA-3xxx`", "403", "权限", "非作者编辑、非课程管理者删除"],
       ["`REP-1xxx`", "400 / 422", "声誉与悬赏规则", "悬赏超出 10–500 分、积分不足"],
       ["`REP-2xxx`", "409", "悬赏状态冲突", "同一问题已有进行中的悬赏（REP-2001）"],
       ["`DIS-1001`", "422", "搜索词过短", "单字关键词拒绝，避免全表扫描"]],
      widths=[3.0, 2.4, 5.0, 7.0],
      caption="表 4-4　错误码分段与典型场景",
      font=9)
P("接口文档地址：应用启动后访问 `http://localhost:8080/swagger-ui/index.html`，"
  "分组为 identity / qa / reputation / discovery 四组，与上下文一一对应。核心接口清单见下表。")
TABLE(["方法", "路径", "说明", "需登录"],
      [["POST", "/api/v1/auth/register", "学生注册", "否"],
       ["POST", "/api/v1/auth/login", "登录（建立服务端会话）", "否"],
       ["GET", "/api/v1/questions", "问题列表（分页、按课程筛选）", "是"],
       ["POST", "/api/v1/questions", "发布问题", "是"],
       ["POST", "/api/v1/questions/{id}/accept", "采纳回答", "是"],
       ["POST", "/api/v1/answers/{id}/vote", "对回答投票", "是"],
       ["POST", "/api/v1/questions/{id}/bounty", "发起悬赏", "是"],
       ["GET", "/api/v1/search/questions", "搜索问题", "是"],
       ["GET", "/api/v1/notifications", "通知列表与未读数", "是"],
       ["GET", "/api/v1/notifications/stream", "SSE 实时推送", "是"],
       ["POST", "/api/v1/admin/users/{id}/disable", "禁用账号并下线会话", "是（管理员）"]],
      widths=[2.0, 7.6, 6.2, 2.6],
      caption="表 4-5　核心接口清单（节选）",
      font=9)

H("4.5　关键流程时序", 2)
P("以下两个流程是本系统最关键的链路。完整时序图见 docs/ddd/events.md，此处以步骤表描述。")
P("流程一：采纳答案 → 声望变化 → 通知（跨三个上下文）。", bold=True, indent=False)
TABLE(["序", "参与方", "动作", "失败后的处理"],
      [["1", "Q&A（接口层）", "`POST /questions/{id}/accept`，校验提问者身份与未采纳状态", "403 / 409 直接返回"],
       ["2", "Q&A（领域层）", "`Question.accept(answerId, actor)` 标记采纳", "领域异常，事务回滚"],
       ["3", "Q&A（应用层）", "同一本地事务写 `qa_question` 与 `outbox_event`（3 条事件）", "整体回滚，不留半成品"],
       ["4", "平台（OutboxRelay）", "`SKIP LOCKED` 认领未发布事件，按序投递到进程内总线", "指数退避重试；超 10 次进死信"],
       ["5", "Reputation", "`reputation.answer.accepted` → 账本 +15、徽章判定", "`processed_event` 去重，重放不重复计分"],
       ["6", "Discovery", "同一事件 → 写通知投影、更新搜索投影", "`dis_notification` 唯一键去重"],
       ["7", "前端", "SSE 收到 `notification` 事件 → 未读数 +1（断线退回 30 秒轮询）", "轮询兜底"]],
      widths=[1.2, 3.4, 8.4, 5.4],
      caption="表 4-6　采纳答案流程",
      font=9)

P("流程二：发布问题 → 标签处理 → 进入列表与搜索投影。", bold=True, indent=False)
TABLE(["序", "参与方", "动作", "说明"],
      [["1", "Q&A（接口层）", "`POST /questions`，校验长度、标签数量与课程归属", "422 返回具体错误码"],
       ["2", "Q&A（领域层）", "`Question.publish(...)` 校验标题 ≥10、正文 ≥20、标签 1–5", "领域规则内聚在值对象"],
       ["3", "Q&A（应用层）", "写 `qa_question`、`qa_question_tag` 与 `outbox_event`", "同一事务"],
       ["4", "Discovery", "`qa.question.published` → 生成 `dis_search_doc`", "投影可重建"],
       ["5", "平台", "列表缓存失效", "缓存 key 按课程与页号"],
       ["6", "前端", "列表首屏出现新问题", "按 `created_at` 倒序"]],
      widths=[1.2, 3.4, 8.4, 5.4],
      caption="表 4-7　发布问题流程",
      font=9)

H("4.6　架构决策记录（ADR）", 2)
P("仓库共维护 12 条 ADR（docs/adr/001–012），每条包含背景、备选方案、决定与后果。此处摘要两条影响面最大的。")
TABLE(["标题", "ADR-002　事务性发件箱（而非分布式事务）"],
      [["状态", "已采纳"],
       ["日期", "2026-10-22"],
       ["背景", "采纳答案需要同时改变 Q&A、Reputation、Discovery 三个上下文的状态。"
                "任一步失败都会出现「已采纳但没加分」或「加了分但没通知」的中间态。"],
       ["备选方案", "① 两阶段提交 / Seata 等分布式事务；② 应用层同步调用三个上下文，任一失败则整体回滚；"
                    "③ 事务性发件箱 + 消费端幂等。"],
       ["决定", "采用方案 ③：业务表与 `outbox_event` 在同一本地事务写入，中继按序投递，消费端用唯一键与"
                "消费位点保证幂等。"],
       ["后果", "正面：无跨库事务、无分布式协调组件；事件可重放，投影可重建；投递失败可见（死信面板）。"
                "负面：一致性为最终一致，存在毫秒到秒级延迟；需要自行保证幂等（三个唯一键）；"
                "中继成为新的单点，需要监控积压。"]],
      widths=[2.6, 13.8],
      caption="表 4-8　ADR-002 摘要",
      font=9)

TABLE(["标题", "ADR-005　中文全文检索使用 MySQL ngram（而非 Elasticsearch）"],
      [["状态", "已采纳"],
       ["日期", "2026-10-23"],
       ["背景", "MySQL 默认分词对中文无效，「跳表」无法命中「跳表 vs 红黑树」。"],
       ["备选方案", "① Elasticsearch；② MySQL ngram 全文索引；③ `LIKE '%关键词%'` 模糊匹配。"],
       ["决定", "采用方案 ②：`ngram` 分词器建全文索引，并对过短查询（单字）直接拒绝。"],
       ["后果", "正面：不引入新组件与同步链路，运维复杂度不变；可配合相关度排序。"
                "负面：索引体积明显增大；中文相关度排序弱于专用检索引擎；单字查询必须拒绝（DIS-1001）。"]],
      widths=[2.6, 13.8],
      caption="表 4-9　ADR-005 摘要",
      font=9)

PAGEBREAK()

# ══════════════ 5 实现说明 ══════════════
H("5　实现说明", 1)

H("5.1　代码结构与分层", 2)
P("后端每个上下文按六边形架构分四层，依赖方向只能由外向内，由 ArchUnit 规则强制：")
CODE(["backend/",
      "├── co-shared-kernel/            领域事件、出站契约、通用值对象（不依赖任何上下文）",
      "├── co-identity/                 co-identity-{domain,application,infrastructure,interfaces,api}",
      "├── co-qa/                       co-qa-{domain,application,infrastructure,interfaces,api}",
      "├── co-reputation/               co-reputation-{domain,application,infrastructure,interfaces,api}",
      "├── co-discovery/                co-discovery-{domain,application,infrastructure,interfaces,api}",
      "└── co-bootstrap/                装配、配置、数据库迁移、端到端测试",
      "",
      "frontend/src/",
      "├── pages/        页面组件（9 个）",
      "├── api.ts        统一请求封装（CSRF、错误码映射）",
      "└── types.ts      与后端契约对应的类型定义"])
TABLE(["层", "包或目录", "职责"],
      [["表示层", "`*-interfaces`", "接收 HTTP 请求、参数校验、组装统一响应、CSRF 与鉴权拦截"],
       ["应用层", "`*-application`", "编排用例、事务边界、发布领域事件；不含业务规则"],
       ["领域层", "`*-domain`", "聚合根、实体、值对象与领域规则（长度、上限、状态机）"],
       ["数据访问层", "`*-infrastructure`", "仓储实现、JPA 映射、迁移脚本"],
       ["前端", "`frontend/src`", "页面与组件、API 封装、错误提示"]],
      widths=[2.6, 4.4, 9.4],
      caption="表 5-1　分层职责")

H("5.2　关键实现", 2)
H("5.2.1　安全", 3)
TABLE(["风险", "对策", "实现位置", "验证测试"],
      [["XSS（问答正文）", "React 渲染时转义；Markdown 白名单，不执行脚本", "`frontend/src` 渲染组件",
        "演示脚本第 2 步：正文写入 `<script>` 不执行"],
       ["SQL 注入", "全部经 JPA / 参数化查询；排序字段白名单", "`*-infrastructure`",
        "代码审查 + ArchUnit 分层约束"],
       ["越权访问", "应用层校验 Actor 与资源归属（作者/课程管理者）", "`*CommandService`",
        "IT-Q-03、QA-3001~3004"],
       ["密码存储", "BCrypt 加盐哈希，不可逆", "`PasswordPolicy` / `User`", "`UserTest`"],
       ["邮箱等敏感字段", "HMAC 后入库，仅保留可检索的哈希", "`id_user.email_hash`", "迁移脚本约束"],
       ["CSRF", "写操作要求 `X-XSRF-TOKEN` 头", "Web 配置层", "部署验收第 4 条断言"],
       ["会话失效", "禁用账号即删除其全部 Redis 会话", "`SpringSessionRevoker` + `@Transactional`",
        "`DisableUserSessionRevocationIT`"]],
      widths=[3.2, 5.4, 5.2, 3.6],
      caption="表 5-2　安全风险与对策",
      font=9)

H("5.2.2　性能", 3)
P("采取了四项措施，并做了对照测量（压测方法与原始数据见 D4 与 docs/reports/load-test*.md）：")
BULLET("分页：问题列表强制分页（默认 20 条，上限 50），避免全表返回；")
BULLET("索引：`qa_question` 按 `(course_id, created_at)` 建复合索引，覆盖列表主查询；`qa_vote` 唯一键兼作查询索引；")
BULLET("缓存：问题列表走 Redis 读缓存，配合事件驱动的失效策略；")
BULLET("异步：声誉、通知、搜索投影全部走发件箱异步，写请求不等下游。")
TABLE(["场景", "吞吐", "p95 延迟", "说明"],
      [["读路径（开缓存）", "4,371 RPS", "3.9 ms", "问题列表，缓存命中率 99.99%"],
       ["读路径（关缓存，对照）", "926 RPS", "15.9 ms", "同一脚本关闭缓存，用于验证缓存收益"],
       ["写路径（发帖）", "157 RPS", "75 ms", "单机单账号；outbox 同事务写入"],
       ["部署验收", "8 / 8", "—", "两套环境（原生栈 + compose）各跑一遍"]],
      widths=[5.0, 3.0, 3.2, 6.2],
      caption="表 5-3　性能测量结果",
      font=9)
P("对照测量的意义：开缓存与关缓存的吞吐差了 4.7 倍，说明缓存是本系统读性能的主要来源，"
  "而不是数据库本身。写路径未做进一步优化 —— 课程规模（一个班几十人）远低于 157 RPS，"
  "继续优化的收益低于维护成本。")

H("5.3　代码质量", 3)
P("本项目未引入 Checkstyle / SonarQube，改用两类可执行的强制约束替代，原因是："
  "格式化类检查的收益低于「架构约束」与「覆盖率门禁」，而后两者可以用测试直接阻断合并。")
TABLE(["手段", "检查范围", "结果", "说明"],
      [["ArchUnit", "全部后端模块", "8 条规则全部执行，0 违规",
        "FF-1 领域层无框架依赖、FF-2 上下文只经 *-api、FF-4 依赖由外向内等"],
       ["JaCoCo 覆盖率门禁", "领域层", "94.5%（582/616 行），门禁 0.75",
        "`haltOnFailure=true`，低于阈值构建失败"],
       ["`scripts/check-error-codes.py`", "错误码", "48 个错误码，代码与文档一致",
        "防止改代码漏改文档"],
       ["Conventional Commits 校验", "提交信息", "全部符合 `type(scope): subject`",
        "由 PR 模板与评审共同保证"]],
      widths=[4.2, 4.0, 5.0, 5.2],
      caption="表 5-4　代码质量手段与结果",
      font=9)
P("一个值得记录的发现：ArchUnit 的 8 条规则曾长期只有 1 条真正执行 —— 其余 7 条写成 "
  "`static final ArchRule` 字段，在 `archunit-junit5 1.3.0` + `surefire 3.5.3` 组合下不会被注册为测试。"
  "通过把表名前缀故意改坏做破坏性验证确认了这一点（改坏后仍 BUILD SUCCESS），"
  "修正后 8 条全部执行、破坏性验证立即失败。")

PAGEBREAK()

# ══════════════ 6 测试摘要 ══════════════
H("6　测试摘要", 1)
P("测试分三层，另加覆盖率统计。详细用例、原始数据与 HTML 覆盖率报告见 D4 测试报告。")
H("6.1　测试概况", 2)
TABLE(["层次", "工具", "用例数", "通过率", "行覆盖率", "分支覆盖率"],
      [["单元测试", "JUnit 5 + AssertJ + Mockito", "462", "100%", "全模块 65.5%", "—"],
       ["单元测试（领域层）", "同上", "—", "—", "94.5%（582/616）", "93.1%"],
       ["集成测试", "Spring Boot Test + Testcontainers", "6", "100%", "—", "—"],
       ["端到端测试", "Testcontainers + 全链路 IT", "6", "100%", "—", "—"],
       ["架构测试", "ArchUnit", "8", "100%", "—", "—"]],
      widths=[4.0, 5.4, 2.2, 2.0, 4.4, 3.2],
      caption="表 6-1　测试概况",
      font=9)
P("分模块覆盖率详见 D4；领域层四个模块中，`co-reputation-domain`、`co-discovery-domain` 达到 100%，"
  "`co-qa-domain` 94.1%，`co-identity-domain` 85.1%，均高于 0.75 门禁。")

H("6.2　缺陷统计", 2)
P("项目未使用 `type:bug` 标签做缺陷登记（全仓 61 个 Issue 中标记为缺陷的为 0），"
  "缺陷主要通过评审意见与 CI 红灯暴露。下表列出影响最大的三条，均为流程内自查发现：")
TABLE(["严重级别", "发现数", "已修复", "遗留", "典型缺陷"],
      [["致命", "1", "1", "0", "`ArchitectureTest` 8 条规则只有 1 条执行（#189）"],
       ["严重", "1", "1", "0", "`nginx.conf` 重复 `proxy_read_timeout` 导致容器无法启动（#187）"],
       ["一般", "2", "2", "0", "`deploy.sh` 未校验 `CO_FIELD_KEY` 占位符（#159）；ADR-011 对 Redis 故障描述有误（#181）"],
       ["轻微", "若干", "—", "—", "文档数字过期、截图清单与实际文件不符（#191）"]],
      widths=[2.6, 2.2, 2.2, 2.0, 7.4],
      caption="表 6-2　缺陷统计",
      font=9)

H("6.3　持续集成", 2)
P("工作流文件为 `.github/workflows/ci.yml` 与 `deploy-smoke.yml`，触发条件为 `pull_request` 与 "
  "`push` 到 `main`/`develop`。`main` 的最近一次全量运行（run #320，12-03）四个 job 全部 success："
  "变更范围、后端构建与验证、前端构建、端到端测试。PR 合并前强制要求这些检查通过（分支保护规则）。")
P("另外 `deploy-smoke` 在每次 PR 上执行「全栈部署与登录闭环」：compose 起全套服务、跑 8 条断言、"
  "验证登录取会话。这条流水线在 #187 上成功拦截了一次 nginx 配置错误。")

PAGEBREAK()

# ══════════════ 7 部署与运行 ══════════════
H("7　部署与运行", 1)
H("7.1　环境要求", 2)
TABLE(["软件", "版本要求", "说明"],
      [["JDK", "21", "原生启动需要；用 Docker 部署时由镜像内置"],
       ["Node.js", "20+", "仅前端构建需要"],
       ["Docker 与 Docker Compose", "Docker 24+ / Compose v2", "一键启动方式，推荐"],
       ["MySQL", "8.0", "需支持 ngram 分词；由 compose 提供"],
       ["Redis", "7", "会话与缓存；由 compose 提供"],
       ["内存", "≥ 4 GB 可用", "6 个容器合计约 2 GB"]],
      widths=[6.0, 4.4, 8.0],
      caption="表 7-1　运行环境要求")

H("7.2　一键启动步骤", 2)
P("在干净环境中按以下步骤启动（评委可据此验证）：")
CODE(["git clone https://github.com/hbuas-se-2026fall/cs2412-team01-campus-overflow.git",
      "cd cs2412-team01-campus-overflow",
      "git checkout v1.0-final",
      "cp deploy/.env.example deploy/.env        # 按需修改端口与密钥",
      "docker compose up -d --build",
      "# 启动完成后访问 http://localhost:8080"])
P("启动后应用会自动执行数据库迁移并加载演示数据（`demo` profile 下 20 个问题、15 个标签、3 类账号）。"
  "健康检查地址为 `http://localhost:8080/actuator/health`，返回 `{\"status\":\"UP\"}` 即就绪。")

H("7.3　测试账号", 2)
TABLE(["角色", "用户名", "密码", "说明"],
      [["学生 A", "2023001", "Campus2026", "提问者，已认证"],
       ["学生 B", "2023003", "Campus2026", "回答者，声誉较高"],
       ["管理员", "admin01", "Campus2026", "认证学生、创建教职工、禁用账号"],
       ["教师", "T2001", "Campus2026", "课程 CS2001 创建者，可认证与发起悬赏"],
       ["助教", "TA3001", "Campus2026", "课程内管理与认证"]],
      widths=[3.0, 4.2, 4.0, 7.2],
      caption="表 7-2　测试账号（demo profile）")

PAGEBREAK()

# ══════════════ 8 总结与反思 ══════════════
H("8　总结与反思", 1)
H("8.1　目标达成情况", 2)
P("对照第 1 章的功能完成情况与第 3 章的非功能需求：")
BULLET("功能：必做 8 项全部完成；选做 6 项完成 5 项；48 条用户故事中 44 条交付，1 条（PB-48）明确不做，1 条（PB-42）未开始。")
BULLET("质量：单元测试 462 例 0 失败；领域层行覆盖率 94.5%，门禁 0.75；8 条架构规则全部执行。")
BULLET("性能：读路径 4,371 RPS（p95 3.9 ms）、写路径 157 RPS（p95 75 ms），均满足 NFR-01/02。")
BULLET("部署：compose 一键启动；8 条验收断言在两套环境各 8/8；回滚演练通过。")
BULLET("过程：5 个迭代、134 点交付、完成率 94.4%；CI 四道门禁全程有效。")

H("8.2　遗留问题与改进方向", 2)
TABLE(["序号", "问题", "影响", "改进方向", "Issue / 出处"],
      [["1", "PB-42 前端体验优化未做（分页、骨架屏、错误重试、Markdown 实时预览）",
        "长列表体验与编辑体验一般，不影响功能正确性", "作为下个迭代首个候选；可先做骨架屏与错误重试（各 1 点）", "#110"],
       ["2", "个人贡献口径失真：GitHub 提交数把 10-22 的初始导入（12,194 行 / 305 文件）计入 PO 名下，"
        "且同一人存在多个 Git 身份（XY1897/xy1897、tiantian/llll-b01/zhangbo）",
        "直接引用 Contributors 会把 PO 的占比高估到 49.3%，低估其他成员",
        "统一按「排除初始导入的代码行 + 合并 PR + 评审次数」三口径统计，并在 D5 注明身份映射", "D5 表 19"],
       ["3", "Sprint 2–4 燃尽图缺逐日数据",
        "速度与进度难以逐日复盘", "站会数据从 Issue 状态自动生成，不靠人工补录", "D3-agile/burndown"],
       ["4", "压测为单机单账号",
        "4,371 RPS 是理论上界，不是实测容量", "引入多机压测与混合读写场景", "load-test.md"],
       ["5", "MySQL 与应用同机部署",
        "单机故障即全站不可用", "拆库到独立主机，补跨机延迟与故障演练", "deploy-acceptance.md"],
       ["6", "SSE 通道已实现但生产镜像需重建才生效",
        "演示环境仍可能是轮询行为", "把镜像重建纳入发布清单并验证", "#187 / D1 第 12 页"]],
      widths=[1.2, 6.0, 4.0, 5.0, 3.0],
      caption="表 8-1　遗留问题与改进方向",
      font=8.5)

H("8.3　成员个人收获", 2)
P("（每人不超过 150 字，由本人填写后汇总；此处为待填占位，定稿前替换。）", indent=False)
TABLE(["成员", "个人收获（不超过 150 字）"],
      [["韦国超", "【待填】"],
       ["冯先顺", "【待填】"],
       ["陈阳", "【待填】"],
       ["宾艺涵", "【待填】"],
       ["张博", "【待填】"]],
      widths=[3.2, 13.2],
      caption="表 8-2　成员个人收获")

PAGEBREAK()

# ══════════════ 附录 ══════════════
H("附录 A　术语表", 1)
TABLE(["术语", "解释"],
      [["用户故事", "从用户视角描述需求的简短陈述，格式为「作为……我想……以便……」"],
       ["故事点", "团队对用户故事相对工作量的估算单位，本项目的基准速度约为 43 点/迭代"],
       ["Sprint", "Scrum 的固定迭代周期，本项目为 2 周"],
       ["燃尽图", "显示迭代内剩余工作量随时间变化的图表，须含理想线"],
       ["ADR", "架构决策记录，记录一项设计决策的背景、备选方案、决定与后果"],
       ["限界上下文", "领域驱动设计中的模型边界，本系统含 Identity / Q&A / Reputation / Discovery 四个"],
       ["事务性发件箱", "把待发布事件与业务数据写在同一事务，再由中继异步投递的一致性模式"],
       ["幂等", "同一操作重复执行多次与执行一次的结果相同"],
       ["投影", "由事件推导出的只读视图，如搜索索引与通知；可重建"],
       ["最终一致", "允许短时间不一致，但最终收敛到一致状态"],
       ["PR", "拉取请求；本项目要求至少 1 名非作者批准且 CI 通过才能合并"],
       ["覆盖率门禁", "覆盖率低于阈值即构建失败的保护机制"]],
      widths=[3.4, 13.0],
      caption="表 A-1　术语表",
      font=9)

H("附录 B　团队 AI 工具使用汇总", 1)
P("按模板要求汇总（与各成员 D8 个人贡献声明一致）。未使用 AI 工具的成员在表中填写「未使用」。", indent=False)
TABLE(["工具", "使用场景", "使用成员", "涉及模块或 PR", "人工验证方式"],
      [["【待填】", "【待填】", "【待填】", "【待填】", "【待填】"],
       ["", "", "", "", ""],
       ["", "", "", "", ""],
       ["", "", "", "", ""]],
      widths=[3.4, 4.4, 2.6, 3.4, 4.6],
      caption="表 B-1　AI 工具使用汇总",
      font=9)

# 页脚页码
section = doc.sections[0]
footer_p = section.footer.paragraphs[0]
footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
footer_run = footer_p.add_run("cs2412-team01 · CampusOverflow · v1.0-final　　第 ")
footer_run.font.size = Pt(9)
run = footer_p.add_run()
fld = OxmlElement("w:fldSimple")
fld.set(qn("w:instr"), "PAGE")
run._r.addnext(fld)
tail = footer_p.add_run(" 页")
tail.font.size = Pt(9)

OUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(str(OUT))
print("已生成:", OUT)
print("段落数:", len(doc.paragraphs), "表格数:", len(doc.tables))