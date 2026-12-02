# 写路径压测报告（PB-45 后续 / #113）

> 读接口的压测见 [load-test.md](load-test.md)（开缓存 4,371 RPS）。这份补的是**写路径**——
> 发帖会真的落 MySQL 插入 + 写 outbox 事件，没有缓存兜底。

## 1. 环境

与读路径压测同一台机器、同一套服务：i9-13900H / 15.7 GB / JDK 21.0.13.1 / MySQL 8.0.28 / Redis / nginx 1.26.2，`dev,demo` profile，链路 **nginx 8080 → 后端 8081 → MySQL**。

## 2. 方法

`scripts/load-test-write.mjs`（Node 20，零依赖）：

```bash
node scripts/load-test-write.mjs --url http://127.0.0.1:8080 \
  --user 2023001 --password Campus2026 --duration 15 --concurrency 3
```

与读路径脚本的三点不同：

| 点 | 说明 |
| :-- | :-- |
| **需要登录态** | 先 `GET /auth/csrf` → `POST /auth/login` → 再取一次 CSRF（登录会换 session） |
| **CSRF 头** | 每次 `POST`/`DELETE` 带 `X-XSRF-TOKEN`，值取自 `XSRF-TOKEN` Cookie 并 URL 解码 |
| **自己清理** | 记录所有 `201` 返回的 id，压测结束后逐个 `DELETE`，避免污染演示数据 |

## 3. 结果

| 并发 | 时长 | 请求数 | **RPS** | 错误率 | p50 | p95 | p99 | max |
| --: | --: | --: | --: | --: | --: | --: | --: | --: |
| 3 | 15 s | 2,029 | **135.2** | 0 % | 20.5 ms | 35.7 ms | 46.4 ms | 65.0 ms |
| 8 | 15 s | 2,365 | **157.2** | 0 % | 51.1 ms | **75.0 ms** | 91.3 ms | 115.5 ms |

状态码全部 `201`，零错误。两次共落库 4,928 行，**全部被脚本删除**（应用层软删除：`qa_question` 保留 tombstone，`dis_search_doc` / `dis_question_tag` 一并清理），跑完 `GET /api/v1/questions` 仍是 6 条。

## 4. 分析

**① 写路径比读路径慢约 30 倍**

| 路径 | RPS | p95 |
| :-- | --: | --: |
| 读（开缓存） | 4,371 | 3.9 ms |
| **写（发帖）** | **157** | **75 ms** |

差距来自三件事：没有缓存；每次插入都要走事务（`qa_question` + `qa_question_tag` + outbox 事件）；插入后还要触发检索投影。

**② 并发 3 → 8，RPS 只涨 16%，p95 翻倍**

135 → 157 RPS，p95 从 35.7 涨到 75 ms。说明**写路径在 ~160 RPS 附近进入排队**，瓶颈不是连接数而是数据库写入与事务提交。

**③ 与 QS-01 的对比**

QS-01 只对读接口提了 P95 ≤ 300 ms 的指标。写路径实测 p95 75 ms，远低于该阈值；但这个数字的参考价值有限——见下方局限。

## 5. 局限

| 局限 | 影响 |
| :-- | :-- |
| 单账号（`2023001`）串行发帖 | 真实场景下多用户并发会争用不同行，插入冲突更少，但也可能有唯一约束冲突 |
| 数据量小（6 条有效问题） | 索引与自增段的表现不代表万级数据 |
| 未测投票与采纳 | 这两条路径有乐观锁与领域校验，冲突率会明显高于发帖 |
| 本机 localhost | 无网络 RTT |
| 软删除 tombstones 累积 | 压测产生了 4,928 行 tombstone，长期跑需定期清理 |

## 6. 建议

1. **写路径不需要优化**：157 RPS 对课程项目远超需求；
2. **真正该压的是投票**：`PUT /api/v1/votes` 带乐观锁与「一事一票」唯一约束，冲突率是发帖的数倍，下一轮优先；
3. **压测后跑一次清理**：脚本默认会删，若用 `--keep` 请手动清理 tombstone。

## 7. 复现

```bash
# 前置：start-stack.ps1 已拉起服务，demo 账号可用
node scripts/load-test-write.mjs --url http://127.0.0.1:8080 --duration 15 --concurrency 3
```
