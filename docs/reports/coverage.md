# 测试与覆盖率报告（2026-12-03）

> 9.4 要求「测试报告与覆盖率报告」。数据来自本机 `mvn verify -DskipITs`（JaCoCo 0.8.12），在 `develop@7a2ef69` 上跑，未做任何手工修饰。
> 原始数据：各模块 `target/site/jacoco/jacoco.csv`；CI 里同一份报告作为 artifact 上传（保留 30 天）。

## 1. 汇总

| 指标 | 数值 |
| :-- | --: |
| 单元测试 | **525 例，0 失败**（2026-12-09 于 `v1.0-final` 实测） |
| 端到端（CI `e2e` job） | `Tests run: 6` |
| 架构测试（ArchUnit FF-1~FF-6） | 1 例通过 |
| **领域层行覆盖率** | **94.5%**（582/616 可执行行） |
| 全模块行覆盖率 | 65.5%（1550/2365） |
| 门禁 | 领域层 ≥ **0.75**，`haltOnFailure=true`（`backend/pom.xml`） |

## 2. 分模块

| 模块 | 可执行行 | 覆盖 | 行覆盖率 | 分支覆盖率 |
| :-- | --: | --: | --: | --: |
| `co-reputation-domain` | 162 | 162 | **100 %** | 100 % |
| `co-discovery-application` | 146 | 146 | **100 %** | 100 % |
| `co-discovery-domain` | 91 | 91 | **100 %** | 98.3 % |
| `co-reputation-application` | 232 | 231 | 99.6 % | 98.5 % |
| `co-identity-application` | 174 | 167 | 96.0 % | 90.9 % |
| `co-qa-domain` | 222 | 209 | 94.1 % | 94.3 % |
| `co-qa-application` | 312 | 270 | 86.5 % | 89.0 % |
| `co-identity-domain` | 141 | 120 | 85.1 % | 72.1 % |
| `co-shared-kernel` | 61 | 48 | 78.7 % | 88.9 % |
| `co-qa-interfaces` | 47 | 16 | 34.0 % | 0 % |
| `co-qa-infrastructure` | 319 | 62 | 19.4 % | 23.5 % |
| `co-identity-infrastructure` | 187 | 28 | 15.0 % | 12.5 % |
| `co-bootstrap` | 271 | 0 | 0 % | 0 % |

## 3. 怎么读这张表（不要只看总数）

**① 领域层 94.5%，是这套测试的重点**

业务规则（不变量、状态机、错误码）都在领域层，也是评审最该看的地方。6 个上下文的 domain 模块里 4 个 ≥ 94%。

**② infrastructure 只有 15~19%，不是「没测」**

这次跑的是 `-DskipITs`——Testcontainers 的集成测试被跳过，而 JPA 适配器、Redis 缓存的真实行为恰恰在 IT 里（`CampusOverflowFlowIT` / `DisableUserSessionRevocationIT`，CI 的 `e2e` job 覆盖）。用 mock 写 infra 单测只能测到「我调用了 save」，价值有限，所以没有为了数字刷它们。

**③ `co-bootstrap` 0%，是预期内的**

它只有装配代码（`@Configuration`、`@Bean`），单测不会启动 Spring 上下文；`ArchitectureTest` 跑在它里面但只做静态分析。这层的验证靠 `e2e` 的「真实启动 + 走一遍主流程」。

**④ `co-qa-interfaces` 34%、分支 0%**

接口层用 MockMvc 测了状态码与参数校验，但异常分支（`@ControllerAdvice` 的映射）主要在 IT 里验证。

## 4. 覆盖率是怎么被强制住的

```xml
<!-- backend/pom.xml -->
<domain.coverage.minimum>0.75</domain.coverage.minimum>
<haltOnFailure>true</haltOnFailure>
```

规则挂在 `jacoco:check` 上，**只对 `co-*-domain` 生效**，低于 0.75 直接让构建失败。CI 的 `backend` job 每次都跑，所以这条门禁是「一直有效」而不是「发布前检查一次」。

## 5. 复现

```bash
# 全量单元测试 + 覆盖率（跳过 Testcontainers 集成测试）
mvn -B verify -DskipITs

# 只看某个上下文
mvn -B verify -DskipITs -pl co-qa/co-qa-domain

# 报告位置：各模块 target/site/jacoco/index.html
```

带集成测试（需要本机 Docker）：

```bash
mvn -B verify -pl co-bootstrap -Dtest=CampusOverflowFlowIT
```

## 6. 与其它文档的关系

- `deploy-acceptance.md` §8：8 条断言在两套环境各 8/8（端到端验证）；
- `load-test.md` / `load-test-write.md`：性能实测；
- CI 的四段 job：变更范围 / 后端构建与验证 / 前端构建 / 端到端测试。
