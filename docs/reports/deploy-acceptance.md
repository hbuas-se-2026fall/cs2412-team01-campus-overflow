# 一键部署验收清单（v1.0.0）

> 用途：**发布前**在干净环境按本清单跑一遍，逐条打勾，把结果贴进 `docs/release/v1.0.0.md` 的验收段。
> 与 [deploy-smoke.md](deploy-smoke.md) 的分工：那篇记录「已经跑过什么」，本篇规定「发布前还要再跑什么、怎么算过」。
> 依据：指导书 9.4「GitHub Release（含部署说明）」与 PB-46。

## 0. 环境前提

| 项 | 要求 | 检查命令 | 本次结果 |
| :-- | :-- | :-- | :--: |
| Docker | ≥ 20.10，守护进程可用 | `docker version` / `docker info` | ☐ |
| Compose | v2（`docker compose`，非 `docker-compose`） | `docker compose version` | ☐ |
| 资源 | ≥ 2 核 4 GB，磁盘 ≥ 10 GB | `nproc` / `free -h` / `df -h` | ☐ |
| 端口 | `WEB_PORT`（默认 80）未被占用 | `ss -lntp \| grep :80` | ☐ |
| 数据卷 | 首次验收用**干净卷**（`docker volume ls \| grep mysql-prod-data` 应为空） | 同左 | ☐ |
| 网络 | 能拉 `mysql:8.0.39`、`redis:7-alpine`、`nginx`、`maven`、`node` 基础镜像 | `docker pull mysql:8.0.39` | ☐ |

> 国内网络拉 `registry-1.docker.io` 常失败，先配加速源（`/etc/docker/daemon.json` 的 `registry-mirrors`），
> 否则会在 `docker compose build` 阶段卡住——这与代码无关。

## 1. 配置

```bash
git clone https://github.com/hbuas-se-2026fall/cs2412-team01-campus-overflow.git
cd cs2412-team01-campus-overflow
git checkout v1.0.0                      # 验收必须针对 tag，不是 develop
cp deploy/.env.example deploy/.env
```

| # | 检查 | 做法 | 期望 | 结果 |
| --: | :-- | :-- | :-- | :--: |
| 1.1 | 占位值已清空 | `grep -E 'change_me\|replace_with' deploy/.env` | 无输出 | ☐ |
| 1.2 | 字段密钥已生成 | `openssl rand -base64 32` 填入 `CO_FIELD_KEY` | 44 字符 Base64 | ☐ |
| 1.3 | Cookie 策略正确 | 纯 HTTP 演示设 `COOKIE_SECURE=false`；HTTPS 保持 `true` | 与访问方式一致 | ☐ |
| 1.4 | 配置可解析 | `cd deploy && docker compose -f docker-compose.prod.yml config -q` | 退出码 0 | ☐ |

## 2. 部署

```bash
bash deploy/deploy.sh
```

| # | 检查 | 期望 | 结果 |
| --: | :-- | :-- | :--: |
| 2.1 | 前置检查通过 | 不出现 `缺少 deploy/.env`、`change_me` / `replace_with` 占位值报错 | ☐ |
| 2.2 | 镜像构建 | backend 与 web 镜像构建成功（首次约 15 分钟） | ☐ |
| 2.3 | 容器状态 | `docker ps` 中 `co-mysql-prod`/`co-redis-prod`/`co-backend-prod` 为 `(healthy)`，`co-web-prod` 为 `Up` | ☐ |
| 2.4 | 脚本收尾 | 最后一行输出 `部署完成 ✔` | ☐ |
| 2.5 | 不暴露数据库 | `ss -lntp` 无 3306 / 6379（生产编排不向宿主机暴露） | ☐ |

启动顺序应为：`redis` → `mysql` → `mysql healthy` → `redis healthy` → `backend` → `backend healthy` → `web`。

## 3. 八条断言

在部署机执行，`BASE` 按实际端口调整：

