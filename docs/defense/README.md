# 答辩材料（docs/defense/）

> 答辩时间：**2026-12-17（下周四）**｜材料提交截止：**答辩前 3 天 23:59，即 2026-12-14（周一）23:59**｜功能冻结：**2026-12-10（本周四）**
> 依据：《CampusOverflow 团队项目答辩资料模板》第二节「答辩提交物清单」

## 1. 提交物清单与状态

| 编号 | 材料 | 本目录位置 | 负责人 | 状态（12-07 更新，距截止 7 天） |
| :-- | :-- | :-- | :-- | :-- |
| D1 | 答辩演示文稿（PPTX + PDF，12–16 页） | `D1-答辩演示文稿.pptx` / `.pdf` | 韦国超 | ⬜ 待从 PR #193 合入 |
| D2 | 项目总结报告（PDF，15–30 页） | `D2-项目总结报告.md` / `.pdf`（22 页） | 冯先顺 | ✅ 已就绪（8.3 待各人填写） |
| D3 | 敏捷过程证据包 | `D3-agile/` | 冯先顺 | ✅ 已就绪 |
| D4 | 测试报告（PDF + 覆盖率数据） | `D4-测试报告.md` / `.pdf`（8 页）、`D4-coverage/` | 冯先顺 | ✅ 已就绪 |
| D5 | Git 协作报告 | `D5-Git协作报告.md` / `.pdf`（6 页） | 冯先顺 | ✅ 已就绪 |
| D6 | 演示脚本（Markdown）+ 备用录屏（MP4，仅教学平台） | `D6-演示脚本.md` | 冯先顺 | ✅ 已就绪（录屏待录） |
| D7 | 源代码与部署说明 | 仓库根 + README + 标签 `v1.0-final` | 韦国超 + 冯先顺 | ✅ 标签已打（`0adb1f8`） |
| D8 | 个人贡献声明（PDF，每人一份） | 教学平台在线提交（仓库内留备份：`D8-individual/<学号>-<姓名>-个人贡献声明.md`） | 每人 | ⬜ 待各人填写 |
| D9 | 同伴互评表 | 教学平台在线提交 | 每人 | ⬜ 答辩后 24 小时内 |

## 2. 三个必须先处理的硬性要求

### ① 标签 `v1.0-final` 尚未创建

模板要求「答辩前 7 天在 `main` 打标签 `v1.0-final`」，并明确 `git checkout v1.0-final` + `docker compose up -d` 是评委的验证路径。当前仓库只有 `v0.1.0 / v0.2.0 / v0.3.0 / v0.9.0`。

**做法**（见 `docs/release/release-runbook.md`）：

```bash
git checkout -b release/v1.0-final origin/develop
git push origin release/v1.0-final
# 开 PR → main，合并方式选 Create a merge commit，需 2 个 Approve
git checkout main && git pull --ff-only
git tag -a v1.0-final -m "CampusOverflow v1.0-final（答辩冻结版）"
git push origin v1.0-final
```

打上之后**只允许修缺陷**，任何功能改动都会让 D2 的设计章节与代码不一致（评委会抽查）。

### ② 根目录缺少 `docker-compose.yml`

评委按 `docker compose up -d` 验证，而当前编排在 `deploy/docker-compose.prod.yml`。需要补一个根目录 `docker-compose.yml`（内容引用 `deploy/` 的编排，或用 `include:` / 软链接），保证在仓库根执行 `docker compose up -d` 即可启动全栈。

### ③ 演示数据不足 20 个问题

模板 F 要求「不少于 20 个问题、5 个标签、3 类账号」。当前 `demo` profile 只有 5–6 条问题。

**做法**：扩展 `DemoDataSeeder`（代码改动，需在打 tag 前完成），或用 `scripts/seed-demo.mjs` 在演示前灌入——**后者不进 tag，评审若从空库启动会看到不足 20 条**，因此推荐改 Seeder。

## 3. 材料之间的引用关系

```
D1 演示文稿 ──引用──▶ D2 报告（架构图、覆盖率、性能数字）
D2 报告 ──摘要自──▶ D3 过程证据、D4 测试报告、D5 协作报告
D6 演示脚本 ──对应──▶ D1 第 11 页「现场演示」
D8 个人声明 ──引用──▶ D5 的贡献统计与 Code Review 示例
```

所有材料的数据口径统一为 **2026-12-07**，与 `v1.0-final` 标签一致。

## 4. 仓库目录对照

模板要求的结构与本仓库的对应：

| 模板要求 | 本仓库 |
| :-- | :-- |
| `backend/`、`frontend/` | 一致 |
| `e2e/` | 端到端测试在 `backend/co-bootstrap/src/test/java/.../CampusOverflowFlowIT.java`（用 Testcontainers，未单独建 `e2e/` 目录，报告中已说明） |
| `.github/workflows/` | 一致（`ci.yml`、`deploy-smoke.yml`） |
| `docker-compose.yml` | **缺，见 §2②** |
| `docs/design/` | 架构与设计在 `docs/ddd/`、`docs/adr/`、`docs/final/architecture.png` |
| `docs/defense/` | 本目录 |
