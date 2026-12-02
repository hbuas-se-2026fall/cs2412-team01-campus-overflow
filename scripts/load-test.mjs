#!/usr/bin/env node
/**
 * CampusOverflow 轻量压测（PB-45）
 *
 * 不引入 k6/JMeter 依赖：Node 18+ 自带 fetch，用一个可调并发的循环测出 RPS 与分位延迟。
 * 结果可直接贴进 docs/reports/load-test.md。
 *
 * 用法：
 *   node scripts/load-test.mjs --url http://127.0.0.1:8080 --path /api/v1/questions --duration 30 --concurrency 20
 *   node scripts/load-test.mjs --url http://127.0.0.1:8080 --path /api/v1/questions --duration 30 --concurrency 20 --json
 *
 * 参数：
 *   --url          基础地址（默认 http://127.0.0.1:8080）
 *   --path         被测路径（默认 /api/v1/questions，即问题列表）
 *   --duration     持续秒数（默认 30）
 *   --concurrency  并发数（默认 20）
 *   --warmup       预热秒数（默认 5，结果不计入）
 *   --json         只输出 JSON（便于脚本消费）
 */

const args = process.argv.slice(2);
function arg(name, def) {
  const i = args.indexOf(`--${name}`);
  return i >= 0 && args[i + 1] ? args[i + 1] : def;
}
const BASE = arg('url', 'http://127.0.0.1:8080').replace(/\/$/, '');
const PATH = arg('path', '/api/v1/questions');
const DURATION = Number(arg('duration', '30'));
const CONCURRENCY = Number(arg('concurrency', '20'));
const WARMUP = Number(arg('warmup', '5'));
const JSON_ONLY = args.includes('--json');

const url = BASE + PATH;
const latencies = [];
const statuses = {};
let errors = 0;

async function one() {
  const t0 = performance.now();
  try {
    const res = await fetch(url, { headers: { Accept: 'application/json' } });
    // 读完 body，避免只测到首字节
    await res.arrayBuffer();
    const ms = performance.now() - t0;
    statuses[res.status] = (statuses[res.status] || 0) + 1;
    if (!res.ok) errors += 1;
    return ms;
  } catch {
    const ms = performance.now() - t0;
    statuses['ERR'] = (statuses['ERR'] || 0) + 1;
    errors += 1;
    return ms;
  }
}

async function worker(stopAt) {
  while (Date.now() < stopAt) {
    const ms = await one();
    latencies.push(ms);
  }
}

function pct(sorted, p) {
  if (!sorted.length) return 0;
  const idx = Math.min(sorted.length - 1, Math.floor((p / 100) * sorted.length));
  return sorted[idx];
}

async function main() {
  // 预热
  const warmStop = Date.now() + WARMUP * 1000;
  await Promise.all(Array.from({ length: Math.min(CONCURRENCY, 5) }, () => worker(warmStop)));
  latencies.length = 0;
  for (const k of Object.keys(statuses)) delete statuses[k];
  errors = 0;

  const t0 = Date.now();
  const stopAt = t0 + DURATION * 1000;
  await Promise.all(Array.from({ length: CONCURRENCY }, () => worker(stopAt)));
  const elapsed = (Date.now() - t0) / 1000;

  const sorted = [...latencies].sort((a, b) => a - b);
  const total = latencies.length;
  const summary = {
    target: url,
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
  };

  if (JSON_ONLY) {
    console.log(JSON.stringify(summary, null, 2));
  } else {
    console.log('===== 压测结果 =====');
    console.log(`目标      ${summary.target}`);
    console.log(`并发/时长  ${summary.concurrency} / ${summary.durationSec}s`);
    console.log(`请求数     ${summary.requests}（${summary.rps} req/s）`);
    console.log(`错误率     ${summary.errorRate}%`);
    console.log(`延迟(ms)   p50=${summary.p50}  p95=${summary.p95}  p99=${summary.p99}  max=${summary.max}`);
    console.log(`状态分布   ${JSON.stringify(summary.statuses)}`);
  }
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