```bash
BASE=http://localhost:${WEB_PORT:-80}
JAR=$(mktemp)
```

| # | 断言 | 命令 | 期望 | 结果 |
| --: | :-- | :-- | :-- | :--: |
| 1 | 前端首页 | `curl -s -o /dev/null -w '%{http_code}\n' "$BASE/"` | `200` | ☐ |
| 2 | SPA 路由回退 | `curl -s -o /dev/null -w '%{http_code}\n' "$BASE/questions"` | `200`（不是 404） | ☐ |
| 3 | 健康检查经反代 | `curl -fsS "$BASE/actuator/health"` | `{"status":"UP","groups":["liveness","readiness"]}` | ☐ |
| 4 | 取 CSRF | `curl -sS -c "$JAR" -b "$JAR" "$BASE/api/v1/auth/csrf" -o /dev/null` | `$JAR` 里出现 `XSRF-TOKEN` | ☐ |
| 5 | 注册 | 见下方脚本，期望 `201` | `201` | ☐ |
| 6 | 登录 | 同上，期望 `200` | `200` | ☐ |
| 7 | 会话有效 | `curl -s -o /tmp/me.json -w '%{http_code}' -b "$JAR" "$BASE/api/v1/auth/me"` | `200`，body 含 `"username":"20269001"` | ☐ |
| 8 | 登出后会话失效 | 登出后再请求 `/auth/me` | `401` | ☐ |

<details>
<summary>注册 / 登录的完整 curl（含 CSRF 双提交）</summary>

```bash
XSRF=$(awk '/XSRF-TOKEN/{print $7}' "$JAR" | tail -1)
curl -s -o /tmp/reg.json -w 'register -> %{http_code}\n' -c "$JAR" -b "$JAR" \
  -H 'Content-Type: application/json' -H "X-XSRF-TOKEN: $XSRF" \
  -d '{"username":"20269001","password":"Campus2026","displayName":"部署验收","email":"smoke@campus.edu"}' \
  "$BASE/api/v1/auth/register"

curl -sS -c "$JAR" -b "$JAR" "$BASE/api/v1/auth/csrf" -o /dev/null
XSRF=$(awk '/XSRF-TOKEN/{print $7}' "$JAR" | tail -1)
curl -s -o /dev/null -w 'login -> %{http_code}\n' -c "$JAR" -b "$JAR" \
  -H 'Content-Type: application/json' -H "X-XSRF-TOKEN: $XSRF" \
  -d '{"username":"20269001","password":"Campus2026"}' "$BASE/api/v1/auth/login"
```

</details>

> **第 7 条是最容易失败的一条**，失败基本都是 `COOKIE_SECURE` 与访问方式不匹配（纯 HTTP 下发了 `Secure` Cookie，
> 浏览器会丢弃、`curl` 不会——所以 `curl` 过了不代表浏览器能登录）。真机验收请再用浏览器点一次登录。

## 4. 监控（可选，但 v1.0.0 建议勾上）

```bash
cd deploy && docker compose -f docker-compose.prod.yml --env-file .env --profile observability up -d
```

| # | 检查 | 期望 | 结果 |
| --: | :-- | :-- | :--: |
| 4.1 | 端口只绑本机 | `ss -lntp` 显示 `127.0.0.1:9090`、`127.0.0.1:3000` | ☐ |
| 4.2 | 面板自动加载 | Grafana → **CampusOverflow** 文件夹 → 「CampusOverflow 运行概览」无需手工导入 | ☐ |
| 4.3 | 四类指标有数据 | 发件箱积压、死信、对账不一致、接口延迟均有曲线（新环境其余为 0 属正常） | ☐ |

## 5. 回滚演练

```bash
bash deploy/deploy.sh rollback
```

| # | 检查 | 期望 | 结果 |
| --: | :-- | :-- | :--: |
| 5.1 | 有可回滚镜像 | 不停在 `rollback 标签不存在` | ☐ |
| 5.2 | 回滚后健康 | 输出 `已回滚并恢复健康 ✔` | ☐ |
| 5.3 | 数据未丢 | 回滚前注册的账号仍能登录 | ☐ |

