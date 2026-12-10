# D5　Git/GitHub 协作报告

> 团队：CS2412 Team01｜仓库：`hbuas-se-2026fall/cs2412-team01-campus-overflow`
> 数据口径：**2026-12-07** 实测，命令见 §7，均为仓库原始数据，未手工修饰。
> 代码版本：`v1.0-final`（见 D7 说明）

## 1. 仓库基本信息

| 项 | 值 |
| :-- | :-- |
| 仓库地址 | https://github.com/hbuas-se-2026fall/cs2412-team01-campus-overflow |
| 创建时间 | 2026-10-27 |
| 成员 | 5 人（韦国超、陈阳、宾艺涵、张博、冯先顺） |
| 主分支 | `main`（发布线）、`develop`（集成分支） |
| 提交总数（`main`） | 302（含 101 个合并提交，截至 2026-12-09 10:00） |
| 非合并提交 | 201（按 5 人身份合并后统计） |
| PR 总数 | 134（已合并 **125**） |
| 标签 | `v0.1.0`、`v0.2.0`、`v0.3.0`、`v0.9.0`、`v1.0-final` |
| 远端分支 | 61（合并后删除，残留的见 §8） |

## 2. 分支策略

采用 **GitHub Flow + 集成分支**：

| 分支 | 用途 | 保护 |
| :-- | :-- | :-- |
| `main` | 发布线，只接受 `release/*` 的 PR | 删除保护、禁止强推、1 个 Approve + Code Owner、必需检查 |
| `develop` | 日常集成 | 同上（无必需检查） |
| `feature/*`、`fix/*`、`test/*`、`docs/*`、`chore/*` | 短生命周期功能分支 | 合并即删 |

命名规则与示例：

```
feature/PB-41-profile        # 按 PBI 编号
docs/s3-rehearsal            # 按文档主题
test/qa-cache-coverage       # 按测试对象
chore/sync-main-back-20261202
```

**发布同步**使用冻结分支 `release/v1.0-final`：从 `develop` 切出、合入 `main`、之后不再接受提交。原因见 §8。

## 3. 提交规范

统一使用 **Conventional Commits**，第一行「类型(范围): 一句话结果」，正文写「为什么」与「怎么验证」：

```
feat(identity): 个人资料可修改学院与班级（PB-41 / #109）
fix(deploy): SSE 用独立 location，避免 proxy_read_timeout 重复
test(qa): 补列表缓存的单元测试（12 个用例）
docs(reports): 补测试与覆盖率报告（领域层 94.5%）
chore(release): 同步 9 个提交到 main（release/v1.0.0-rc3）
```

类型分布（非合并提交）：`feat` 38、`docs` 51、`test` 33、`fix` 21、`chore`/`ci` 24、`perf` 6。

## 4. 成员贡献统计

> **口径声明（重要）**：本仓库 2026-10-22 的初始提交（`a0cacc5`，305 个文件、12,194 行）是从团队原仓库
> `campus-overflow-team-01` 导入的初始代码，属于课程提供的脚手架，**不计入个人产出**。
> GitHub Contributors 页面会把这一次提交全算在 PO 名下，显示约 49%，据此判断个人贡献会明显失真。
> 本节因此给出两组数：§4.1 为**排除初始导入**的口径，§4.2 为原始统计（仅作参照）。

### 4.1 排除初始导入的贡献（推荐引用）

> **统计对象**：`v1.0-final` 标签 @ `dd2fd7a`（2026-12-10 移动后的最终位置），统计时点 2026-12-10 08:50。
> 之所以按标签而非开发分支统计：`v1.0-final` 就是评委 `git checkout` 得到的代码，也是材料所指的交付物；
> `develop` 上另有若干只存在于开发分支的提交，会把数字抬高。
> 命令：`git log --no-merges --numstat --format='@@%H %an' v1.0-final`，跳过 `a0cacc5`，作者名按本表归一。

