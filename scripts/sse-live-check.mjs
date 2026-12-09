#!/usr/bin/env node
/**
 * PB-43 联调脚本：验证 SSE 通知在一个真实会话里能按时到达。
 *
 * 做法：
 *   1) A（默认 2023001）登录，建立 SSE 连接；
 *   2) B（默认 2023002）登录，回答 A 刚创建的问题；
 *   3) 在 A 的流上等 `notification` 事件，打印「回答成功 → 收到事件」的毫秒差。
 *
 * 用法：
 *   node scripts/sse-live-check.mjs --base http://127.0.0.1:8080
 *   node scripts/sse-live-check.mjs --base http://127.0.0.1:8081 --timeout 20   # 绕过 nginx 直连后端
 *
 * 实测（2026-12-03，本机）：
 *   直连后端 8081：260 ms
 *   经 nginx（未加 proxy_buffering off）：> 180 s 仍未到达
 *   经 nginx（加 proxy_buffering off）：40 ms
 */
const args = process.argv.slice(2);
const opt = (name, def) => {
  const i = args.indexOf(`--${name}`);
  return i >= 0 && args[i + 1] ? args[i + 1] : def;
};
const BASE = opt('base', 'http://127.0.0.1:8080');
const TIMEOUT_MS = Number(opt('timeout', '15')) * 1000;
const USER_A = opt('user-a', '2023001');
const USER_B = opt('user-b', '2023002');
const PASSWORD = opt('password', 'Campus2026');

const stamp = () => new Date().toISOString().slice(11, 23);

function makeJar() {
  const jar = new Map();
  return {
    async req(path, options = {}) {
      const headers = { Accept: 'application/json', ...(options.headers || {}) };
      if (jar.size) headers.Cookie = [...jar.entries()].map(([k, v]) => `${k}=${v}`).join('; ');
      const res = await fetch(BASE + path, { ...options, headers });
      const setCookies = res.headers.getSetCookie ? res.headers.getSetCookie() : [];
      for (const cookie of setCookies) {
        const [pair] = cookie.split(';');
        const eq = pair.indexOf('=');
        if (eq > 0) jar.set(pair.slice(0, eq).trim(), pair.slice(eq + 1));
      }
      return res;
    },
    xsrf() {
      const v = jar.get('XSRF-TOKEN');
      return v ? decodeURIComponent(v) : null;
    },
    cookieHeader() {
      return [...jar.entries()].map(([k, v]) => `${k}=${v}`).join('; ');
    },
  };
}

async function login(jar, username) {
  await jar.req('/api/v1/auth/csrf');
  const res = await jar.req('/api/v1/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json; charset=utf-8', 'X-XSRF-TOKEN': jar.xsrf() },
    body: JSON.stringify({ username, password: PASSWORD }),
  });
  if (!res.ok) throw new Error(`登录 ${username} 失败：HTTP ${res.status}`);
  await jar.req('/api/v1/auth/csrf');
}

async function main() {
  const a = makeJar();
  await login(a, USER_A);

  // 让 A 建一条自己的问题，保证通知会发给 A
  const created = await a.req('/api/v1/questions', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json; charset=utf-8', 'X-XSRF-TOKEN': a.xsrf() },
    body: JSON.stringify({
      courseId: 1,
      title: `SSE 联调 ${Date.now()}`,
      body: '这条问题由联调脚本创建，用于验证通知实时推送。',
      tags: ['联调'],
    }),
  });
  if (!created.ok) throw new Error(`建问题失败：HTTP ${created.status}`);
  const questionId = (await created.json()).id;
  console.log(`[${stamp()}] ${USER_A} 建了问题 #${questionId}，打开 SSE…`);

  const controller = new AbortController();
  const stream = await fetch(`${BASE}/api/v1/notifications/stream`, {
    headers: { Accept: 'text/event-stream', Cookie: a.cookieHeader() },
    signal: controller.signal,
  });
  console.log(`[${stamp()}] SSE HTTP ${stream.status} content-type=${stream.headers.get('content-type')}`);

  let answeredAt = 0;
  let notifiedAt = 0;
  const deadline = Date.now() + TIMEOUT_MS;
  const reader = stream.body.getReader();
  const decoder = new TextDecoder();

  const reading = (async () => {
    let buffer = '';
    while (Date.now() < deadline) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      if (buffer.includes('event:notification') && !notifiedAt) {
        notifiedAt = Date.now();
        return;
      }
    }
  })();

  await new Promise((resolve) => setTimeout(resolve, 800));

  const b = makeJar();
  await login(b, USER_B);
  const answered = await b.req(`/api/v1/questions/${questionId}/answers`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json; charset=utf-8', 'X-XSRF-TOKEN': b.xsrf() },
    body: JSON.stringify({ body: `联调回答 ${Date.now()}` }),
  });
  answeredAt = Date.now();
  console.log(`[${stamp()}] ${USER_B} 回答完成 HTTP ${answered.status}`);

  await Promise.race([reading, new Promise((resolve) => setTimeout(resolve, TIMEOUT_MS))]);
  controller.abort();

  if (!notifiedAt) {
    console.log(`[${stamp()}] ❌ ${TIMEOUT_MS / 1000}s 内没有收到 notification（检查 proxy_buffering 与后端推送）`);
    process.exit(1);
  }
  console.log(`[${stamp()}] ✅ 收到 notification，延迟 ${notifiedAt - answeredAt} ms`);
  process.exit(0);
}

main().catch((error) => {
  console.error('失败：' + (error.message || error));
  process.exit(1);
});
