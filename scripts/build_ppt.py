#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按《答辩资料模板》模板 A 的 14 页结构生成 D1 答辩演示文稿。

输出：
  docs/defense/D1-答辩演示文稿.pptx
  docs/final/campus-overflow.pptx（同内容，供 README 引用）
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[1]
OUT_DEFENSE = ROOT / "docs" / "defense" / "D1-答辩演示文稿.pptx"
OUT_FINAL = ROOT / "docs" / "final" / "campus-overflow.pptx"

INK = RGBColor(0x1B, 0x20, 0x27)
MUTED = RGBColor(0x63, 0x6B, 0x76)
ACCENT = RGBColor(0x1F, 0x6F, 0xEB)
ACCENT2 = RGBColor(0xD9, 0x6A, 0x00)
GREEN = RGBColor(0x1B, 0x7F, 0x4B)
LIGHT = RGBColor(0xF2, 0xF4, 0xF7)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LINE = RGBColor(0xD5, 0xDA, 0xE1)

FONT = "Microsoft YaHei"
W, H = Inches(13.333), Inches(7.5)

prs = Presentation()
prs.slide_width, prs.slide_height = W, H
BLANK = prs.slide_layouts[6]

DECK = []


def slide(title, num, dur=""):
    s = prs.slides.add_slide(BLANK)
    DECK.append((num, title, dur))
    return s


def header(s, num, title, sub=""):
    bar = s.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(1.0))
    bar.fill.solid()
    bar.fill.fore_color.rgb = INK
    bar.line.fill.background()
    bar.shadow.inherit = False
    t(s, 0.5, 0.16, 0.9, 0.5, [(f"{num:02d}", 25, True, RGBColor(0x6A, 0x9B, 0xF0))])
    t(s, 1.2, 0.14, 9.6, 0.6, [(title, 26, True, WHITE)])
    if sub:
        t(s, 1.22, 0.62, 11.2, 0.32, [(sub, 12, False, RGBColor(0xAF, 0xBA, 0xC9))])


def t(s, x, y, w, h, blocks, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.0):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    for i, item in enumerate(blocks):
        txt, size, bold, color = item[0], item[1], item[2], item[3]
        space = item[4] if len(item) > 4 else 0
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        if space:
            p.space_before = Pt(space)
        r = p.add_run()
        r.text = txt
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
        r.font.name = FONT
    return tb


def rect(s, x, y, w, h, fill=None, line=None, radius=True):
    from pptx.enum.shapes import MSO_SHAPE
    shp = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
                             Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(1)
    shp.shadow.inherit = False
    return shp


def footer(s, page, total=14):
    t(s, 0.5, 7.02, 7.0, 0.28, [("cs2412-team01 · CampusOverflow · v1.0-final", 11, False, MUTED)])
    t(s, 11.9, 7.02, 0.95, 0.28, [(f"{page} / {total}", 11, False, MUTED)], align=PP_ALIGN.RIGHT)


def note(s, txt):
    s.notes_slide.notes_text_frame.text = txt


# ── 1 封面 ──────────────────────────────────────────
s = slide("封面", 1)
bg = s.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
bg.fill.solid()
bg.fill.fore_color.rgb = INK
bg.line.fill.background()
bg.shadow.inherit = False
line = s.shapes.add_shape(1, Inches(0), Inches(4.55), Inches(13.333), Inches(0.05))
line.fill.solid()
line.fill.fore_color.rgb = ACCENT
line.line.fill.background()
line.shadow.inherit = False

t(s, 0.85, 1.15, 11.5, 0.4, [("《软件工程》课程团队项目 · 答辩", 15, False, RGBColor(0x9A, 0xAB, 0xC2))])
t(s, 0.85, 1.7, 11.5, 1.05, [("CampusOverflow 校园问答平台", 46, True, WHITE)])
t(s, 0.85, 2.85, 11.5, 0.5, [("让一个班的提问、回答与教师经验沉淀在一个地方", 20, False, RGBColor(0x6A, 0x9B, 0xF0))])
t(s, 0.85, 3.65, 11.6, 0.6, [("团队编号 cs2412-team01　｜　仓库 github.com/hbuas-se-2026fall/cs2412-team01-campus-overflow", 13, False, RGBColor(0xBF, 0xCA, 0xD8))])
t(s, 0.85, 4.95, 6.2, 2.0, [
    ("成员与 Scrum 角色", 13, True, RGBColor(0x8C, 0xA0, 0xB9), 0),
    ("韦国超　产品负责人 PO", 15, False, WHITE, 10),
    ("冯先顺　Scrum Master（S0/S4）/ 质量与发布", 15, False, WHITE, 5),
    ("陈阳　　开发 / S2 SM　Reputation·Discovery", 15, False, WHITE, 5),
    ("宾艺涵　开发 / S1 SM　Q&A / 集成测试", 15, False, WHITE, 5),
    ("张博　　开发 / S3 SM　前端·排行榜与通知", 15, False, WHITE, 5),
])
t(s, 7.6, 4.95, 5.2, 2.0, [
    ("答辩信息", 13, True, RGBColor(0x8C, 0xA0, 0xB9), 0),
    ("版本标签　v1.0-final", 15, False, WHITE, 10),
    ("答辩日期　2026-12-17（第 16 周 周四）", 15, False, WHITE, 5),
    ("演示时长　汇报 8 分 + 演示 6 分 + 问答 3 分", 14, False, RGBColor(0xBF, 0xCA, 0xD8), 5),
])
note(s, "封面不计时。一句话开场：CampusOverflow 是面向课程场景的问答与声誉系统。")