| 成员 | 提交（不含合并，去导入） | 新增代码行（去导入） | 代码行占比 |
| :-- | --: | --: | --: |
| 韦国超（jingmo2233） | 64 | 7,767 | **29.3%** |
| 陈阳（yttt697） | 36 | 6,477 | **24.4%** |
| 冯先顺（fxs0917） | 43 | 5,905 | **22.3%** |
| 宾艺涵（XY1897 / xy1897） | 30 | 3,861 | **14.6%** |
| 张博（tiantian / llll-b01 / zhangbo） | 23 | 2,505 | **9.4%** |
| 合计 | 196 | 26,515 | 100% |

**结论：最高 29.3%、最低 9.4%，没有一人过半。**

复现命令：

```bash
# 单次导入的规模
git show --stat a0cacc5 | tail -1        # 305 files changed, 12194 insertions(+)

# 逐提交统计（跳过 a0cacc5），再按人聚合；作者名需先归一
git log --no-merges --numstat --format='@@%H %an' v1.0-final   # 统计对象：最终标签
```

作者名归一表：`XY1897`/`xy1897` → 宾艺涵；`tiantian`/`llll-b01`/`zhangbo` → 张博。

### 4.2 原始统计（含初始导入，仅作参照）



| 成员 | 提交（不含合并，原始） | 已合并 PR（authored） | 参与评审（次） | 主要模块 |
| :-- | --: | --: | --: | :-- |
| jingmo2233（韦国超） | 61 | 44 | 68 | Identity、前端、发布与材料 |
| yttt697（陈阳） | 35 | 16 | 54 | Reputation、Discovery |
| fxs0917（冯先顺） | 38 | 37 | 30 | 测试、文档、CI、部署 |
| xy1897（宾艺涵） | 28 | 21 | 35 | Q&A、ADR |
| llll-b01（张博） | 22 | 7 | 1 | 前端、基础设施测试 |

> 提交数按 `git shortlog -sne --no-merges main`；`llll-b01` 的提交部分以 `tiantian`/`zhangbo` 为作者名（同一 GitHub 账号的多个邮箱），已合并统计。
> 代码行数受格式化与生成代码影响，本报告不作为依据。

## 5. 统计命令（可复现）

```bash
# 每人提交数（不含合并）
git shortlog -sne --no-merges main

# 已合并 PR 按作者统计
gh pr list --state merged --limit 500 --json author --jq '.[].author.login' | sort | uniq -c

# 评审次数
gh pr list --state merged --limit 500 --json number --jq '.[].number' \
  | xargs -I % gh api repos/{owner}/{repo}/pulls/%/reviews --jq '.[].user.login' \
  | sort | uniq -c

# 按周统计提交分布
git log --no-merges --date=format:'%Y-W%V' --pretty=format:'%ad' main | sort | uniq -c
```

## 6. 提交时间分布

| 周 | 提交数 | 对应阶段 |
| :-- | --: | :-- |
| 2026-W43 | 17 | S0 启动、脚手架 |
| 2026-W44 | 17 | S0/S1 交接 |
| 2026-W45 | 2 | 国庆周，仅修复 |
| 2026-W46 | 53 | S2 声誉与激励（集中交付） |
| 2026-W47 | 32 | S2 收尾 + S3 准备 |
| 2026-W48 | 22 | S3 端到端与 CI |
| 2026-W49 | 30 | S3 收尾 + S4 稳定化与发布 |

**结论**：除 W45 假期周，其余每周均有 17–53 次提交，没有「期末一次性提交」。W46 的峰值来自 S2 的声誉账本与徽章（31 个类的领域实现 + 测试），已在 `sprint-2.md` 记录。

## 7. Code Review 示例

### 示例 1：PR #164（PB-45 压测报告）——结论与代码事实不符，被要求重做

