# 答辩截图（2026-12-01 首批，12-02 补登录态两张）

> 用途：9.4 要求「答辩演示文稿与演示视频」，PPT 与视频里要用的关键页面截图。
> 抓取方式：本机原生栈（`http://localhost:8080`，`dev,demo` profile）+ **Edge headless** 截图，
> 命令见文末；数据是 `DemoDataSeeder` 的演示数据，不是编的。

| 文件 | 页面 | 说明 |
| :-- | :-- | :-- |
| `01-list.png` | `/` | 问题列表：演示问题（跳表、红黑树、MySQL ngram、Spring Boot 事务）+ 标签 + 热门标签侧栏 |
| `02-detail.png` | `/questions/1` | 问题详情：渲染后的 Markdown 正文、回答、投票状态 |
| `03-courses.png` | `/courses` | 课程页：`CS2001 数据结构`（演示课程） |
| `04-leaderboard.png` | `/leaderboard` | 排行榜（演示数据下只有 1 人上榜，答辩时建议先走几轮采纳再截） |
| `05-login.png` | `/login` | 登录/注册页 |
| `06-swagger.png` | `/swagger-ui.html` | Swagger UI：41 个接口按上下文分组 |
| `07-profile.png` | `/profile` | **我的资料**（PB-41）：学号/昵称只读，学院/班级可编辑；截图里已填入「计算机科学与技术学院 / 计科2301」 |
| `08-notifications.png` | `/notifications` | **通知中心**：徽章授予、@ 提及、回答被采纳、教师认证四类通知，右上角显示未读红点（6） |

## 07/08 怎么截到登录态的

headless 浏览器没有会话，直接访问 `/profile`、`/notifications` 会被重定向到登录页。做法是在 `localhost:9999` 起一个一次性页面：
**先写入 `SESSION` Cookie，再跳转到 `localhost:8080`**——Cookie 不区分端口，但区分主机名，所以必须同用 `localhost`（不能用 `127.0.0.1`）。

```powershell
# 1) 用 API 登录拿 SESSION
#    2023001 → /profile（已填学院班级）；2023002 → /notifications（通知里有采纳/徽章/@提及）
# 2) 起 seed 页面（同目录思路，临时脚本，不入库）
# 3) 截图
& $edge --headless=new --disable-gpu --window-size=1440,900 --virtual-time-budget=15000 `
        --screenshot="07-profile.png" "http://localhost:9999/?to=/profile&cookie=<SESSION>"
```

## 还没抓的

| 页面 | 为什么没抓 | 怎么补 |
| :-- | :-- | :-- |
| 声誉档案、悬赏倒计时 | 需要登录并走一遍「发起悬赏 → 采纳」流程 | 答辩演示时现场截，或按上面方法补 |

## 复现命令（不需要登录态的页面）

```powershell
# 前置：start-stack.ps1 已拉起服务，http://localhost:8080/ 可访问
$edge = 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
& $edge --headless=new --disable-gpu --hide-scrollbars --window-size=1440,900 `
        --virtual-time-budget=6000 --screenshot="01-list.png" "http://localhost:8080/"
```

其余页面把 URL 换成 `/questions/1`、`/courses`、`/leaderboard`、`/login`、`/swagger-ui.html` 即可。

## 用在哪儿

- `docs/final/demo-script.md` §4 的截图清单（已交付 **8 张**，另 2 张待补）；
- PPT 的「功能演示」与「架构」两段；
- 答辩视频的封面帧。
