# S3 评审演练清单（12-03）

> 用法：会前 30 分钟照着 §1 过一遍，会议中照着 §3 的表逐项演示。
> 配套：[s3-review-evidence.md](s3-review-evidence.md)（证据索引）、[deploy-acceptance.md](deploy-acceptance.md)（八条断言）、[demo-script.md](../final/demo-script.md)（演示脚本）。
> **数字以会前最后一次刷新为准**，刷新口径见证据索引文首。

## 1. 会前 30 分钟（T-30）

| # | 动作 | 命令 / 位置 | 预期 |
| --: | :-- | :-- | :-- |
| 1 | 拉起本地全栈 | `powershell -ExecutionPolicy Bypass -File start-stack.ps1`（本机原生栈；组内通用的是 `docker compose -f deploy/docker-compose.prod.yml up -d`） | Redis `PONG`、MySQL `alive`、backend `{"status":"UP"}`、web `HTTP 200` |
| 2 | 跑八条断言 | `powershell -ExecutionPolicy Bypass -File scripts/check-8.ps1`（已入库，任何环境都能跑） | **8/8 PASS**，截图存档 |
| 3 | 打开四个窗口 | 浏览器：`http://localhost:8080/`；GitHub：Insights → Contributors；Actions；仓库文件树 `docs/reports/` | — |
| 4 | 登录备用账号 | `2023001 / Campus2026`（学生）、`admin01 / Campus2026`（管理员） | 右上角显示昵称 |
| 5 | 确认 `main` 状态 | `git log --oneline -1 main`；`GET /compare/v0.9.0...main` | 记录当前 `ahead N`，§3-1 要用 |
| 6 | 备好截图目录 | `docs/final/screenshots/`（8 张） | 断网时用它讲 |

> 如果 CI 刚跑完，顺手把 `main` 最新一次全绿 run 的链接复制到备忘，§3-7 要用。

## 2. 流程与分工（90 分钟）

| 时段 | 环节 | 主讲 | 我方准备 |
| :-- | :-- | :-- | :-- |
| 0–5 min | 团队与项目介绍 | PO（jingmo） | — |
| 5–15 min | **Sprint Goal 与增量** | SM（fxs0917） | §3-5 的里程碑表、`docs/scrum/sprint-3.md` |
| 15–35 min | **功能演示**（发问 → 回答 → 投票 → 采纳 → 通知） | Q&A 上下文（xy1897）+ 前端（张博） | §4 的七步 |
| 35–55 min | **架构与 DDD**（四上下文、事件、outbox） | Reputation（yttt697） | 架构图、`docs/adr/` |
| 55–70 min | **工程质量**（CI、测试、覆盖率、部署） | SM（fxs0917） | §3-7、§3-2 |
| 70–85 min | **过程与协作**（看板、评审、复盘） | SM（fxs0917） | §3-3、§3-4、§3-8 |
| 85–90 min | 提问与结论 | 全员 | §5 的风险问答 |

## 3. 八个核查维度（9.1 逐项）

### 3-1 可运行的软件

**现场做**：浏览器打开 `http://localhost:8080/`，点开第一条问题。

**预期**：列表 6 条问题（5 条演示 + 1 条带采纳标记）、详情页 Markdown 正常渲染。

**说**：tag `v0.9.0` → `515b87c`；`compare v0.9.0...main` 当前为 `ahead N`（会前记下 N）。

**追问「为什么 ahead 不是 0」**：`v0.9.0` 之后又合了 S3 收尾的文档与验收记录，代码未变；标签仍指向 RC 那次提交，`main` 是它的后代。

### 3-2 代码提交历史

**现场做**：终端 `git log --oneline --graph -30`。

**预期**：11-20 以来 **39 个提交（4 个合并提交）**，六个批次，无「最后一晚一次性提交」。

**说**：合并提交少是因为组内统一用 **squash**；4 个 merge commit 都是 `develop → main` 的同步（#117/#137/#150/#157）。

**追问「squash 会不会丢掉个人贡献」**：不会，squash 提交的 author 仍是 PR 作者，Insights 按 author 统计。

### 3-3 贡献者维度（最容易被盯）

**现场做**：Insights → Contributors。

**预期**：`jingmo2233 55.1% / yttt697 16.8% / xy1897 10.9% / llll-b01 9.4% / fxs0917 7.8%`（会前刷新）。

**说**：门槛是「团队平均的 50%」＝ 10%，最低者 7.8% 仍差一点；**S4 已具体承接**：PB-41 个人资料四层实现（#148）、PB-45 压测（#164）、T4-01 发版、T4-07 文档，合入后预计到 10% 以上。

**不要辩解**「文档不算代码」——直说分布不均，给补救路径和 PR 编号。

### 3-4 PR 与 Code Review

**现场做**：打开 2 个 PR：`#148`（PB-41，有实质评审）与 `#170`（发布同步，逐路径 code owner 审批）。

**预期**：能看到非作者 Approve、逐条讨论、以及「改了再批」的痕迹（#164 一审 CHANGES_REQUESTED → 补 A/B 对照 → 二审通过）。

**说**：`CODEOWNERS` 按上下文指派，`main` 额外要求 code owner；#164 的评审意见（指出「没有缓存」结论与代码不符）是我们最典型的一次实质评审。

### 3-5 Issue 使用

**现场做**：Projects / Milestone 页面。

