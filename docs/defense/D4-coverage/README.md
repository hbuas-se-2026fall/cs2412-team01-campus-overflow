# D4 覆盖率原始数据

本目录存放 `v1.0-final`（`release/v1.0-final`，2026-12-09）在 `mvn -B verify -DskipITs` 下生成的 JaCoCo 原始数据。

| 文件 | 模块 |
| :-- | :-- |
| `co-qa-domain.csv` 等 | 各模块的类级行/分支覆盖明细 |

## 怎么查看 HTML 报告

```bash
mvn -B verify -DskipITs
# 每个模块的报告在 <module>/target/site/jacoco/index.html
open co-qa/co-qa-domain/target/site/jacoco/index.html
```

## 汇总口径

| 指标 | 数值 |
| :-- | --: |
| 单元测试 | 525 例，0 失败 |
| 领域层行覆盖率 | 94.5%（582/616） |
| 领域层分支覆盖率 | 90.6% |
| 全模块行覆盖率 | 63.4%（1572/2479） |
| 门禁 | 领域层 ≥ 0.75，`haltOnFailure=true` |

> 未提交 HTML 快照的原因：HTML 报告依赖 `jacoco-resources/`（css/js/图标），单独拷贝 `index.html` 会丢失样式；评审如需浏览完整报告，按上面命令在本地生成即可（约 5 分钟）。原始 CSV 已足够复核每一个类的行覆盖数。