## 6. 记录

| 日期 | 环境 | 执行人 | 结果 | 证据 |
| :-- | :-- | :-- | :-- | :-- |
| 2026-11-26 | GitHub Actions `ubuntu-latest` | CI | 通过 | run `45727743269`（[deploy-smoke.md](deploy-smoke.md)） |
| 2026-11-26 | Windows 11 + Docker Desktop 29.9.3 | 见 PR #128 | 通过 | [deploy-smoke.md](deploy-smoke.md) 的「本机实测」 |
| **2026-11-30** | 本机原生栈（Win11 26300 + JDK 21 + MySQL 8.0.28 + Redis + nginx，`dev,demo`） | @fxs0917 | **8/8 通过** | 见 §8.1 |
| **2026-11-30** | WSL2 Alpine 3.20 + Docker 26.1.5 + Compose v2.27（`deploy/docker-compose.prod.yml`，`prod`） | @fxs0917 | **8/8 通过** | 见 §8.2 |
| 待填 | 干净 Linux 服务器（v1.0.0 tag） | 待填 | 待跑 | — |

## 7. 失败排查

| 现象 | 大概率原因 | 处理 |
| :-- | :-- | :-- |
| 后端容器反复重启，日志 `Unable to access jarfile` | 镜像 `COPY` 的 jar 名与 `finalName` 不一致（#124 已修，旧镜像仍会复现） | 重新 `docker compose build backend` |
| `POST /auth/login` 返回 200，紧接着 `/auth/me` 401 | `COOKIE_SECURE` 与访问协议不匹配 | 纯 HTTP 设 `false` 后重建后端 |
| `error getting credentials ... docker-credential-desktop not found` | Docker 凭据助手不在 PATH | 把 `.../Docker/resources/bin` 加入 PATH |
| 拉镜像超时 `dial tcp 185.45.7.185:443` | 镜像仓库域名被解析到错误 IP | 配 `registry-mirrors` 加速源 |
| `deploy.sh` 卡在「等待后端就绪」 | 数据库未起来 / `CO_FIELD_KEY` 非法 / Flyway 迁移失败 | `docker logs co-backend-prod --tail 100` |
| 中文搜索无结果 | MySQL 未按 compose 参数启动（`ngram_token_size=2`） | 用 `deploy/docker-compose.prod.yml` 起的库，别换成自建库 |

## 8. 本机实测明细（2026-11-30）

同一天在同一台机器上跑了两遍：一遍**原生栈**（不用 Docker，便于排查），一遍**compose 生产编排**。
两遍的八条断言都是 8/8，结果可以互相印证。

### 8.1 原生栈（`http://localhost:8080`）

| 组件 | 版本 | 备注 |
| :-- | :-- | :-- |
| OS | Windows 11 家庭版 26300 | 非管理员账号 |
| JDK | Temurin 21.0.13.1 | 便携版 zip |
| Maven | 3.9.16 | 构建后端 jar |
| MySQL | 8.0.28 | `ngram_token_size=2`、utf8mb4、UTC |
| Redis | 5.0.14（tporadowski Windows 版） | **必须放在不含 `\users` 的路径**，见 §8.3 |
| nginx | 1.26.2 | 静态前端 + `/api`、`/actuator/health` 反代 |
| 后端 | `campus-overflow.jar` | `SPRING_PROFILES_ACTIVE=dev,demo`，端口 8081 |
| 端口映射 | nginx 8080 → 后端 8081 | 与 compose 的 web→backend 同构 |

实测（22:08 启动，22:22 复跑）：

