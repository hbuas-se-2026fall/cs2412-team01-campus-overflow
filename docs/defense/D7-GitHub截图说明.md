# 项目 GitHub 截图说明（D7 协作证据）

> 团队 cs2412-team01 · CampusOverflow 校园问答平台 · 版本 `v1.0-final`
> 仓库：`github.com/hbuas-se-2026fall/cs2412-team01-campus-overflow`
> 用途：教学平台「项目 Github 截图说明接口」上传。每张截图配一句「这张图证明什么」。

## 0. 截图规范

- 宽度 ≥ 1280 px，浏览器缩放 100%；
- 每张图**必须能看出仓库名**（页面左上角或地址栏）；
- 打开系统通知、关闭个人浏览器账号头像等无关信息；
- 文件名按本文序号：`gh-01-repo.png`、`gh-02-branches.png` …

## 1. 仓库首页

**拍什么**：仓库主页，README 渲染出来的第一屏。

**要看到**：仓库名 `cs2412-team01-campus-overflow`、About 描述、右侧 Releases 显示 `v1.0-final`、目录树包含 `backend/ frontend/ docs/ deploy/`。

**说明**：README 里有架构图、启动命令与测试账号，评委按 README 即可复现环境。

## 2. 分支与保护规则

**拍什么**：`Settings → Branches` 的 Branch protection rules 列表。

**要看到**：`main` 与 `develop` 两条规则，`main` 上勾选
「Require a pull request before merging」「Require approvals: 2」「Require review from Code Owners」
「Require status checks to pass」「Do not allow bypassing」。

**说明**：证明「代码不能直接推、必须评审 + CI 通过」，且管理员也不能绕过。

## 3. PR 列表

**拍什么**：`Pull requests` 页面，筛选 `is:closed`（或直接看 `Closed` 标签）。

**要看到**：PR 总数（140+）、大量带 `#编号` 的合并记录、评审人头像。

**说明**：项目全程用 PR 集成，没有直接往主干推代码。

## 4. 一个 PR 的评审详情

**拍什么**：任选一个有实质意见的 PR（推荐 `#187` 或 `#193`），展开 Review 讨论区。

**要看到**：评审人提出的具体问题（如「nginx 重复 `proxy_read_timeout` 会导致容器起不来」）、作者对应的修复提交。

**说明**：评审不是 LGTM 走过场，而是逐条指出问题并要求修改。

## 5. CODEOWNERS

**拍什么**：`.github/CODEOWNERS` 文件内容页。

**要看到**：按上下文划分的 owner（identity / qa / reputation / discovery / frontend / docs / deploy）。

**说明**：每个目录的第一评审人被固定下来，避免「谁都能批」。

## 6. Actions 运行记录

**拍什么**：`Actions` 页面，选最近一次 `main` 分支的成功运行。

**要看到**：四个 job 全部绿色 —— 变更范围 / 后端构建与验证 / 前端构建 / 端到端测试；
点开 `端到端测试` 能看到 `Tests run: 6, Failures: 0`。

**说明**：CI 是合并前的必需检查，红灯不合。

## 7. 覆盖率与测试报告

**拍什么**：`docs/defense/D4-coverage/` 目录（14 份 CSV）或 D4 测试报告里的覆盖率表。

**要看到**：领域层行覆盖率 94.5%、门禁 0.75。

**说明**：覆盖率不是口头说的，有可复算的 CSV 与报告。

## 8. 标签与 Release

**拍什么**：`Releases` 页面。

**要看到**：`v1.0-final` 标签、Release 标题、正文里的关键数字与材料清单、`Source code (zip)` 附件。

**说明**：评委可 `git checkout v1.0-final` 得到与答辩一致的代码与材料。

## 9. 贡献分布（可选）

**拍什么**：`Insights → Contributors`。

**要看到**：5 位成员都有提交记录。

**说明**：**注意**：GitHub 会把 10-22 的初始导入提交算在 PO 名下，导致占比偏高；
引用时应说明「已按排除初始导入口径重算，见 D5 §4.1」。

## 10. 截图与文档的对应关系

| 截图 | 支撑的材料 |
| :-- | :-- |
| gh-01 仓库首页 | D5 §1 仓库基本信息 |
| gh-02 分支保护 | D5 §2 分支策略、D1 第 10 页 |
| gh-03 PR 列表 / gh-04 评审详情 | D5 §6 Code Review 实例、D1 第 10 页 |
| gh-05 CODEOWNERS | D5 §2 |
| gh-06 Actions | D4 §7 持续集成、D1 第 9 页 |
| gh-07 覆盖率 | D4 §2、D1 第 9 页 |
| gh-08 Release | D7 交付说明、D5 §1 |
| gh-09 贡献分布 | D5 §4 成员贡献统计 |

## 11. 提交前检查

- [ ] 9 张图齐（至少前 8 张）
- [ ] 每张都有「这张图证明什么」的一句话
- [ ] 图片内无个人隐私（邮箱、手机号、聊天窗口）
- [ ] 与 `docs/defense/` 里的材料数字一致（525 例、94.5%、`v1.0-final`）
