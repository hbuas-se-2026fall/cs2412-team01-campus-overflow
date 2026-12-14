# 问题列表压测报告（PB-45 / #113）

> 目的：给「问题列表」这个最热的读接口一个**可信的数字**，并回答 #113 验收标准里的
> 「开缓存 vs 关缓存，P95 差多少」。
> 状态：**已完成**。初版结论（"代码里没有缓存"）被评审指出有误，本版按事实重写，并补了对照组。

## 1. 环境

| 项 | 值 |
| :-- | :-- |
| 机器 | i9-13900H（14 核 / 20 线程）、15.7 GB RAM、Windows 11 家庭版 26300 |
| 运行时 | Temurin JDK 21.0.13.1、MySQL 8.0.28、Redis 5.0.14（`E:\co-redis`）、nginx 1.26.2 |
| 应用 | `campus-overflow.jar`，profile `dev,demo`，后端 8081，nginx 8080 |
| 数据量 | 演示数据 **5 条问题**（`DemoDataSeeder`；压测当时的版本，12-09 起已扩充至 20 条） |

## 2. 列表缓存的事实（先纠正初版）

初版写「代码里没有缓存」，理由是 `grep @Cacheable` 为 0。**这是错的**：项目用的是**手写 Cache-Aside**，不是注解式缓存。

| 位置 | 作用 |
| :-- | :-- |
| `co-qa-application/.../port/QuestionListCache.java` | 端口：`get` / `put` / `invalidateAll` |
| `co-qa-application/.../query/QuestionQueryService.java:47` | `list()` 先 `cache.get`，未命中再查库并 `cache.put` |
| `co-qa-infrastructure/.../cache/RedisQuestionListCache.java` | Redis 实现：key = `qa:list:{gen}:{filter}:{page}:{size}`，TTL 60~74 s（带抖动），写操作把 `qa:list:gen` 加 1 做代际失效 |

所以「缓存命中率」**不是 N/A，是可以测的**——本版给了实测值（§4）。

## 3. 方法

`scripts/load-test.mjs`（Node 20，零依赖）：

```bash
node scripts/load-test.mjs --url http://127.0.0.1:8081 --path /api/v1/questions \
  --duration 20 --concurrency 10 --warmup 3
```

- 预热 3 秒不计入；
- 每个请求**读完 body** 才算完成；
- 统计 RPS、错误率、p50/p95/p99/max 与状态码分布。

对照组通过 profile 切换，**同一份代码、同一台机器**：

| 组 | 启动参数 | 缓存实现 |
| :-- | :-- | :-- |
| 开缓存 | `SPRING_PROFILES_ACTIVE=dev,demo` | `RedisQuestionListCache`（`@Profile("!nocache")`） |
| 关缓存 | `SPRING_PROFILES_ACTIVE=dev,demo,nocache` | `NoopQuestionListCache`（本 PR 新增，`@Profile("nocache")`） |

## 4. 结果

### 4.1 开 vs 关（直连后端 8081）

| 组 | 并发 | 请求数 | **RPS** | 错误率 | p50 | **p95** | p99 | max |
| :-- | --: | --: | --: | --: | --: | --: | --: | --: |
| **开缓存** | 10 | 87,422 | **4,370.9** | 0 % | 2.1 ms | **3.9 ms** | 5.1 ms | 21.5 ms |
| 关缓存 | 10 | 18,529 | 926.3 | 0 % | 10.2 ms | 15.9 ms | 18.1 ms | 32.5 ms |
| **开缓存** | 30 | 86,466 | **4,323.1** | 0 % | 6.6 ms | **9.8 ms** | 13.4 ms | 24.3 ms |
| 关缓存 | 30 | 24,762 | 1,237.0 | 0 % | 24.1 ms | 30.9 ms | 35.7 ms | 51.1 ms |

**缓存的收益**：

| 并发 | 吞吐提升 | P95 降低 |
| --: | --: | --: |
| 10 | **4.72×**（926 → 4,371 RPS） | **4.1×**（15.9 → 3.9 ms） |
| 30 | **3.49×**（1,237 → 4,323 RPS） | **3.2×**（30.9 → 9.8 ms） |

两个并发档、零错误。开缓存时 10→30 并发 RPS 几乎不变（4371→4323），但 p95 从 3.9 涨到 9.8 ms——**瓶颈已从数据库转到服务端线程/连接**。

### 4.2 经 nginx 的完整链路（8080 → 8081）

| 并发 | 请求数 | RPS | p50 | p95 | p99 |
| --: | --: | --: | --: | --: | --: |
| 10 | 46,904 | 2,344.5 | 3.3 ms | 7.7 ms | 25.5 ms |
| 30 | 49,009 | 2,449.8 | 9.1 ms | 40.6 ms | 54.4 ms |

**注意**：同样的开缓存配置，直连后端 4,371 RPS，经 nginx 只有 2,345 RPS（**掉 46%**）。nginx 在 Windows 上是单进程模型，这组数字反映的是 **Windows 版 nginx 的上限**，不是应用的——Linux 容器里不会这么差（CI 的 Deploy Smoke 跑在 Linux 上）。

### 4.3 缓存命中率（Redis `MONITOR` 实测）

用 `redis-cli MONITOR` 抓 10 秒、10 并发，只数列表 key：

| 指标 | 值 |
| :-- | :-- |
| `GET qa:list:*` | 49,599 |
| `SET qa:list:*`（未命中回源后写回） | 5 |
| **命中率** | **99.99%** |

5 次未命中正好对应预热与首个请求（5 条演示数据不同分页/筛选组合）。**这组数据同时证明 §4.1 的吞吐确实来自缓存命中**，而不是"没缓存也能跑这么快"。

> 为什么不用 `INFO stats` 的 `keyspace_hits`：会话（`co:session:*`）与代际号（`qa:list:gen`）的读也会被算成命中，会把比例刷高。`MONITOR` 按 key 前缀过滤才是准的。

## 5. 局限

| 局限 | 影响 |
| :-- | :-- |
| 本机 localhost，无网络往返 | 真实部署要加 RTT，P95 会变差 |
| 数据量只有 5 条问题（现为 20 条，需复测） | 数据量增大后分页与排序成本上升，缓存收益可能更大，需复测 |
| 单机单实例，未调连接池/线程池 | 不代表集群表现 |
| `MONITOR` 本身有开销 | §4.3 那轮 RPS（2433）低于 §4.1 的 4371，命中率用同一轮内的 GET/SET 比值计算，不受影响 |
| **未压写接口** | `POST /questions`、投票等写路径完全没测 |

## 6. 结论与建议

1. **缓存有效且必要**：3.2~4.7 倍的吞吐与延迟差，且命中率 99.99%，说明查询参数重复度高；
2. **P95 远优于目标**：QS-01 要求 ≤ 300 ms，开缓存 30 并发下 9.8 ms；
3. **Windows 版 nginx 是瓶颈**：经 nginx 吞吐掉 46%，压测建议直连后端，或换成 Linux 环境；
4. **下一步压写路径**：投票与发帖涉及事务与乐观锁，风险比读高；
5. `nocache` profile 保留下来，后续性能回归可以复用同一套对照方法。

## 7. 复现

```bash
# 起服务（本机原生栈）
powershell -ExecutionPolicy Bypass -File start-stack.ps1

# 开缓存
powershell -ExecutionPolicy Bypass -File ab-cache.ps1 -Profiles 'dev,demo' -Tag cache
# 关缓存
powershell -ExecutionPolicy Bypass -File ab-cache.ps1 -Profiles 'dev,demo,nocache' -Tag nocache
```