# ── 2 项目概述 ──────────────────────────────────────
s = slide("项目概述", 2, "0.5 min")
header(s, 2, "项目概述", "一句话愿景、三类用户、模块完成情况")
rect(s, 0.5, 1.25, 12.33, 1.05, fill=LIGHT)
t(s, 0.8, 1.42, 11.8, 0.75, [("产品愿景：为课程场景提供一个可检索、可沉淀的问答与声誉系统，替代散落在群聊里的问答。", 20, True, INK)])
t(s, 0.5, 2.55, 4.0, 0.35, [("目标用户", 16, True, ACCENT)])

for i, (role, desc) in enumerate([("学生", "提问、回答、投票、采纳"), ("助教 / 教师", "认证优质回答、发起悬赏"), ("管理员", "认证学生、创建教职工、禁用账号")]):
    x = 0.5 + i * 4.15
    rect(s, x, 2.95, 3.9, 1.0, fill=WHITE, line=LINE)
    t(s, x + 0.25, 3.08, 3.4, 0.32, [(role, 18, True, INK)])
    t(s, x + 0.25, 3.45, 3.4, 0.32, [(desc, 14, False, MUTED)])

t(s, 0.5, 4.15, 6.0, 0.35, [("模块完成情况", 16, True, ACCENT)])
t(s, 0.5, 4.55, 6.2, 2.1, [
    ("必做 8 项　　　　8 / 8 完成", 18, True, GREEN, 0),
    ("问题发布 · 回答与评论 · 标签分类 · 搜索", 14, False, INK, 6),
    ("个人主页与通知 · 投票 · 采纳 · 声望积分", 14, False, INK, 3),
    ("选做 6 项　　　　5 / 6 完成", 18, True, ACCENT2, 12),
    ("悬赏 · 徽章 · 排行榜 · 管理页 · Grafana 监控", 14, False, INK, 6),
    ("未做：前端体验优化（分页/骨架屏/Markdown 预览，3 点）", 14, False, MUTED, 3),
])
note(s, "0.5 分钟。只讲一句愿景 + 三类用户 + 「必做全完成、选做做了 5 项、剩下 1 项是什么」。")


# ── 3 团队与分工 ────────────────────────────────────
s = slide("团队与分工", 3, "0.5 min")
header(s, 3, "团队与分工", "每人负责的上下文、代表性 PR 与评审人")
rows = [
        ("韦国超", "PO", "Identity 上下文、凭证与安全、发布与材料", "#136 Grafana 四面板 · #184 计分表 · #193 D1"),
        ("冯先顺", "SM（S0/S4）", "质量门禁、CI/CD、部署与答辩材料", "#159 deploy.sh · #187 SSE 前端 · #196 D3/D5/D6"),
        ("陈阳", "开发 / S2 SM", "Reputation / Discovery 上下文", "#189 ArchUnit 8 条 · #175 管理页 · #190 架构图"),
        ("宾艺涵", "开发 / S1 SM", "Q&A 上下文、端到端测试", "#121 禁用下线 e2e · #147 术语表 v2.0 · #201 D8"),
        ("张博", "开发 / S3 SM", "前端、排行榜与通知", "#51 标签筛选 · #53 契约测试 13 例 · #79 悬赏对话框"),
]
y = 1.25
t(s, 0.5, y, 2.0, 0.3, [("成员", 14, True, MUTED)])
t(s, 2.3, y, 1.9, 0.3, [("角色", 14, True, MUTED)])
t(s, 4.3, y, 3.7, 0.3, [("负责范围", 14, True, MUTED)])
t(s, 8.2, y, 4.6, 0.3, [("代表性 PR", 14, True, MUTED)])
for i, (name, role, scope, prs_) in enumerate(rows):
    yy = 1.65 + i * 1.02
    if i % 2 == 0:
        rect(s, 0.5, yy - 0.08, 12.33, 0.95, fill=LIGHT)
    t(s, 0.5, yy, 2.0, 0.35, [(name, 18, True, INK)])
    t(s, 2.3, yy, 1.95, 0.6, [(role, 13.5, False, ACCENT)])
    t(s, 4.3, yy, 3.7, 0.6, [(scope, 13, False, INK)])
    t(s, 8.2, yy, 4.6, 0.6, [(prs_, 12.5, False, MUTED)])
