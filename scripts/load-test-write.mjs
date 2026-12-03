#!/usr/bin/env node
/**
 * 写路径压测（PB-45 的后续）：发帖接口 POST /api/v1/questions
 *
 * 读接口有缓存，写接口没有——这条链路会真的落到 MySQL 插入 + outbox 事件。
 * 与 load-test.mjs 的区别：这里需要登录态（SESSION + XSRF-TOKEN），并会清理自己造的数据。
 *
 * 用法：
 *   node scripts/load-test-write.mjs --url http://127.0.0.1:8080 --duration 20 --concurrency 5
 *   node scripts/load-test-write.mjs --user 2023001 --password Campus2026 --duration 20 --concurrency 5
 *
 * 参数：
 *   --url          基础地址（默认 http://127.0.0.1:8080）
 *   --user         登录账号（默认 2023001，demo profile 才有）
 *   --password     密码（默认 Campus2026）
 *   --duration     持续秒数（默认 20）
 *   --concurrency  并发数（默认 5；写路径不宜开大）
 *   --warmup       预热秒数（默认 3，结果不计入）
 *   --keep         不清理压测产生的问题（默认会删除）
 *   --json         只输出 JSON
 */

const args = process.argv.slice(2);
function arg(name, def) {
  const i = args.indexOf(`--${name}`);
  return i >= 0 && args[i + 1] ? args[i + 1] : def;
}
const BASE = arg('url', 'http://127.0.0.1:8080').replace(/\/$/, '');
const USER = arg('user', '2023001');
const PASS = arg('password', 'Campus2026');
const DURATION = Number(arg('duration', '20'));
const CONCURRENCY = Number(arg('concurrency', '5'));
const WARMUP = Number(arg('warmup', '3'));
const KEEP = args.includes('--keep');
const JSON_ONLY = args.includes('--json');

const jar = new Map();
function saveCookies(res) {
  const raw = res.headers.getSetCookie ? res.headers.getSetCookie() : [];
  for (const c of raw) {
    const [pair] = c.split(';');
    const idx = pair.indexOf('=');
    if (idx > 0) jar.set(pair.slice(0, idx).trim(), pair.slice(idx + 1));
  }
}
function cookieHeader() {
  return [...jar.entries()].map(([k, v]) => `${k}=${v}`).join('; ');
}
function xsrf() {
  const v = jar.get('XSRF-TOKEN');
  return v ? decodeURIComponent(v) : null;
}
async function req(path, opts = {}) {
  const res = await fetch(BASE + path, {
    ...opts,
    headers: { Accept: 'application/json', Cookie: cookieHeader(), ...(opts.headers || {}) },
  });
  saveCookies(res);
  return res;
}

const created = [];
let latencies = [];
let statuses = {};
let errors = 0;

async function login() {
  await req('/api/v1/auth/csrf');
  const res = await req('/api/v1/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json; charset=utf-8', 'X-XSRF-TOKEN': xsrf() },
    body: JSON.stringify({ username: USER, password: PASS }),
  });
  if (!res.ok) throw new Error(`login failed: ${res.status}`);
  await req('/api/v1/auth/csrf'); // 刷新 token（登录会换 session）
  if (!xsrf()) throw new Error('no XSRF-TOKEN after login');
}

let seq = 0;
async function createOne() {
  const t0 = performance.now();
  let status = 0;
  try {
    const res = await req('/api/v1/questions', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json; charset=utf-8', 'X-XSRF-TOKEN': xsrf() },
      body: JSON.stringify({
        courseId: 1,
        title: `压测问题 ${Date.now()}-${seq++}`,
        body: '写路径压测自动创建的数据，压测结束后会被删除。',
        tags: ['压测'],
      }),
    });
    status = res.status;
    statuses[status] = (statuses[status] || 0) + 1;
    if (status === 201) {
      const body = await res.json();
      if (body && body.id) created.push(body.id);
    } else {
      errors++;
    }
  } catch {
    statuses.ERR = (statuses.ERR || 0) + 1;
    errors++;
  }
  return performance.now() - t0;
}

async function worker(stopAt) {
  while (Date.now() < stopAt) {
    latencies.push(await createOne());
  }
}

function pct(sorted, p) {
  if (!sorted.length) return 0;
  return sorted[Math.min(sorted.length - 1, Math.floor((p / 100) * sorted.length))];
}

async function cleanup() {
  let deleted = 0;
  for (const id of created) {
    try {
      const res = await req(`/api/v1/questions/${id}`, {
        method: 'DELETE',
        headers: { 'X-XSRF-TOKEN': xsrf() },
      });
      if (res.status === 204 || res.status === 200) deleted++;
    } catch { }
  }
  return deleted;
}

async function main() {
  await login();
  if (!JSON_ONLY) console.log(`已登录 ${USER}，开始写路径压测…`);

  const warmStop = Date.now() + WARMUP * 1000;
  await Promise.all(Array.from({ length: Math.min(CONCURRENCY, 2) }, () => worker(warmStop)));
  latencies = [];
  statuses = {};
  errors = 0;

  const t0 = Date.now();
  const stopAt = t0 + DURATION * 1000;
  await Promise.all(Array.from({ length: CONCURRENCY }, () => worker(stopAt)));
  const elapsed = (Date.now() - t0) / 1000;

  const sorted = [...latencies].sort((a, b) => a - b);
  const total = latencies.length;
  const summary = {
    target: `${BASE} POST /api/v1/questions`,
    user: USER,
    concurrency: CONCURRENCY,
    durationSec: Number(elapsed.toFixed(1)),
    requests: total,
    rps: Number((total / elapsed).toFixed(1)),
    errorRate: total ? Number(((errors / total) * 100).toFixed(2)) : 0,
    p50: Number(pct(sorted, 50).toFixed(1)),
    p95: Number(pct(sorted, 95).toFixed(1)),
    p99: Number(pct(sorted, 99).toFixed(1)),
    max: Number((sorted[sorted.length - 1] || 0).toFixed(1)),
    statuses,
    createdRows: created.length,
  };

  if (!KEEP) summary.deletedRows = await cleanup();

  if (JSON_ONLY) {
    console.log(JSON.stringify(summary, null, 2));
  } else {
    console.log('===== 写路径压测结果 =====');
    console.log(`目标       ${summary.target}`);
    console.log(`并发/时长   ${summary.concurrency} / ${summary.durationSec}s`);
    console.log(`请求数      ${summary.requests}（${summary.rps} req/s）`);
    console.log(`错误率      ${summary.errorRate}%`);
    console.log(`延迟(ms)    p50=${summary.p50}  p95=${summary.p95}  p99=${summary.p99}  max=${summary.max}`);
    console.log(`状态分布    ${JSON.stringify(summary.statuses)}`);
    console.log(`落库/清理   ${summary.createdRows} / ${summary.deletedRows}`);
  }
}

main().catch((e) => {
  console.error(e.message || e);
  process.exit(1);
});
