import assert from 'node:assert/strict';
import test from 'node:test';
import { MAX_STREAM_FAILURES, shouldCountNotification, shouldFallbackToPolling } from '../src/notificationUnreadLogic.ts';

test('同一条通知重复投递只计一次', () => {
  const seen = new Set<number>();
  assert.equal(shouldCountNotification(7, seen), true);
  assert.equal(shouldCountNotification(7, seen), false);
  assert.equal(seen.size, 1);
});

test('不同通知各自计数', () => {
  const seen = new Set<number>();
  assert.equal(shouldCountNotification(1, seen), true);
  assert.equal(shouldCountNotification(2, seen), true);
  assert.equal(seen.size, 2);
});

test('无效 id 不计数', () => {
  const seen = new Set<number>();
  assert.equal(shouldCountNotification(undefined, seen), false);
  assert.equal(shouldCountNotification('3', seen), false);
  assert.equal(shouldCountNotification(NaN, seen), false);
  assert.equal(seen.size, 0);
});

test('连续失败达到阈值才降级', () => {
  assert.equal(shouldFallbackToPolling(0), false);
  assert.equal(shouldFallbackToPolling(MAX_STREAM_FAILURES - 1), false);
  assert.equal(shouldFallbackToPolling(MAX_STREAM_FAILURES), true);
  assert.equal(shouldFallbackToPolling(MAX_STREAM_FAILURES + 1), true);
});