note(s, "0.5 分钟。每人一句「负责哪个上下文 + 一个 PR 号」，不要逐个念 PR。")


# ── 4 敏捷过程回顾 ──────────────────────────────────
s = slide("敏捷过程回顾", 4, "1 min")
header(s, 4, "敏捷过程回顾", "5 个 Sprint、134 点交付、速度从 43 收敛到 31")
data = [
    ("S0", "10-19 ~ 10-22", "13", "5", "仓库、CI、上下文映射"),
    ("S1", "10-21 ~ 11-05", "43", "43", "问答闭环：发布/回答/投票/采纳"),
    ("S2", "11-06 ~ 11-19", "42", "42", "声誉、悬赏、徽章、排行榜"),
    ("S3", "11-20 ~ 12-03", "31", "31", "搜索、通知、管理页、质量门禁"),
    ("S4", "12-04 ~ 12-16", "13", "13", "SSE、部署验收、答辩材料"),
]
t(s, 0.5, 1.22, 1.3, 0.3, [("Sprint", 12, True, MUTED)])
t(s, 1.7, 1.22, 2.0, 0.3, [("起止", 12, True, MUTED)])
t(s, 3.8, 1.22, 1.1, 0.3, [("计划", 12, True, MUTED)])
t(s, 5.0, 1.22, 1.1, 0.3, [("完成", 12, True, MUTED)])
t(s, 6.2, 1.22, 6.5, 0.3, [("Sprint 目标", 12, True, MUTED)])
for i, (sp, span, plan, done, goal) in enumerate(data):
    yy = 1.58 + i * 0.72
    if i % 2 == 0:
        rect(s, 0.5, yy - 0.06, 12.33, 0.66, fill=LIGHT)
    t(s, 0.5, yy, 1.3, 0.35, [(sp, 16, True, ACCENT)])
    t(s, 1.7, yy, 2.1, 0.35, [(span, 13, False, INK)])
    t(s, 3.8, yy, 1.1, 0.35, [(plan, 14, False, MUTED)])
    t(s, 5.0, yy, 1.1, 0.35, [(done, 14, True, GREEN)])
    t(s, 6.2, yy, 6.6, 0.35, [(goal, 13, False, INK)])

cd = CategoryChartData()
cd.categories = ["10-21", "10-22", "10-23", "10-26", "10-27", "10-28", "10-29", "10-30", "11-02", "11-03", "11-04", "11-05"]
cd.add_series("剩余故事点", (43, 19, 19, 19, 19, 19, 19, 19, 11, 11, 11, 0))
gf = s.shapes.add_chart(XL_CHART_TYPE.LINE, Inches(0.5), Inches(5.25), Inches(6.1), Inches(1.65), cd)
ch = gf.chart
ch.has_legend = False
ch.has_title = True
ch.chart_title.text_frame.text = "S1 燃尽（43 → 0，唯一有逐日数据）"
ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(12)
ch.chart_title.text_frame.paragraphs[0].runs[0].font.name = FONT
for ax in (ch.category_axis, ch.value_axis):
    ax.tick_labels.font.size = Pt(9)
    ax.tick_labels.font.name = FONT

rect(s, 6.85, 5.25, 5.98, 1.65, fill=WHITE, line=LINE)
t(s, 7.1, 5.4, 5.5, 1.35, [
    ("速度：43 → 42 → 31 → 13", 15, True, INK, 0),
    ("S3 主动把承诺从 42 降到 31，留 25% 缓冲做 e2e 联调", 12.5, False, MUTED, 5),
    ("S2–S4 燃尽只记了首日值，逐日采集不完整 —— 已列为回顾待改进项", 12.5, False, ACCENT2, 5),
])
note(s, "1 分钟。重点讲「S3 主动降承诺」这个取舍，以及燃尽数据采集不完整这个真实短板。")


# ── 5 需求 ──────────────────────────────────────────
s = slide("需求", 5, "0.5 min")
header(s, 5, "需求", "48 条用户故事，按四个上下文组织；一条故事看验收标准")
cols = [("Identity", "注册登录、个人资料、角色与禁用"),
        ("Q&A", "提问、回答、评论、投票、采纳、标签"),
        ("Reputation", "声望账本、徽章、悬赏、排行榜"),
        ("Discovery", "搜索、投影、通知、SSE 推送")]
for i, (name, items) in enumerate(cols):
    x = 0.5 + i * 3.12
    rect(s, x, 1.22, 2.92, 1.55, fill=LIGHT)
    t(s, x + 0.2, 1.34, 2.55, 0.32, [(name, 17, True, ACCENT)])
    t(s, x + 0.2, 1.7, 2.55, 0.95, [(items, 12.5, False, INK)])

