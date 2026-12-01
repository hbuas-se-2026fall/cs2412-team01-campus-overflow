# 答辩截图（2026-12-01）

> 用途：9.4 要求「答辩演示文稿与演示视频」，PPT 与视频里要用的关键页面截图。
> 抓取方式：本机原生栈（`http://localhost:8080`，`dev,demo` profile）+ **Edge headless** 截图，
> 命令见文末；数据是 `DemoDataSeeder` 的演示数据，不是编的。

| 文件 | 页面 | 说明 |
| :-- | :-- | :-- |
| `01-list.png` | `/` | 问题列表：5 条演示问题（跳表、红黑树、MySQL ngram、Spring Boot 事务）+ 标签 + 热门标签侧栏 |
| `02-detail.png` | `/questions/1` | 问题详情：渲染后的 Markdown 正文、回答、投票状态 |
| `03-courses.png` | `/courses` | 课程页：`CS2001 数据结构`（演示课程） |
| `04-leaderboard.png` | `/leaderboard` | 排行榜（演示数据下分数较少，答辩时建议先走一遍采纳再截） |
| `05-login.png` | `/login` | 登录/注册页 |
| `06-swagger.png` | `/swagger-ui.html` | Swagger UI：41 个接口按上下文分组 |

## 还没抓的（需要登录态）

| 页面 | 为什么没抓 | 怎么补 |
| :-- | :-- | :-- |
| `/notifications` | 需要登录 Cookie | 用 `admin01`/`2023001` 登录后手动截图 |
| `/profile`（PB-41） | 该功能在 #148 里，尚未合入 `develop` | 等 PB-41 合入后补 |
| 声誉档案、悬赏倒计时 | 同上，需要登录并走一遍采纳/悬赏流程 | 答辩演示时现场截 |

## 复现命令

```powershell
# 前置：start-stack.ps1 已拉起服务，http://localhost:8080/ 可访问
$edge = 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
& $edge --headless=new --disable-gpu --hide-scrollbars --window-size=1440,900 `
        --virtual-time-budget=6000 --screenshot="01-list.png" "http://localhost:8080/"
```

其余页面把 URL 换成 `/questions/1`、`/courses`、`/leaderboard`、`/login`、`/swagger-ui.html` 即可。

## 用在哪儿

- `docs/final/demo-script.md` §4 的截图清单（10 张里已交付 6 张）；
- PPT 的「功能演示」与「架构」两段；
- 答辩视频的封面帧。
