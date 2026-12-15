export const MAX_STREAM_FAILURES = 3;

/** 通知事件去重：按 id 判定是否计数，重复投递直接忽略。 */
export function shouldCountNotification(id: unknown, seen: Set<number>): boolean {
  if (typeof id !== 'number' || !Number.isFinite(id) || seen.has(id)) return false;
  seen.add(id);
  return true;
}

/** SSE 连续失败达到阈值时降级为轮询。 */
export function shouldFallbackToPolling(failures: number): boolean {
  return failures >= MAX_STREAM_FAILURES;
}
