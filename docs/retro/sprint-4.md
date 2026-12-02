# Sprint 4 回顾（2026-12-04 ~ 2026-12-10）

> 状态：**骨架，12-10 答辩后填写**。
> SM：冯先顺（@fxs0917）｜PO：韦国超（@jingmo2233）｜参与：全员
> 配套：[sprint-4.md](../scrum/sprint-4.md)（计划与站会）、[Sprint 3 回顾](sprint-3.md)（上次的行动项）

## 1. 数据

| 指标 | 计划 | 实际 | 说明 |
| :-- | --: | --: | :-- |
| 故事点 | 13（承诺） | 【待填】 | PB-41/PB-45 提前完成，是否计入 S4 由计划会追认 |
| 交付 PR 数 | — | 【待填】 | `GET /pulls?state=closed` 里 `merged_at >= 12-04` |
| CI 红灯次数 / 恢复时长 | — | 【待填】 | 以 Actions 为准 |
| 部署耗时（首次 / 增量） | — | 【待填】 | `deploy/deploy.sh` 实测 |
| 覆盖率（领域层） | ≥ 0.75 | 【待填】 | JaCoCo，门禁 `haltOnFailure` |
| 缺陷数（S4 新开） | — | 【待填】 | `label:type:bug` 且 `created:>=2026-12-04` |

## 2. 做得好的

【待填：3 条以内，每条要有证据（PR 号 / 数据 / 截图）】

- 例：发布前用两套环境（原生栈 + compose）各跑一遍八条断言，提前发现了 `deploy.sh` 漏检 `CO_FIELD_KEY` 的问题（#159）

## 3. 待改进

【待填：3 条以内，只写现象 + 影响，不在这一行辩解】

- 例：`main` 与 `develop` 反复分叉，每次同步都要人工处理（#134 / #137 / #150 / #157 四次）

## 4. 改进行动（下个周期落地）

| # | 行动 | 负责人 | 载体（Issue / PR） | 验收 |
| --: | :-- | :-- | :-- | :-- |
| 1 | 【待填】 | | | |

> 行动不超过 3 条，每条必须有负责人与载体；没有载体的行动不算行动。

## 5. Sprint 3 行动项落实情况（先核旧账）

| S3 的改进行动 | 落实情况 | 证据 |
| :-- | :-- | :-- |
| ① 以 Swagger 截图 + 覆盖率报告 + CI 绿作为验收凭证 | 【待填：已落实 / 部分 / 未落实】 | |
| ② 前后端联调与 `docker compose` 一键部署作为 S4 首要任务（PB-46） | 【待填】 | #159 修复 preflight、`deploy-acceptance.md` §8 两套环境 8/8 |
| ③ 发布 `v1.0.0` 并更新 README（Milestone「Sprint 4」跟踪） | 【待填】 | `docs/release/v1.0.0.md` |

## 6. 关键事件时间线

| 日期 | 事件 | 证据 |
| :-- | :-- | :-- |
| 12-04 | S3 评审与回顾；S4 计划会（追认 PB-41/PB-45） | |
| 12-07 | 【待填】 | |
| 12-08 | 答辩材料（PPT / 视频） | |
| 12-09 | 发布 PR、打 `v1.0.0`、建 Release | |
| 12-10 | 答辩 | |

## 7. 证据链接

- Sprint 计划与站会：[sprint-4.md](../scrum/sprint-4.md)
- 燃尽数据：[burndown/sprint-4.csv](../scrum/burndown/sprint-4.csv)
- 发布说明：[docs/release/v1.0.0.md](../release/v1.0.0.md)
- 部署验收：[deploy-acceptance.md](../reports/deploy-acceptance.md)
- 答辩材料：`docs/final/`
