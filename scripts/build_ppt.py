#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按 docs/final/ppt-outline.md 生成 12 页答辩 PPT（16:9）。"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pathlib import Path
import os

# 从脚本位置推导仓库根，clone 到任何路径都能跑（不要写死绝对路径）
ROOT = Path(__file__).resolve().parents[1]
SHOT = ROOT / "docs" / "final" / "screenshots"
OUT = ROOT / "docs" / "final" / "campus-overflow.pptx"
BASE = str(ROOT)

INK = RGBColor(0x1F, 0x24, 0x2B)
MUTED = RGBColor(0x6B, 0x72, 0x7B)
ACCENT = RGBColor(0x1F, 0x6F, 0xEB)
ACCENT2 = RGBColor(0xE8, 0x6C, 0x00)
LIGHT = RGBColor(0xF3, 0xF5, 0xF8)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LINE = RGBColor(0xD8, 0xDD, 0xE3)

FONT = "Microsoft YaHei"
W, H = Inches(13.333), Inches(7.5)

prs = Presentation()
prs.slide_width, prs.slide_height = W, H
BLANK = prs.slide_layouts[6]


def slide():
    return prs.slides.add_slide(BLANK)


def box(s, x, y, w, h, fill=None, line=None, radius=False):
    from pptx.enum.shapes import MSO_SHAPE
    shape = s.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        shape.fill.background()
    else:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(1)
    shape.shadow.inherit = False
    return shape