rect(s, 0.5, 3.0, 12.33, 3.55, fill=WHITE, line=LINE)
t(s, 0.8, 3.15, 11.8, 0.35, [("一条核心故事与它的验收标准（Given-When-Then）", 16, True, INK)])
t(s, 0.8, 3.6, 11.7, 0.4, [("PB-10　作为提问者或课程管理者，我想采纳一个最佳答案，以便标记问题已解决（Must / 5 点 / S1）", 15, True, ACCENT2)])
t(s, 0.8, 4.1, 11.7, 2.2, [
    ("Given　我是该问题的提问者，且该问题尚未采纳任何回答", 16, False, INK, 0),
    ("When 　我点击某个回答的「采纳」", 16, False, INK, 10),
    ("Then 　该回答标记为已采纳并置顶；回答者声望 +15；若该问题有进行中的悬赏，悬赏一并结算给回答者；", 16, False, INK, 10),
    ("　　 　采纳者与回答者不相同时才加分（自问自答不加分），且同一问题只能采纳一次（重复采纳返回 409）", 16, False, INK, 4),
])
t(s, 0.8, 6.15, 11.7, 0.35, [("对应实现：QaCommandService · ReputationLedger · 集成测试 IT-ANS-01/02　｜　详见 D3 追踪矩阵", 12.5, False, MUTED)])
note(s, "0.5 分钟。不念故事地图，只讲这一条，让评委看到「需求→验收标准→测试」是打通的。")


# ── 6 架构设计 ──────────────────────────────────────
s = slide("架构设计", 6, "1 min")
header(s, 6, "架构设计", "模块化单体 + 四上下文 + 共享内核；边界由 ArchUnit 强制")
ctx = [("Identity", "凭证 · 用户 · 角色", 0.5),
       ("Q&A", "问题 · 回答 · 投票", 3.66),
       ("Reputation", "账本 · 徽章 · 悬赏", 6.82),
       ("Discovery", "搜索 · 通知 · 投影", 9.98)]
for name, sub, x in ctx:
    rect(s, x, 1.25, 2.85, 1.15, fill=WHITE, line=ACCENT)
    t(s, x + 0.2, 1.38, 2.45, 0.34, [(name, 16, True, ACCENT)])
    t(s, x + 0.2, 1.76, 2.45, 0.55, [(sub, 12, False, MUTED)])
rect(s, 0.5, 2.62, 12.33, 0.62, fill=LIGHT)
t(s, 0.7, 2.74, 12.5, 0.4, [("共享内核 co-shared-kernel：领域事件 · 出站事件契约 · 通用值对象（不依赖任何上下文）", 13, False, INK)])
rect(s, 0.5, 3.4, 12.33, 0.55, fill=INK)
t(s, 0.7, 3.5, 12.5, 0.36, [("Spring Boot 单部署单元（bootstrap）· 27 个 Maven 模块 · 上下文之间只经 *-api 或集成事件", 13, True, WHITE)])

t(s, 0.5, 4.15, 6.1, 0.32, [("技术选型与理由", 15, True, ACCENT)])
t(s, 0.5, 4.55, 6.2, 2.25, [
    ("Java 21 + Spring Boot 3.4 · 团队已熟悉、JDK 21 虚拟线程", 13, False, INK, 0),
    ("MySQL 8 + ngram · 内置中文检索，不引入 ES（ADR-005）", 13, False, INK, 7),
    ("Redis · 会话共享与读缓存（ADR-003 / ADR-011）", 13, False, INK, 7),
    ("React 18 + Vite · 构建快、与后端契约分离", 13, False, INK, 7),
])
t(s, 7.0, 4.15, 5.8, 0.32, [("在初始版本之上扩展了什么", 15, True, ACCENT)])
t(s, 7.0, 4.55, 5.85, 2.25, [
    ("复用：User 实体、注册登录接口、会话与鉴权链路", 13, False, INK, 0),
    ("扩展：Role 增加 TEACHER/TA、新增 verified 与禁用状态", 13, False, INK, 7),
    ("新增：Q&A / Reputation / Discovery 三个上下文", 13, False, INK, 7),
    ("回归：原注册登录用例 100% 保留，DisableUserSessionRevocationIT 覆盖禁用下线", 13, False, INK, 7),
])
note(s, "1 分钟。讲依赖方向（只能由外向内）和「初始版本的登录链路一行没改、只在外面加」。")


# ── 7 关键设计 ──────────────────────────────────────
s = slide("关键设计", 7, "1 min")
header(s, 7, "关键设计", "采纳一条答案背后发生了什么：一次本地事务 + 三条跨上下文事件")
steps = [("采纳命令", "QaCommandService.accept\n校验提问者、未采纳", ACCENT),
         ("本地事务", "question 标记已采纳\noutbox 写入 3 条事件", INK),
         ("中继投递", "OutboxRelay\nSKIP LOCKED 按序投递", INK),
         ("三个消费方", "账本 +15 · 徽章判定\n通知提问者与回答者", ACCENT2)]