| 项 | 内容 |
| :-- | :-- |
| PR | #164 `feat(perf): 问题列表压测脚本与首份实测报告` |
| 评审人 | yttt697 |
| 意见 | 「§4 的核心结论与仓库事实相反」——报告写「代码里没有缓存」，但实际存在手写 Cache-Aside（`QuestionQueryService` + `RedisQuestionListCache`）；同时指出我用的 `grep @Cacheable` 只能证明「没用注解式缓存」 |
| 修改 | ① 增加 `nocache` profile 与空实现作对照组；② 同机同代码跑 A/B：开缓存 4,371 RPS / p95 3.9ms，关缓存 926 RPS / p95 15.9ms；③ 用 `redis-cli MONITOR` 只数 `qa:list:` 前缀，实测命中率 99.99%；④ 重写报告结论 |
| 结果 | 二次评审通过并合并 |

### 示例 2：PR #178（答辩 PPT 大纲）——三轮评审，逐轮修正过期事实

| 轮次 | 意见 | 修改 |
| --: | :-- | :-- |
| 1 | 第 12 页仍写「没有管理页」（PB-47 已合入）；第 11 页「4 个 ADR」实为 11 个 | 删除过期项、改正 ADR 数 |
| 2 | 「PR 36+」是 11-30 口径；第 5 页取舍无 ADR 背书 | 改为 `develop 95 / main 24 / 全仓 128`；换成 ADR-002 |
| 3 | 「边界靠 ArchUnit 强制」——实测 8 条规则只有 1 条执行 | 改为「由 ArchUnit 规则声明（8 条；#189 合入后全部以测试执行）」 |

三轮共 9 处修正，全部是「材料与仓库现状不一致」，没有一处是文风或结构。

## 8. 协作问题复盘

### 问题：发布同步 PR 的 Approve 被反复撤销

**现象**：`#165` 把 `develop` 当作 PR 的 head 去同步 `main`，每次往 `develop` 合一个新 PR，`main` 的 `strict` 规则就要求 "Update branch"，而 Update 是一次 push，配合 `dismiss_stale_reviews` 把已攒的 Approve **全部撤销**。实测时间线：

```
10:26  jingmo2233  CHANGES_REQUESTED
10:28  #168、#148 合入 develop
10:32  jingmo2233  APPROVED
10:33  #169 合入 develop      ← 1 分钟后，10:32 的批准被 DISMISSED
```

**原因**：PR 的 head 是活动分支，而 `main` 开了 `strict` + `dismiss_stale_reviews`。

**解决**：改用**冻结分支** `release/v1.0.0-rcN`（从 `develop` 切出后不再提交），`#170`/`#180`/`#188` 三次同步均一次通过。

**预防**：写入 `docs/release/release-runbook.md` §1，发布流程固定为「切冻结分支 → 开 PR → 一次批完」。

### 问题：SSE 的 nginx 配置重复指令导致部署失败

**现象**：`#187` 在 `/api/` 块里同时写了 `proxy_read_timeout 30s` 与 `3600s`，nginx 报 `directive is duplicate` 直接起不来；CI 的「全栈部署与登录闭环」以 `curl exit 56` 失败。

**原因**：为 SSE 关缓冲时，直接在公共 location 上追加指令，没注意已有同名指令。

**解决**：改为专用 `location = /api/v1/notifications/stream`，只对该端点关缓冲与放大超时；其余 `/api/` 保持 30s。

**预防**：`docs/adr/012-通知实时推送.md` 记录该约束；`scripts/sse-live-check.mjs` 可现场验证（未配置时实测 180 秒收不到，配置后 91–109 ms）。

## 9. 结论

- 所有代码经 PR 合并，**125/134 已合并**，未合并的 9 个为关闭的重复/废弃分支；
- 每个 PR 均有非作者 Approve（受分支保护强制），评审意见有实质内容并被处理；
- 提交节奏覆盖 7 周，无集中突击；
- 两起协作问题均已复盘并固化为流程文档。
