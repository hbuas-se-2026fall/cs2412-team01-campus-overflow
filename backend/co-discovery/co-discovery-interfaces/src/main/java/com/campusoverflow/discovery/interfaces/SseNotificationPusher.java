package com.campusoverflow.discovery.interfaces;

import com.campusoverflow.discovery.application.NotificationPusher;
import com.campusoverflow.discovery.application.NotificationView;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.ScheduledFuture;
import java.util.concurrent.TimeUnit;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

/**
 * SSE 版本的 {@link NotificationPusher}（PB-43）。
 *
 * <p>三件事必须做对，否则线上会出问题：
 * <ol>
 *   <li><b>心跳</b>：25 秒发一次注释帧，避免 nginx / 浏览器把空闲连接掐掉；</li>
 *   <li><b>三处注销</b>：完成、超时、异常都要把 emitter 从表里摘掉，否则连接泄漏；</li>
 *   <li><b>发送失败即摘除</b>：往已断开的 emitter 写会抛异常，此时直接清理，不重试。</li>
 * </ol>
 *
 * <p>没有活跃连接时 {@link #push} 是静默无操作——通知本身已经落库，前端下次拉取仍能看到。
 */
@Component
public class SseNotificationPusher implements NotificationPusher {

    private static final Logger log = LoggerFactory.getLogger(SseNotificationPusher.class);

    /** 30 分钟不活动就断开，让浏览器按需重连（EventSource 会自动重连）。 */
    private static final long TIMEOUT_MS = TimeUnit.MINUTES.toMillis(30);
    private static final long HEARTBEAT_SECONDS = 25;

    private final NotificationStreamRegistry registry;
    private final ScheduledExecutorService heartbeats = Executors.newSingleThreadScheduledExecutor(runnable -> {
        Thread thread = new Thread(runnable, "notification-sse-heartbeat");
        thread.setDaemon(true);
        return thread;
    });

    public SseNotificationPusher(NotificationStreamRegistry registry) {
        this.registry = registry;
    }

    /** 控制器调用：注册连接并启动心跳。 */
    public SseEmitter subscribe(long userId) {
        SseEmitter emitter = new SseEmitter(TIMEOUT_MS);
        ScheduledFuture<?> beat = heartbeats.scheduleAtFixedRate(() -> heartbeat(userId, emitter),
                HEARTBEAT_SECONDS, HEARTBEAT_SECONDS, TimeUnit.SECONDS);

        registry.add(userId, emitter);

        Runnable cleanup = () -> {
            beat.cancel(false);
            registry.remove(userId, emitter);
        };
        emitter.onCompletion(cleanup);
        emitter.onTimeout(cleanup);
        emitter.onError(error -> cleanup.run());

        // 立刻发一帧，让前端确认连接已建立（也能把代理的缓冲冲掉）
        try {
            emitter.send(SseEmitter.event().name("connected").data("ok"));
        } catch (Exception e) {
            cleanup.run();
        }
        return emitter;
    }

    @Override
    public void push(long recipientId, NotificationView view) {
        for (SseEmitter emitter : registry.of(recipientId)) {
            try {
                emitter.send(SseEmitter.event().name("notification").data(view));
            } catch (Exception e) {
                log.debug("SSE 推送失败，摘除连接: userId={}, reason={}", recipientId, e.getMessage());
                registry.remove(recipientId, emitter);
            }
        }
    }

    private void heartbeat(long userId, SseEmitter emitter) {
        try {
            emitter.send(SseEmitter.event().comment("keep-alive"));
        } catch (Exception e) {
            registry.remove(userId, emitter);
        }
    }
}