for i, (title_, body, color) in enumerate(steps):
    x = 0.5 + i * 3.15
    rect(s, x, 1.2, 2.9, 1.5, fill=WHITE, line=color)
    t(s, x + 0.2, 1.32, 2.5, 0.32, [(title_, 16, True, color)])
    t(s, x + 0.2, 1.72, 2.55, 0.9, [(body, 12, False, MUTED)])
    if i < 3:
        t(s, x + 2.92, 1.75, 0.35, 0.4, [("→", 18, True, LINE)])

t(s, 0.5, 2.95, 6.2, 0.32, [("领域模型要点", 15, True, ACCENT)])
t(s, 0.5, 3.35, 6.3, 3.2, [
    ("Question / Answer 是聚合根，状态迁移只能走领域方法（accept、endorse）", 13, False, INK, 0),
    ("声望不存「总分」以外的余额，一律由账本流水推算（可对账）", 13, False, INK, 8),
    ("悬赏是独立的聚合：冻结 → 结算 / 退款，走状态机", 13, False, INK, 8),
    ("软删除用 deleted_at，删除后错误码统一 QA-4xx（ADR-006 / ADR-010）", 13, False, INK, 8),
])
rect(s, 7.1, 2.95, 5.73, 3.6, fill=LIGHT)
t(s, 7.35, 3.1, 5.2, 0.32, [("数据库与接口约定", 15, True, ACCENT)])
t(s, 7.35, 3.5, 5.25, 2.9, [
    ("表名前缀分离上下文：id_ / qa_ / rep_ / dis_", 13, False, INK, 0),
    ("唯一键即幂等键：账本 (event_id,user_id,reason)", 13, False, INK, 8),
    ("统一响应 {code,message,data} + 11 类错误码段", 13, False, INK, 8),
    ("Swagger 文档：/swagger-ui/index.html", 13, False, INK, 8),
    ("索引：问题列表按 (course_id, created_at) 覆盖查询", 13, False, INK, 8),
])
note(s, "1 分钟。讲清「一次点击 → 一次本地事务 → 三条事件」，这是全项目最关键的一条链路。")


# ── 8 技术难点 ──────────────────────────────────────
s = slide("技术难点", 8, "1 min")
header(s, 8, "技术难点", "两个真问题：跨上下文一致性、中文检索")
rect(s, 0.5, 1.2, 6.05, 2.55, fill=WHITE, line=LINE)
t(s, 0.75, 1.32, 5.5, 0.32, [("难点一　跨上下文不改状态：最终一致怎么保证", 15, True, INK)])
t(s, 0.75, 1.72, 5.55, 1.9, [
    ("问题：采纳要同时改问答、账本、通知三个上下文，任一失败就出现「已采纳但没加分」", 12.5, False, MUTED, 0),
    ("备选：① 分布式事务（Seata/2PC）② 直接同步调用 ③ outbox + 幂等消费", 12.5, False, MUTED, 7),
    ("取舍：选 ③。5 人 8 周，2PC 的运维成本 > 收益；同步调用会把三个上下文耦合成一个事务", 12.5, False, INK, 7),
    ("效果：重放测试覆盖重复投递；死信进 Grafana 面板；每日对账检测账本与余额偏差", 12.5, True, GREEN, 7),
])
rect(s, 6.8, 1.2, 6.03, 2.55, fill=WHITE, line=LINE)
t(s, 7.05, 1.32, 5.5, 0.32, [("难点二　中文全文检索：为什么不用 ES", 15, True, INK)])
t(s, 7.05, 1.72, 5.55, 1.9, [
    ("问题：MySQL 默认分词对中文无效，「跳表」搜不到「跳表 vs 红黑树」", 12.5, False, MUTED, 0),
    ("备选：① Elasticsearch ② MySQL ngram 全文索引 ③ LIKE 模糊匹配", 12.5, False, MUTED, 7),
    ("取舍：选 ②。ES 要多一个组件与同步链路；LIKE 无法走索引且不支持相关度排序", 12.5, False, INK, 7),
    ("效果：单字关键词直接拒绝（422 DIS-1001），避免全表扫描；读路径 4,371 RPS 仍达标", 12.5, True, GREEN, 7),
])
rect(s, 0.5, 3.95, 12.33, 2.55, fill=LIGHT)
t(s, 0.75, 4.1, 11.8, 0.32, [("第三个「难点」其实是自找的：架构约束如何真的被执行", 15, True, ACCENT2)])
t(s, 0.75, 4.5, 11.85, 1.9, [
    ("发现：ArchitectureTest 里有 8 个 @ArchTest，但 7 条写成 static final ArchRule 字段，在当前 archunit-junit5 + surefire 组合下不会被注册成测试 —— 实测 Tests run: 1", 13, False, INK, 0),
    ("验证：把表名前缀从 dis_ 改成 bad_，修复前仍然 BUILD SUCCESS；修复后立即 FAIL", 13, False, INK, 8),
    ("处理：#189 改成方法式，8/8 全部执行；结论：架构约束要有破坏性验证，否则只是文档", 13, True, GREEN, 8),
])
note(s, "1 分钟。两个难点各 20 秒，第三个（ArchUnit 自查）多讲一点 —— 这是最能体现工程素养的一条。")