**预期**：S0 **5/5**、S1 14/14、S2 11/11、S3 **9/9**、S4 6/12；48 条 PBI 均有 Issue。

**说**：`Closes #N` 只在合入默认分支时自动关，合到 `develop` 的要手动关——已手动关 #87/#106/#109/#112/#138/#139/#145/#153/#160。

### 3-6 分支策略

**现场做**：Settings → Rules（或分支列表）。

**预期**：`main`/`develop` 都有 `deletion` + `non_fast_forward` + `pull_request`（≥1 非作者 Approve）；`main` 另有经典保护要求 code owner。

**说**：功能分支合并后删除；本次 S3 遗留在 `develop` 上的分支正在清理（见 #145 的清单）。

**追问「有强推吗」**：没有，`non_fast_forward` 一直开着；唯一一次 `--force-with-lease` 用在**未开 PR 的个人分支**上。

### 3-7 CI/CD

**现场做**：Actions 最近一次 `main` 与 `develop` 的全量运行。

**预期**：四个 job：变更范围 / 后端构建与验证 / 前端构建 / 端到端测试；`e2e` 显示 `Tests run: 6`。

**说**：纯文档 PR 会让构建 job `skipped`（`changes` 判定），这是设计；主干 push 无条件全量。另有 `Deploy Smoke` 在改 `deploy/**` 时跑生产编排。

**追问「测试有多少」**：单元 **525 例**、0 失败（12-09 口径；S3 评审时为 462 例）；端到端 6 例；领域覆盖率门禁 0.75。

### 3-8 Scrum 工件

**现场做**：`docs/scrum/sprint-3.md`、`docs/retro/sprint-3.md`。

**预期**：站会按提交时间线回填、Sprint 数据表有 PR 数与周转。

**说**：**燃尽图未逐日采集**，只有首行计划值——如实说明，S4 起按站会补录；不拿它当证据。

## 4. 演示主线（已在本机跑通，每步都有预期响应）

| # | 动作 | 预期 |
| --: | :-- | :-- |
| 1 | `2023001` 登录 | `200`，右上角显示「小明 STUDENT」 |
| 2 | 发问（标题 + Markdown 正文 + 标签） | `201 {"id":N}`，列表首条出现 |
| 3 | 换 `2023002` 回答 | `201`，详情页显示回答 |
| 4 | `2023001` 给回答点赞 | `200 {"myVote":1,"scoreDelta":1}`，票数 +1 |
| 5 | `2023001` 采纳回答 | `204`，回答出现「已采纳」，问题标记已解决 |
| 6 | `2023002` 看通知 | 收到 `ANSWER_ACCEPTED`，标题是「你的回答被采纳」。**事件经 outbox 异步投递**，可能需要 1–2 秒刷新 |
| 7 | 打开「我的资料」 | 学院/班级可编辑，学号/昵称只读（PB-41） |

> 演示前先跑一遍 §4，产生的那条问题**不要删**（有采纳的问题删不掉，422 是正确行为），把标题改成正常业务问题即可。

## 5. 高频追问与标准回答

| 追问 | 怎么答 |
| :-- | :-- |
| **贡献集中在 PO 一个人** | 承认；给数据（55.1%）；给 S4 的补救（#148/#164 已合、T4-01/T4-07 在推进）；不狡辩 |
| **燃尽图为什么是空的** | 如实说 S3 未逐日采集，S4 起按站会补；不用它当证据 |
| **为什么用单体不用微服务** | 课程项目 5 人 6 周，模块化单体 + 四上下文边界 + ArchUnit 约束，比拆服务更能保证一致性；拆分路径写在 ADR |
| **Redis 挂了会怎样** | 会话与列表缓存降级：列表缓存读写异常都吞掉并回源数据库（`RedisQuestionListCacheTest` 有 9 例钉住）；会话失效会要求重新登录 |
| **outbox 积压怎么办** | Grafana 面板有积压与死信指标（#136）；重试有退避与 `attempts` 上限 |
| **覆盖率多少** | 领域层门禁 0.75（`haltOnFailure`），CI 每次校验；不报整体百分比以免误导 |
| **AI 用了多少** | 每个 PR 描述都有「AI 辅助说明」；我们能逐行解释提交内容（9.3 要求） |

## 6. 备用方案

| 故障 | 应对 |
| :-- | :-- |
| 本地服务起不来 | 改用 compose 栈：`docker compose -f deploy/docker-compose.prod.yml --env-file deploy/.env up -d` → `http://localhost:8088/`（`prod`，无演示数据，只演示注册/登录/资料） |
| 网络断了 | 用 `docs/final/screenshots/` 的 8 张截图 + 本文件的预期输出讲 |
| GitHub 打不开 | 用本文件 §3 的数字（会前已抄下）+ `git log` 本地输出 |
| 数据被改动 | `start-stack.ps1` 重启后 `DemoDataSeeder` 不会重复灌入；必要时用 `demo` profile 重建数据库 |
| 演示账号密码不对 | 所有演示账号密码均为 `Campus2026`；管理员 `admin01` |

## 7. 会后 10 分钟

1. 把老师的问题与答复补进 `docs/retro/sprint-3.md`；
2. 关闭评审中提到的 Issue，并在 PR 里回链；
3. 若有「当场承诺」的改动，立刻开 Issue 进 S4 看板；
4. 刷新 `deploy-acceptance.md` 的记录表（日期/执行人/结果）。
