package com.campusoverflow.discovery.interfaces;

import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CopyOnWriteArrayList;
import org.springframework.stereotype.Component;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

/**
 * 活跃的 SSE 连接表（PB-43）。
 *
 * <p>只做「谁连着几根 SSE」这件事，不碰推送内容，因此可以脱离 Spring 容器单测。
 * 注册与注销必须成对：{@code onCompletion / onTimeout / onError} 三处都要调 {@link #remove}，
 * 否则用户反复开关页面会把 emitter 泄漏在表里。
 */
@Component
public class NotificationStreamRegistry {

    /** 一个用户可能同时开多个标签页，所以是 one-to-many。 */
    private final Map<Long, CopyOnWriteArrayList<SseEmitter>> emitters = new ConcurrentHashMap<>();

    public void add(long userId, SseEmitter emitter) {
        emitters.computeIfAbsent(userId, key -> new CopyOnWriteArrayList<>()).add(emitter);
    }

    public void remove(long userId, SseEmitter emitter) {
        CopyOnWriteArrayList<SseEmitter> list = emitters.get(userId);
        if (list == null) {
            return;
        }
        list.remove(emitter);
        if (list.isEmpty()) {
            emitters.remove(userId, list);
        }
    }

    /** 当前该用户的活跃连接；无连接时返回空列表而不是 null。 */
    public List<SseEmitter> of(long userId) {
        List<SseEmitter> list = emitters.get(userId);
        return list == null ? List.of() : list;
    }

    public int count(long userId) {
        return of(userId).size();
    }

    /** 仅供测试与监控使用。 */
    public int totalConnections() {
        return emitters.values().stream().mapToInt(List::size).sum();
    }
}