# ── 9 测试 ──────────────────────────────────────────
s = slide("测试", 9, "1 min")
header(s, 9, "测试", "三层测试金字塔 + 覆盖率门禁 + CI 四道关")
tests = [("单元测试", "525", "JUnit 5 + AssertJ + Mockito", "领域规则、应用编排、前端组件"),
         ("集成测试", "2 类", "Testcontainers（MySQL 8 + Redis 7）", "登录取会话、禁用账号会话清理"),
         ("端到端测试", "6", "CampusOverflowFlowIT（真实容器 + HTTP）", "注册→提问→回答→采纳→通知"),
         ("覆盖率", "94.5%", "JaCoCo，领域层行覆盖率", "门禁 0.75，haltOnFailure")]
for i, (name, num, tool, scope) in enumerate(tests):
    x = 0.5 + i * 3.12
    rect(s, x, 1.2, 2.92, 1.95, fill=LIGHT)
    t(s, x + 0.2, 1.33, 2.55, 0.3, [(name, 14, True, MUTED)])
    t(s, x + 0.2, 1.65, 2.55, 0.6, [(num, 30, True, ACCENT)])
    t(s, x + 0.2, 2.28, 2.6, 0.5, [(tool, 10.5, False, MUTED)])
    t(s, x + 0.2, 2.72, 2.6, 0.45, [(scope, 10.5, False, INK)])

t(s, 0.5, 3.35, 6.0, 0.32, [("CI 四道门禁（红灯不合）", 15, True, ACCENT)])
t(s, 0.5, 3.75, 6.1, 2.2, [
    ("变更范围 · 纯文档 PR 跳过构建", 14, False, INK, 0),
    ("后端构建与验证 · 单测 + 覆盖率 + ArchUnit 8 条", 14, False, INK, 8),
    ("前端构建 · typecheck + vite build", 14, False, INK, 8),
    ("端到端测试 · Testcontainers 起真实 MySQL/Redis", 14, False, INK, 8),
    ("另有全栈部署与登录闭环：compose 起全套 + 8 条断言", 14, False, INK, 8),
])
rect(s, 6.8, 3.35, 6.03, 2.6, fill=WHITE, line=LINE)
t(s, 7.05, 3.47, 5.5, 0.32, [("现场会打开 Actions 看一眼", 14, True, INK)])
t(s, 7.05, 3.85, 5.55, 2.0, [
    ("main 最近一次全量运行：变更范围 / 后端 / 前端 / 端到端 四段 success", 12.5, False, MUTED, 0),
    ("现场打开 Actions 查看同一页；纯文档 PR 的前端 job 显示 skipped 属正常裁剪", 12.5, False, MUTED, 8),
    ("详细用例与覆盖率见 D4 测试报告与 D4-coverage/", 12.5, True, ACCENT, 8),
])
note(s, "1 分钟。数字念三个：525 单测、94.5% 覆盖率、0.75 门禁。CI 只讲「红灯不合」，不逐个 job 念。")


# ── 10 Git 协作 ─────────────────────────────────────
s = slide("Git 协作", 10, "0.5 min")
header(s, 10, "Git 协作", "截至 2026-12-10 冻结时点 · 前三格按 main、第四格按 v1.0-final")
stats = [("302", "提交（main 可达）"), ("111", "PR 合入 develop"), ("25", "PR 合入 main"), ("26,515", "行新增（排除初始导入）")]
for i, (num, label) in enumerate(stats):
    x = 0.5 + i * 3.12
    rect(s, x, 1.2, 2.92, 1.1, fill=LIGHT)
    t(s, x + 0.2, 1.3, 2.55, 0.55, [(num, 26, True, ACCENT)])
    t(s, x + 0.2, 1.86, 2.62, 0.44, [(label, 11, False, MUTED)])

t(s, 0.5, 2.42, 12.4, 0.34, [("口径：前三格按 main（提交数含 10-22 的初始导入 a0cacc5，12,194 行 / 305 文件），第四格按 v1.0-final 标签且已排除该导入", 10.5, False, ACCENT2)])