def text(s, x, y, w, h, blocks, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    """blocks: [(文字, 字号, 粗体, 颜色, 段前距pt)]"""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    for i, (txt, size, bold, color, space) in enumerate(blocks):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if space:
            p.space_before = Pt(space)
        r = p.add_run()
        r.text = txt
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
        r.font.name = FONT
    return tb


def header(s, num, title, sub=""):
    box(s, 0, 0, 13.333, 1.02, fill=INK)
    text(s, 0.55, 0.22, 0.9, 0.5, [(f"{num:02d}", 26, True, RGBColor(0x6A, 0x9B, 0xF0), 0)])
    text(s, 1.25, 0.2, 9.5, 0.62, [(title, 27, True, WHITE, 0)])
    if sub:
        text(s, 1.28, 0.68, 10.5, 0.34, [(sub, 12, False, RGBColor(0xB8, 0xC2, 0xD0), 0)])


def footer(s, page, total=12):
    text(s, 0.55, 7.0, 6.5, 0.3,
         [("CampusOverflow · cs2412-team01 · 2026-12-10", 10, False, MUTED, 0)])
    text(s, 12.0, 7.0, 0.8, 0.3, [(f"{page} / {total}", 10, False, MUTED, 0)], align=PP_ALIGN.RIGHT)


def bullets(s, x, y, w, items, size=15, gap=10, bullet="·", color=INK):
    blocks = []
    for i, it in enumerate(items):
        lead, rest = it if isinstance(it, tuple) else (None, it)
        txt = (f"{bullet} {lead}　{rest}" if lead else f"{bullet} {rest}")
        blocks.append((txt, size, False, color, 0 if i == 0 else gap))
    return text(s, x, y, w, 4.5, blocks)


def note(s, txt):
    s.notes_slide.notes_text_frame.text = txt


# ── 1 封面 ──────────────────────────────────────────────
s = slide()
box(s, 0, 0, 13.333, 7.5, fill=INK)
box(s, 0, 4.62, 13.333, 0.045, fill=ACCENT)
text(s, 0.9, 1.35, 11.5, 0.5, [("软件工程课程贯穿项目 · 汇报演示", 15, False, RGBColor(0x9F, 0xB0, 0xC6), 0)])
text(s, 0.9, 1.95, 11.5, 1.1, [("CampusOverflow", 58, True, WHITE, 0)])
text(s, 0.9, 3.05, 11.5, 0.6, [("校园问答平台", 30, True, RGBColor(0x6A, 0x9B, 0xF0), 0)])
text(s, 0.9, 3.85, 11.2, 0.55,
     [("面向课程场景的问答与声誉系统 —— 让一个班的提问、回答与经验沉淀在一个地方", 16, False, RGBColor(0xC5, 0xCF, 0xDD), 0)])
text(s, 0.9, 5.0, 5.4, 1.5, [
    ("团队（5 人）", 13, True, RGBColor(0x8F, 0xA3, 0xBC), 0),
    ("韦国超　产品负责人 PO", 14, False, WHITE, 10),
    ("冯先顺　Scrum Master / 质量", 14, False, WHITE, 4),
    ("陈阳　　架构 / 声誉与发现上下文", 14, False, WHITE, 4),
    ("宾艺涵　Q&A 上下文 / 集成测试", 14, False, WHITE, 4),
    ("张博　　前端 / 排行榜与通知", 14, False, WHITE, 4),
])
text(s, 7.4, 5.0, 5.0, 1.5, [
    ("版本与仓库", 13, True, RGBColor(0x8F, 0xA3, 0xBC), 0),
    ("v1.0.0　2026-12-10", 14, False, WHITE, 10),
    ("github.com/hbuas-se-2026fall/", 12, False, RGBColor(0xC5, 0xCF, 0xDD), 6),
    ("　　cs2412-team01-campus-overflow", 12, False, RGBColor(0xC5, 0xCF, 0xDD), 2),
])
note(s, "0.5 分钟。只讲一句定位：面向课程场景的问答与声誉系统，解决课程群消息淹没的问题。团队分工一句话带过。")

# ── 2 问题与目标 ────────────────────────────────────────
s = slide()
header(s, 2, "问题与目标", "三个真实痛点 → 四个 Sprint 的增量交付")
pains = [
    ("信息淹没", "课程群里一个问题被刷过去，\n答案散在几百条消息里"),
    ("答案不可信", "谁说的都算数，\n没有一个「被认可」的信号"),
    ("教师经验流失", "老师答过一次的问题，\n下一届学生还在问"),
]
for i, (t, d) in enumerate(pains):
    x = 0.6 + i * 4.1
    box(s, x, 1.45, 3.8, 2.15, fill=LIGHT, radius=True)
    box(s, x, 1.45, 0.09, 2.15, fill=ACCENT)
    text(s, x + 0.35, 1.68, 3.2, 0.4, [(t, 19, True, INK, 0)])
    text(s, x + 0.35, 2.18, 3.25, 1.2, [(d, 13, False, MUTED, 0)])

text(s, 0.6, 3.95, 6.0, 0.4, [("Sprint 演进（每个 Sprint 一个可运行增量）", 15, True, INK, 0)])
steps = [("S0", "仓库 / CI / 环境"), ("S1", "问答闭环"), ("S2", "声誉与悬赏"), ("S3", "搜索与通知"), ("S4", "稳定化与发布")]
for i, (k, v) in enumerate(steps):
    x = 0.6 + i * 2.5
    box(s, x, 4.45, 2.2, 0.85, fill=WHITE, line=LINE, radius=True)
    text(s, x + 0.18, 4.56, 0.8, 0.3, [(k, 15, True, ACCENT, 0)])
    text(s, x + 0.18, 4.86, 1.9, 0.35, [(v, 11, False, MUTED, 0)])
    if i < 4:
        text(s, x + 2.22, 4.68, 0.3, 0.4, [("→", 15, True, LINE, 0)])
note(s, "1 分钟。三个痛点各一句，然后用里程碑说明「每两周都有能跑的东西」，不是最后一次性交付。")

# ── 3 产品全貌 ──────────────────────────────────────────
s = slide()
header(s, 3, "产品全貌", "从左到右讲一遍用户旅程，不逐功能念")
img = SHOT / "01-list.png"
if img.exists():
    pic = s.shapes.add_picture(str(img), Inches(0.6), Inches(1.35), width=Inches(7.3))
    box(s, 0.6, 1.35, 7.3, pic.height / 914400, line=LINE)
else:
    box(s, 0.6, 1.35, 7.3, 5.2, fill=LIGHT, radius=True)
    text(s, 2.6, 3.6, 3.5, 0.4, [("（首页截图 01-list.png）", 13, False, MUTED, 0)])
text(s, 8.25, 1.4, 4.5, 0.4, [("功能地图", 15, True, INK, 0)])
feats = ["提问 / 回答 / 编辑与软删除", "投票：赞 +10、踩 −2、每日上限 200",
         "采纳：+15，每题一次，自问自答不加分", "标签与课程归属", "教师认证与课程管理",
         "悬赏：冻结 50 分 → 采纳时结算", "搜索：中文 ngram + 标签筛选", "通知与 @提及",
         "声誉账本、徽章、排行榜"]
blocks = [(f"· {f}", 12, False, INK, 0 if i == 0 else 7) for i, f in enumerate(feats)]
text(s, 8.25, 1.85, 4.4, 4.6, blocks)
note(s, "1.5 分钟。指着截图讲一个学生从进来到被采纳的路径，功能列表只挑 3 个讲（采纳、悬赏、搜索）。")

# ── 4 架构总览 ──────────────────────────────────────────
s = slide()
header(s, 4, "架构总览", "模块化单体 · 四个限界上下文 · 边界由 ArchUnit 声明")
arch = ROOT / "docs" / "final" / "architecture.png"
if arch.exists():
    s.shapes.add_picture(str(arch), Inches(0.6), Inches(1.5), width=Inches(8.0))
text(s, 9.0, 1.55, 3.9, 0.4, [("三个数字", 15, True, INK, 0)])
text(s, 9.0, 2.02, 3.95, 4.7, [
    ("27", 26, True, ACCENT, 0),
    ("个 Maven 模块，上下文 × 六边形分层", 11.5, False, MUTED, 2),
    ("8", 26, True, ACCENT, 12),
    ("条 ArchUnit 规则，每次 CI 以测试形式执行", 11.5, False, MUTED, 2),
    ("4", 26, True, ACCENT, 12),
    ("个限界上下文 + 共享内核，跨上下文只经 *-api 或集成事件", 11.5, False, MUTED, 2),
])
text(s, 0.6, 5.15, 12.1, 0.9, [
    ("边界不是靠自觉：#189 之前只有 1 条规则真的在跑（字段式 @ArchTest 未被注册），"
     "修好后 8 条全部执行，并用「把表名改成 bad_notification」做过破坏性验证。", 12, False, MUTED, 0)])
note(s, "2 分钟。重点讲依赖方向和 ArchUnit。主动说 #189 这个自查发现，比藏着更能说明工程素养。")

# ── 5 关键取舍 ──────────────────────────────────────────
s = slide()
header(s, 5, "一个关键取舍", "讲不选什么、为什么 —— 比讲选了什么更有说服力")
box(s, 0.6, 1.45, 5.9, 4.9, fill=LIGHT, radius=True)
text(s, 0.95, 1.7, 5.2, 0.4, [("ADR-002　事务性发件箱 vs 分布式事务", 16, True, INK, 0)])
text(s, 0.95, 2.2, 5.25, 3.9, [
    ("选了：outbox 表与业务同事务写入 → 中继投递 → 消费端幂等", 13, False, INK, 0),
    ("不选：Seata / 2PC", 13, True, ACCENT2, 12),
    ("理由：5 人 8 周，分布式事务的运维成本远超收益；"
     "课程规模下一致性可以做到「最终一致 + 可对账」", 12, False, MUTED, 6),
    ("代价：要自己保证幂等（账本唯一键、processed_event、通知唯一键）", 12, False, MUTED, 8),
])
box(s, 6.85, 1.45, 5.9, 2.3, fill=WHITE, line=LINE, radius=True)
text(s, 7.15, 1.65, 5.3, 0.35, [("ADR-001　模块化单体 vs 微服务", 15, True, INK, 0)])
text(s, 7.15, 2.08, 5.3, 1.5, [
    ("选了：单部署单元 + 物理分包 + *-api 隔离", 12, False, INK, 0),
    ("不选：一上来拆微服务", 12, True, ACCENT2, 8),
    ("理由：预留了拆分路径（Discovery 是第一候选），但现在不付运维成本", 12, False, MUTED, 6),
])
box(s, 6.85, 3.95, 5.9, 2.4, fill=WHITE, line=LINE, radius=True)
text(s, 7.15, 4.15, 5.3, 0.35, [("为什么只有这两组值得讲", 15, True, INK, 0)])
text(s, 7.15, 4.58, 5.3, 1.6, [
    ("仓库里 12 条 ADR，但真正有取舍张力的是这两组；"
     "其余（软删除、契约优先、字段加密）是实现约定，不是架构分岔口。", 12, False, MUTED, 0),
])
note(s, "1.5 分钟。只讲 ADR-002，ADR-001 一句话带过。如果被问「为什么不用微服务」，就翻到这一页。")

# ── 6 数据一致性 ────────────────────────────────────────
s = slide()
header(s, 6, "数据一致性", "跨上下文不做分布式事务：outbox + 幂等消费 + 对账")
flow = [("业务表 + outbox", "同一本地事务写入", ACCENT),
        ("OutboxRelay", "SKIP LOCKED 认领，按序投递", INK),
        ("进程内事件总线", "监听器各自独立事务", INK),
        ("投影 / 账本 / 通知", "消费端幂等", ACCENT2)]
for i, (t, d, c) in enumerate(flow):
    x = 0.6 + i * 3.15
    box(s, x, 1.55, 2.75, 1.25, fill=WHITE, line=c, radius=True)
    text(s, x + 0.2, 1.72, 2.35, 0.35, [(t, 14, True, c, 0)])
    text(s, x + 0.2, 2.12, 2.35, 0.55, [(d, 11, False, MUTED, 0)])
    if i < 3:
        text(s, x + 2.78, 1.95, 0.35, 0.4, [("→", 16, True, LINE, 0)])

text(s, 0.6, 3.15, 6.0, 0.35, [("三层幂等（缺一层就会重复记账）", 15, True, INK, 0)])
idem = [("① 账本唯一键", "rep_ledger (event_id, user_id, reason)"),
        ("② 消费位点", "processed_event(event_id, consumer)"),
        ("③ 通知去重", "notification (source_event_id, recipient)")]
for i, (t, d) in enumerate(idem):
    y = 3.65 + i * 0.75
    box(s, 0.6, y, 5.9, 0.62, fill=LIGHT, radius=True)
    text(s, 0.78, y + 0.13, 1.75, 0.35, [(t, 11.5, True, INK, 0)])
    text(s, 2.62, y + 0.15, 3.75, 0.35, [(d, 10, False, MUTED, 0)])

box(s, 6.7, 3.15, 6.05, 3.15, fill=WHITE, line=LINE, radius=True)
text(s, 7.0, 3.35, 5.5, 0.35, [("失败与兜底", 14, True, INK, 0)])
text(s, 7.0, 3.78, 5.45, 2.4, [
    ("· 任一监听器抛异常 → 本条失败、指数退避重试、停止本批（保序）", 12, False, INK, 0),
    ("· 超过 10 次 → 死信，Grafana 面板 co_outbox_dead_letters 报警", 12, False, INK, 7),
    ("· 每日对账：账户余额 vs 账本流水之和，不一致即告警（FF-8）", 12, False, INK, 7),
    ("· 重放安全：把 published_at 置空重投，声誉/徽章/悬赏不重复变化", 12, False, ACCENT2, 7),
])
note(s, "1.5 分钟。如果被问「Redis 挂了会怎样」，答案在 ADR-011：禁用接口会整体失败回滚（500），不会出现「已禁用但会话还活着」。")

# ── 7 质量保障 ──────────────────────────────────────────
s = slide()
header(s, 7, "质量保障", "CI 四道门禁，红灯不合")
jobs = [("变更范围", "纯文档 PR 跳过构建"), ("后端构建与验证", "单测 + 覆盖率 + ArchUnit"),
        ("端到端测试", "Testcontainers 起 MySQL/Redis"), ("前端构建", "typecheck + vite build")]
for i, (t, d) in enumerate(jobs):
    x = 0.6 + i * 3.15
    box(s, x, 1.4, 2.85, 1.05, fill=LIGHT, radius=True)
    text(s, x + 0.22, 1.56, 2.4, 0.35, [(t, 13, True, INK, 0)])
    text(s, x + 0.22, 1.95, 2.5, 0.4, [(d, 10.5, False, MUTED, 0)])
nums = [("462", "单元测试，0 失败"), ("6", "端到端用例（真实容器）"),
        ("94.5%", "领域层行覆盖率"), ("0.75", "覆盖率门禁，haltOnFailure")]
for i, (n, d) in enumerate(nums):
    x = 0.6 + i * 3.15
    text(s, x, 2.75, 2.85, 0.75, [(n, 34, True, ACCENT, 0)])
    text(s, x, 3.5, 2.85, 0.5, [(d, 12, False, MUTED, 0)])
box(s, 0.6, 4.2, 12.1, 2.0, fill=WHITE, line=LINE, radius=True)
text(s, 0.9, 4.4, 11.5, 0.35, [("演示时现场打开 Actions（一次全量运行，四段全绿）", 14, True, INK, 0)])
text(s, 0.9, 4.85, 11.5, 1.2, [
    ("main 的 run #320：变更范围 / 后端构建与验证 / 前端构建 / 端到端测试 四段 success。", 12, False, MUTED, 0),
    ("注意区分：纯文档 PR 的三个构建 job 会显示 skipped —— 那不是失败，是变更范围裁剪。", 12, False, MUTED, 6),
])
note(s, "2 分钟。现场开 Actions。如果有人问覆盖率怎么来的，指 #186 那份报告（94.5%，582/616）。")

# ── 8 性能实测 ──────────────────────────────────────────
s = slide()
header(s, 8, "性能实测", "读有缓存、写没有 —— 这是刻意的")
rows = [("读路径（问题列表）", "4,371 RPS", "p95 3.9 ms", "开缓存"),
        ("读路径（关缓存对照）", "926 RPS", "p95 15.9 ms", "关缓存"),
        ("写路径（发帖）", "157 RPS", "p95 75 ms", "单机单账号"),
        ("缓存命中率", "99.99%", "—", "5 万次请求")]
for i, (k, v1, v2, tag) in enumerate(rows):
    y = 1.45 + i * 1.05
    box(s, 0.6, y, 12.1, 0.92, fill=LIGHT if i % 2 == 0 else WHITE, radius=True)
    text(s, 0.9, y + 0.26, 3.9, 0.4, [(k, 14, True, INK, 0)])
    text(s, 4.75, y + 0.24, 2.0, 0.45, [(v1, 17, True, ACCENT, 0)])
    text(s, 6.9, y + 0.28, 2.0, 0.4, [(v2, 13, False, INK, 0)])
    text(s, 9.1, y + 0.29, 3.3, 0.4, [(tag, 12, False, MUTED, 0)])
text(s, 0.6, 5.85, 12.1, 0.9, [
    ("为什么写路径不优化：写操作要保证 outbox 同事务、计数器原子更新，"
     "157 RPS 已是单机理论上界；课程规模（一个班几十人）远低于这个量级。", 12, False, MUTED, 0)])
note(s, "1.5 分钟。强调「关缓存对照组」是自己做的 A/B，不是拍脑袋说缓存有用。写路径主动说上限。")

# ── 9 部署与运维 ────────────────────────────────────────
s = slide()
header(s, 9, "部署与运维", "干净机器上照着 README 能跑起来")
left = [("一条命令", "docker compose up -d --build"), ("8 条验收断言", "两套环境各 8/8"),
        ("回滚演练", "deploy.sh rollback 保留上一版镜像"), ("监控", "Grafana：发件箱积压 / 死信 / 对账 / 延迟")]
for i, (t, d) in enumerate(left):
    y = 1.45 + i * 1.15
    box(s, 0.6, y, 6.4, 1.0, fill=WHITE, line=LINE, radius=True)
    text(s, 0.85, y + 0.14, 2.3, 0.35, [(t, 13, True, INK, 0)])
    text(s, 0.85, y + 0.55, 5.9, 0.35, [(d, 11, False, MUTED, 0)])
box(s, 7.35, 1.45, 5.4, 4.55, fill=INK, radius=True)
text(s, 7.65, 1.7, 4.8, 0.35, [("部署验证覆盖", 14, True, RGBColor(0x6A, 0x9B, 0xF0), 0)])
text(s, 7.65, 2.15, 4.85, 3.6, [
    ("① 健康检查 UP", 12, False, WHITE, 0), ("② 注册 / 登录 / 会话", 12, False, WHITE, 8),
    ("③ 发布问题 + 标签校验", 12, False, WHITE, 8), ("④ CSRF 缺失被拒", 12, False, WHITE, 8),
    ("⑤ 采纳后声誉异步变化", 12, False, WHITE, 8), ("⑥ 搜索命中", 12, False, WHITE, 8),
    ("⑦ 通知未读数", 12, False, WHITE, 8), ("⑧ 回滚后仍可登录", 12, False, WHITE, 8),
])
text(s, 0.6, 6.15, 12.1, 0.6, [("镜像：后端 447 MB / 前端 73.9 MB；生产编排不暴露 3306 / 6379，监控端口只绑 127.0.0.1", 11, False, MUTED, 0)])
note(s, "1.5 分钟。强调「验收脚本是可复现的 8 条断言」，不是截图说能跑。")

# ── 10 工程实践 ─────────────────────────────────────────
s = slide()
header(s, 10, "工程实践", "评审不是走过场")
text(s, 0.6, 1.4, 5.9, 0.35, [("流程", 15, True, INK, 0)])
text(s, 0.6, 1.85, 5.9, 3.4, [
    ("· feature 分支 → PR → 至少 1 名非作者 Approve", 12, False, INK, 0),
    ("· CODEOWNERS 按上下文指派第一评审人", 12, False, INK, 8),
    ("· 必需状态检查：后端 / 前端 / 端到端", 12, False, INK, 8),
    ("· 保护规则禁止绕过（含管理员）", 12, False, INK, 8),
    ("· Conventional Commits，关联 Issue", 12, False, INK, 8),
])
box(s, 6.85, 1.4, 5.9, 4.9, fill=LIGHT, radius=True)
text(s, 7.15, 1.65, 5.3, 0.35, [("被评审打回的三次（真实案例）", 14, True, INK, 0)])
text(s, 7.15, 2.1, 5.35, 3.9, [
    ("① 一份 PR 声称「纯文档同步」，实际带了 11 个代码文件 → 打回重写描述", 11.5, False, INK, 0),
    ("② nginx 重复 proxy_read_timeout 导致容器起不来 → 部署冒烟变红，改成独立 location", 11.5, False, INK, 10),
    ("③ 架构测试 8 条里只有 1 条真在跑 → 自查发现，改成方法式后 8/8 执行", 11.5, False, INK, 10),
    ("结论：三次都是「自己人挑自己的错」，不是等老师发现。", 12, True, ACCENT2, 14),
])
note(s, "1 分钟。这三个案例比讲流程有说服力，尤其第三个是自查发现的。")

# ── 11 数字化总结 ───────────────────────────────────────
s = slide()
header(s, 11, "数字化总结", "截至 2026-12-09 08:40（#197 合并后）")
stats = [("302", "提交（main 可达）"), ("113", "PR 合入 develop"),
         ("28", "PR 合入 main（全仓 141）"), ("462", "单元测试"),
         ("94.5%", "领域层覆盖率"), ("12", "架构决策记录 ADR"),
         ("5", "Sprint 迭代（S0–S4）"), ("48", "Product Backlog 条数")]
for i, (n, d) in enumerate(stats):
    col, row = i % 4, i // 4
    x, y = 0.6 + col * 3.15, 1.5 + row * 2.4
    box(s, x, y, 2.9, 2.05, fill=LIGHT, radius=True)
    text(s, x + 0.25, y + 0.35, 2.4, 0.85, [(n, 38, True, ACCENT, 0)])
    text(s, x + 0.25, y + 1.35, 2.45, 0.55, [(d, 11.5, False, MUTED, 0)])
note(s, "1 分钟。一页收口，不要逐个数念——挑「302 提交 / 462 测试 / 48 条 PBI / 12 个 ADR」四个说。")

# ── 12 回顾与展望 ───────────────────────────────────────
s = slide()
header(s, 12, "回顾与展望", "诚实，不吹")
text(s, 0.6, 1.4, 6.0, 0.35, [("做得好的三条", 15, True, ACCENT, 0)])
text(s, 0.6, 1.85, 6.0, 2.4, [
    ("① 领域规则全部落在聚合与值对象里，应用层只编排", 12, False, INK, 0),
    ("② 事件链路有可复现的幂等与对账，不是「应该没问题」", 12, False, INK, 9),
    ("③ 质量门禁从「能跑」逐步收紧到「红灯不合」", 12, False, INK, 9),
])
text(s, 0.6, 3.95, 6.0, 0.35, [("待改进两条", 15, True, ACCENT2, 0)])
text(s, 0.6, 4.4, 6.0, 2.3, [
    ("① 贡献分布不均：一人 49.3%，最低 7.9%（main 上 302 个提交）", 12, False, INK, 0),
    ("② 燃尽图 S2/S3 未逐日采集，过程数据说服力弱", 12, False, INK, 9),
])
box(s, 7.0, 1.4, 5.75, 5.15, fill=WHITE, line=LINE, radius=True)
text(s, 7.3, 1.62, 5.2, 0.35, [("如果再给两周", 14, True, INK, 0)])
text(s, 7.3, 2.05, 5.2, 4.2, [
    ("· 把 SSE 推进到生产可用：断线补推（Last-Event-ID）与多实例广播", 11.5, False, INK, 0),
    ("· 贡献均衡：把 48 条 PBI 按上下文重新切分到人，而不是按「谁快谁做」", 11.5, False, INK, 10),
    ("· 过程数据自动化：站会与燃尽从 Issue 状态生成，不再人工补录", 11.5, False, INK, 10),
    ("· 补一份「运维手册 v1.0」，把回滚与排障写成可执行步骤", 11.5, False, INK, 10),
])
note(s, "1 分钟。主动说贡献不均和燃尽图缺失——这两条老师一定会问，先说比被问更主动。")

prs.save(OUT)
print("已生成:", OUT)
print("页数:", len(prs.slides.__iter__.__self__._sldIdLst))
