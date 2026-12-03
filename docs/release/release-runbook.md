# v1.0.0 发布执行清单（12-09）

> 逐条照做即可，每步都有验证方法。发布当天只需填三个空：`RELEASE_SHA`、发布说明的「对应提交」、时间戳。
> 配套：[v1.0.0.md](v1.0.0.md)（发布说明）、[deploy-acceptance.md](../reports/deploy-acceptance.md)（部署验收）、[scripts/release.sh](../../scripts/release.sh)（打标签脚本）。

## 0. 前置条件（12-08 前完成）

| 检查 | 怎么验 | 期望 |
| :-- | :-- | :-- |
| `develop` 的 CI 全绿 | Actions 最近一次全量运行 | 四个 job 全 success |
| 关键 PR 已合 | `#178`（演示大纲）、`#185`（用户手册）等 | 都已 merged |
| 发布说明定稿 | `docs/release/v1.0.0.md` 的检查清单 | 只剩「对应提交」与打标签两项未勾 |
| 部署验收记录 | `deploy-acceptance.md` §6 记录表 | 有两行 8/8 的实测记录 |

## 1. 冻结发布分支

```bash
git fetch origin
git checkout -b release/v1.0.0 origin/develop
git push origin release/v1.0.0
```

**从切出来开始，这个分支不再接受任何提交。** 理由：`main` 开着 `strict`（要求分支与 `main` 同步）与 `dismiss_stale_reviews`（新推送撤销 Approve），`develop` 当 head 时每来一个新 PR 就要 Update 一次，Approved 被反复撤销——#165 就是这么废掉的。

## 2. 开同步 PR

| 项 | 值 |
| :-- | :-- |
| title | `chore(release): CampusOverflow v1.0.0` |
| base | `main` |
| head | `release/v1.0.0` |
| 合并方式 | **Create a merge commit**（不要 squash / rebase） |

合并方式很关键：`v0.9.0` 必须是 `main` 的祖先，squash 会让提交图断开，`git describe --tags` 当场失效。

## 3. 拿两个 Approve

`main` 上同时有 ruleset（1 个 Approve）与经典保护（Code Owners **逐路径**覆盖）。所以实际需要：

| 路径 | CODEOWNERS | 谁批 |
| :-- | :-- | :-- |
| `/docs/` | jingmo、fxs0917 | jingmo（SM 是作者不能自批） |
| `/backend/co-*` | 各上下文负责人 + jingmo | 至少一位对应上下文 owner |
| `/frontend/` | jingmo、llll-b01 | llll-b01 或 jingmo |

**没有人能一个人满足全部路径**，所以至少两人。

## 4. 记录发布提交

合并后：

```bash
git fetch origin
git checkout main && git pull --ff-only
RELEASE_SHA=$(git rev-parse --short HEAD)
echo "$RELEASE_SHA"
```

把 `RELEASE_SHA` 填进 `docs/release/v1.0.0.md` 的「对应提交」，并把检查清单里 `v1.0.0` 打标签那项勾上，提交到 `develop`（走正常 PR）。

## 5. 打标签 + 发布

```bash
bash scripts/release.sh v1.0.0 --dry-run   # 先看一遍会做什么
bash scripts/release.sh v1.0.0             # 真跑
```

脚本会做前置检查（发布说明存在且非草案、工作区干净、在 `main` 上、`origin/develop` 是祖先、tag 未占用），通过后打**附注标签**并推送，再打印创建 GitHub Release 的步骤。

验证：

```bash
git describe --tags            # 应输出 v1.0.0
git ls-remote --tags origin v1.0.0
```

GitHub Release 页面粘贴 `docs/release/v1.0.0.md` 正文，勾 **Set as the latest release**（`v0.9.0` 是 pre-release，不要让预发布占据 latest）。

## 6. 发布后 10 分钟

| 动作 | 验证 |
| :-- | :-- |
| `main` CI 全绿 | Actions 上最新 run |
| 从 `main` 起一次服务 | `git checkout v1.0.0 && bash deploy/deploy.sh`，浏览器打开首页 |
| 关闭 #144（PB-46） | 评论附 `RELEASE_SHA` 与 Release 链接 |
| 把 `main` 合回 `develop` | 否则下轮同步又要处理分叉（`#183`/`#192` 已经做过两次） |
| 更新 `docs/release/README.md` 索引 | v1.0.0 行填上 SHA 与日期 |

## 回滚预案

发布后发现问题：

```bash
bash deploy/deploy.sh rollback
```

回到上一次成功部署的镜像（`campus-overflow/backend:rollback`），数据卷不动。

**标签不要删**。若必须撤销 Release，先把 GitHub Release 改为 draft，再决定重打 `v1.0.0` 还是发 `v1.0.1`——删除已推送的 tag 会影响别人的 `git describe`。

## 常见失败与处理

| 现象 | 原因 | 处理 |
| :-- | :-- | :-- |
| 发布 PR 一直 `blocked`，明明有人批了 | 缺某条路径的 Code Owner | 看 PR 页面的 "Waiting on code owner review from ..." |
| Update branch 后又变回「需要评审」 | `dismiss_stale_reviews` | 不要 Update，改用冻结分支重建 PR |
| `release.sh` 报「工作区不干净」 | 本地有未提交改动 | `git status` 清干净再跑 |
| `release.sh` 报「tag 已存在」 | 重复执行 | 先确认是否已发布成功（`git ls-remote --tags`） |
| Release 页面正文与仓库不一致 | 忘了粘最新版 | 以 `docs/release/v1.0.0.md` 为准重新编辑 |