t(s, 0.5, 2.8, 6.2, 0.32, [("分支与评审规则", 15, True, ACCENT)])
t(s, 0.5, 3.2, 6.3, 3.1, [
    ("main + develop 双主干 + 短生命周期 feature/docs 分支，发布走 release/*", 12.5, False, INK, 0),
    ("main 保护：2 个 Approve + 必需检查 + CODEOWNERS + 禁止绕过", 13, False, INK, 8),
    ("develop 保护：1 个 Approve + 3 个必需检查", 13, False, INK, 8),
    ("Conventional Commits，提交关联 Issue 编号", 13, False, INK, 8),
    ("发布走冻结分支 release/*，避免审批被反复撤销", 13, False, INK, 8),
])
rect(s, 6.9, 2.8, 5.93, 3.5, fill=WHITE, line=LINE)
t(s, 7.15, 2.92, 5.4, 0.32, [("三次有实质修改的评审（不是 LGTM）", 14, True, INK)])
t(s, 7.15, 3.3, 5.45, 2.9, [
    ("① PR 描述称「纯文档同步」却带了 11 个代码文件 → 打回重写描述", 12, False, INK, 0),
    ("② nginx 重复 proxy_read_timeout 导致容器起不来 → 部署冒烟变红，改为独立 location", 12, False, INK, 10),
    ("③ 架构测试 8 条只有 1 条真在跑 → 自查发现，改成方法式后 8/8 执行", 12, False, INK, 10),
    ("共同的点：三次都是自己人挑自己的错，不是等老师发现。", 12, True, ACCENT2, 12),
])
note(s, "0.5 分钟。重点讲三个被打回的案例，流程一句带过。")


# ── 11 现场演示 ─────────────────────────────────────
s = slide("现场演示", 11, "6 min")
header(s, 11, "现场演示", "切换到真实系统：6 分钟，按一条故事线走完")
steps = [("1", "学生 A 登录", "0:30", "会话 + 课程列表"),
         ("2", "发布带标签的问题", "1:00", "长度规则、代码块渲染、XSS 不执行"),
         ("3", "教师认证 + 发起悬赏", "1:00", "认证徽章、悬赏冻结"),
         ("4", "学生 B 回答，学生 A 采纳", "1:00", "答案置顶、声望 +15、悬赏结算"),
         ("5", "学生 B 尝试编辑 A 的问题", "0:45", "越权被拒（403）"),
         ("6", "搜索 + 通知 + 现场跑 e2e", "1:45", "ngram 命中、未读数、Tests run")]
