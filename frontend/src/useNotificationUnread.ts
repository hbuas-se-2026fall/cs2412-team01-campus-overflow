import { useEffect, useRef, useState } from 'react';
import { api } from './api';
import type { Notification } from './types';
import { shouldCountNotification, shouldFallbackToPolling } from './notificationUnreadLogic';

const POLL_MS = 30_000;
export const READ_ALL_CHANNEL = 'campus-overflow-read-all';

/**
 * 通知未读数：收到 notification 事件时 +1，其余状态一律以服务端为准。
 *
 * 连接策略：先起 30 秒轮询兜底；SSE 发来 connected 后停轮询并校准一次；
 * SSE 连续失败 3 次则关闭连接、恢复轮询。同一条通知按 id 去重，避免重连
 * 重放导致重复 +1。其他标签页标记全部已读时通过 BroadcastChannel 归零。
 */
export function useNotificationUnread(enabled: boolean): number {
  const [unread, setUnread] = useState(0);
  const seen = useRef(new Set<number>());

  useEffect(() => {
    if (!enabled) {
      setUnread(0);
      seen.current.clear();
      return;
    }

    let alive = true;
    let failures = 0;
    let timer: number | undefined;
    let source: EventSource | undefined;

    const sync = () => {
      api.unreadCount()
        .then((r) => { if (alive) setUnread(r.count); })
        .catch(() => undefined);
    };

    const startPolling = () => {
      if (timer === undefined) timer = window.setInterval(sync, POLL_MS);
    };
    const stopPolling = () => {
      if (timer !== undefined) {
        window.clearInterval(timer);
        timer = undefined;
      }
    };

    const onReadAll = (e: MessageEvent) => {
      if (!alive || e.data !== 'read-all') return;
      seen.current.clear();
      setUnread(0);
      sync();
    };
    const channel = typeof BroadcastChannel !== 'undefined'
      ? new BroadcastChannel(READ_ALL_CHANNEL) : undefined;
    channel?.addEventListener('message', onReadAll as EventListener);

    sync();
    startPolling();

    if (typeof EventSource !== 'undefined') {
      source = new EventSource('/api/v1/notifications/stream');

      source.addEventListener('connected', () => {
        if (!alive) return;
        failures = 0;
        stopPolling();
        sync();
      });

      source.addEventListener('notification', (e) => {
        if (!alive) return;
        let view: Notification;
        try {
          view = JSON.parse((e as MessageEvent).data) as Notification;
        } catch {
          return;
        }
        if (!shouldCountNotification(view.id, seen.current)) return;
        setUnread((n) => n + 1);
      });

      source.addEventListener('error', () => {
        if (!alive) return;
        failures += 1;
        if (shouldFallbackToPolling(failures)) {
          source?.close();
          source = undefined;
        }
        startPolling();
      });
    }

    return () => {
      alive = false;
      stopPolling();
      source?.close();
      channel?.close();
    };
  }, [enabled]);

  return unread;
}