| # | 断言 | 实测输出 |
| --: | :-- | :-- |
| 1 | `GET /` | `200`（index.html，430 字节） |
| 2 | `GET /questions` | `200`（SPA 回退） |
| 3 | `GET /actuator/health` | `200 {"status":"UP","groups":["liveness","readiness"]}` |
| 4 | `GET /api/v1/auth/csrf` | `200`，拿到 `XSRF-TOKEN` |
| 5 | `POST /api/v1/auth/register` | `201` |
| 6 | `POST /api/v1/auth/login` | `200` |
| 7 | `GET /api/v1/auth/me` | `200 {"id":11,"username":"20269007",...}` |
| 8 | 登出后 `GET /api/v1/auth/me` | logout `204` → me `401` |

`demo` profile 数据：1 门课（CS2001）、6 个账号、5 个问题（验收当时；12-09 起为 20 条）、1 个悬赏；账号 `admin01`/`T2001`/`TA3001`/`2023001~3`，密码 `Campus2026`。

### 8.2 Compose 生产编排（`http://localhost:8088`）

| 组件 | 版本 / 镜像 |
| :-- | :-- |
| Docker | 26.1.5（engine + CLI，overlay2） |
| Compose | v2.27.0 |
| 运行环境 | WSL2 发行版 `co-docker`（Alpine 3.20.3，内核 6.18） |
| 镜像 | `mysql:8.0.39`、`redis:7-alpine`、`node:20-alpine`、`nginx:1.27-alpine`、`campus-overflow/backend:latest`、`campus-overflow/web:latest` |
| Profile | `prod`（**不含 demo 数据**，符合 §0 的说明） |
| 端口 | `WEB_PORT=8088`（避开原生栈的 8080） |

`docker compose ps`：mysql / redis / backend 三个 healthy，web `Up 0.0.0.0:8088->80/tcp`。

实测（22:58 构建完成，23:00 跑断言）：

| # | 断言 | 实测输出 |
| --: | :-- | :-- |
| 1 | `GET /` | `200`（430 字节，与原生栈一致） |
| 2 | `GET /questions` | `200` |
| 3 | `GET /actuator/health` | `200 {"status":"UP","groups":["liveness","readiness"]}` |
| 4 | `GET /api/v1/auth/csrf` | `200`，拿到 `XSRF-TOKEN` |
| 5 | `POST /api/v1/auth/register` | `201` |
| 6 | `POST /api/v1/auth/login` | `200` |
| 7 | `GET /api/v1/auth/me` | `200 {"id":1,"username":"20279001",...}` |
| 8 | 登出后 `GET /api/v1/auth/me` | logout `204` → me `401` |

**额外验证到的两点**：

- `id` 从 1 开始 → 空数据卷上 Flyway 完整跑过一遍（从零部署）；
- `prod` profile 下注册后 `/auth/me` 的 `courses` 为空、无演示数据 → 与「生产不含 demo」一致。

### 8.3 两次运行遇到的环境问题（复现时可能再遇到）

| 现象 | 根因 | 处理 |
| :-- | :-- | :-- |
| 后端启动报 `Malformed \uxxxx encoding`（`Converters.toProperties`） | Redis 放在 `C:\Users\...` 下时，`INFO` 里的 `executable:` 路径被 Windows 版 Redis 转成小写，含 `\users`，Spring Data Redis 用 `Properties.load` 解析时把 `\u` 当 Unicode 转义 | 把 Redis 放到不含 `\u` 段的路径（本次用 `E:\co-redis`） |
| `winget install Docker.DockerDesktop` 报 `InternetOpenUrl() failed 0x80072eff` | `desktop.docker.com` 与 `registry-1.docker.io` 在当前网络被阻断 | 改用 WSL2 + `apt/apk install docker`，镜像走 `docker.m.daocloud.io` |
| `docker pull` 超时 | Docker Hub 直连不通 | `daemon.json` 配 `registry-mirrors`，本次实测 `hello-world` 与全部基础镜像都能拉 |
| compose 启动时 `No swap limit support` 警告 | WSL 内核对 swap 记账的限制 | 无害；`deploy` 只设了 `memory: 1g`，未用 `memswap_limit` |