for i, (n, act, dur, expect) in enumerate(steps):
    x = 0.5 + (i % 2) * 6.2
    y = 1.25 + (i // 2) * 1.55
    rect(s, x, y, 5.95, 1.35, fill=WHITE, line=LINE)
    t(s, x + 0.2, y + 0.12, 0.5, 0.45, [(n, 22, True, ACCENT)])
    t(s, x + 0.75, y + 0.12, 4.2, 0.35, [(act, 15, True, INK)])
    t(s, x + 0.75, y + 0.5, 4.9, 0.32, [("观众应看到：" + expect, 12, False, MUTED)])
    t(s, x + 5.2, y + 0.12, 0.65, 0.3, [(dur, 12, False, ACCENT2)])

rect(s, 0.5, 6.05, 12.33, 0.78, fill=LIGHT)
t(s, 0.75, 6.17, 11.9, 0.55, [("演示前 15 分钟：v1.0-final 从空库 docker compose up -d → 种子 20 问题 / 15 标签 / 3 类账号 → 三个账号各登录一次 → 关闭通知与无关标签页 → 备用录屏就位", 12.5, False, INK)])
note(s, "6 分钟。每步只说三件事：对应哪个用户故事、谁实现的、哪个测试保证。故障 2 分钟不恢复就切录屏。")


# ── 12 质量与遗留 ───────────────────────────────────
s = slide("质量与遗留问题", 12, "0.5 min")
header(s, 12, "质量与遗留问题", "已知的边界，主动说")
rect(s, 0.5, 1.2, 6.05, 4.0, fill=WHITE, line=LINE)
t(s, 0.75, 1.32, 5.5, 0.32, [("已达成", 15, True, GREEN)])
t(s, 0.75, 1.72, 5.55, 3.3, [
    ("必做 8 项全部完成", 14, False, INK, 0),
    ("单元测试 525 例 0 失败，覆盖率 94.5%", 14, False, INK, 9),
    ("部署验收 8 条断言，两套环境各 8/8", 14, False, INK, 9),
    ("读 4,371 RPS / p95 3.9 ms；写 157 RPS", 14, False, INK, 9),
    ("CI 四道门禁，红灯不合", 14, False, INK, 9),
])
rect(s, 6.8, 1.2, 6.03, 4.0, fill=WHITE, line=LINE)
t(s, 7.05, 1.32, 5.5, 0.32, [("已知局限（不遮掩）", 15, True, ACCENT2)])
t(s, 7.05, 1.72, 5.55, 3.3, [
    ("压测为单机单账号：读 4,371 RPS 是理论上界", 13, False, INK, 0),
    ("写路径 ~160 RPS，未做分库或异步化", 13, False, INK, 9),
    ("MySQL 与应用同机部署，未评估跨机延迟", 13, False, INK, 9),
    ("SSE 通道已实现，生产镜像需重建才生效", 13, False, INK, 9),
    ("燃尽图 S2–S4 逐日数据不完整", 13, False, INK, 9),
])
rect(s, 0.5, 5.4, 12.33, 1.4, fill=LIGHT)
t(s, 0.75, 5.52, 11.9, 0.32, [("未完成的用户故事", 14, True, ACCENT2)])
t(s, 0.75, 5.88, 11.9, 0.8, [
    ("PB-42 前端体验优化（分页/骨架屏/错误重试/Markdown 实时预览，Should 3 点）—— 未开始，已从本期承诺中移除并记入 Backlog；PB-48 明确为 Won't，本期不做。", 12.5, False, INK),
])
note(s, "0.5 分钟。这一页要讲慢一点，主动说局限比被问出来强。")


# ── 13 回顾与反思 ───────────────────────────────────
s = slide("回顾与反思", 13, "0.5 min")
header(s, 13, "回顾与反思", "做得好、待改进、若重来会改变的一项决策")
rect(s, 0.5, 1.2, 6.05, 2.5, fill=WHITE, line=LINE)
t(s, 0.75, 1.32, 5.4, 0.32, [("做得好的三条", 15, True, GREEN)])
t(s, 0.75, 1.72, 5.5, 1.85, [
    ("① 领域规则全在聚合与值对象里，应用层只做编排", 13, False, INK, 0),
    ("② 事件链路有幂等、死信、对账三层保障，可复现", 13, False, INK, 9),
    ("③ 质量门禁从「能跑」逐步收紧到「红灯不合」", 13, False, INK, 9),
])
rect(s, 6.8, 1.2, 6.03, 2.5, fill=WHITE, line=LINE)
t(s, 7.05, 1.32, 5.4, 0.32, [("待改进两条", 15, True, ACCENT2)])
t(s, 7.05, 1.72, 5.5, 1.85, [
    ("① 个人贡献口径失真：提交数含初始导入（12,194 行 / 305 文件），且同一人多身份", 12.5, False, INK, 0),
    ("② 过程数据采集不稳：燃尽图只 S1 有逐日值", 12.5, False, INK, 9),
    ("　 已处理：按 `v1.0-final` 排除初始导入重算（D5 §4.1）→ 最高 29.3%、最低 9.4%，无人过半", 12, False, GREEN, 9),
])
rect(s, 0.5, 3.9, 12.33, 2.9, fill=LIGHT)
t(s, 0.75, 4.05, 11.8, 0.32, [("如果重来，会改变的一项决策", 15, True, ACCENT)])
t(s, 0.75, 4.45, 11.85, 2.2, [
    ("会把「e2e 进 CI」和「发布走冻结分支」这两件事放到 S1 而不是 S3。", 18, True, INK, 0),
    ("这次两条都是踩坑后才补的：前一条导致 S2 有 3 次集成回归靠人工发现；后一条让 develop→main 的同步反复撤销审批，一共返工 4 次（#165/#170/#180/#188）。", 13, False, MUTED, 10),
    ("教训：流水线与分支策略属于「一次性投入、持续收益」，越早做越省事，不该等到收尾阶段。", 13, False, INK, 10),
])
note(s, "0.5 分钟。诚实讲贡献不均与过程数据不足，然后给出「若重来」的那一项。")


# ── 14 致谢与问答 ───────────────────────────────────
s = slide("致谢与问答", 14)
bg = s.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
bg.fill.solid()
bg.fill.fore_color.rgb = INK
bg.line.fill.background()
bg.shadow.inherit = False
bar = s.shapes.add_shape(1, Inches(0), Inches(3.9), Inches(13.333), Inches(0.05))
bar.fill.solid()
bar.fill.fore_color.rgb = ACCENT
bar.line.fill.background()
bar.shadow.inherit = False
t(s, 0.85, 2.2, 11.6, 0.9, [("谢谢，欢迎提问", 44, True, WHITE)])
t(s, 0.85, 3.2, 11.6, 0.5, [("Q & A", 22, False, RGBColor(0x6A, 0x9B, 0xF0))])
t(s, 0.85, 4.35, 11.6, 1.7, [
    ("仓库　github.com/hbuas-se-2026fall/cs2412-team01-campus-overflow　（标签 v1.0-final）", 13, False, RGBColor(0xBF, 0xCA, 0xD8), 0),
    ("材料　docs/defense/：D1 演示文稿 · D2 总结报告 · D3 过程证据 · D4 测试报告 · D5 协作报告 · D6 演示脚本 · D8 个人声明", 13, False, RGBColor(0xBF, 0xCA, 0xD8), 10),
    ("团队　cs2412-team01　｜　韦国超 · 冯先顺 · 陈阳 · 宾艺涵 · 张博", 13, False, RGBColor(0xBF, 0xCA, 0xD8), 10),
])
note(s, "致谢不计时。留 3 分钟团队问答 + 每人 1 分钟个人抽问。")

for path in (OUT_DEFENSE, OUT_FINAL):
    path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(path))

print("已生成:")
print("  ", OUT_DEFENSE)
print("  ", OUT_FINAL)
print("页数:", len(prs.slides))
print()
print("页 / 标题 / 讲解时长:")
for num, title, dur in DECK:
    print("  %2d  %-14s %s" % (num, title, dur))
