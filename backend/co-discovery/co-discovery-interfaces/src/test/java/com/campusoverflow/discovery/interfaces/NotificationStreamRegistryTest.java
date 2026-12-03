package com.campusoverflow.discovery.interfaces;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

/**
 * SSE 连接表的单元测试（PB-43）。
 *
 * <p>这张表是「会泄漏」的典型位置：用户每开一个标签页加一根，断开时要靠三个回调摘掉。
 * 这里钉住「加、摘、空用户、多连接」四种情况，以及摘空后不留 key。
 */
class NotificationStreamRegistryTest {

    private final NotificationStreamRegistry registry = new NotificationStreamRegistry();

    private SseEmitter emitter() {
        return new SseEmitter(60_000L);
    }

    @Test
    @DisplayName("同一用户可以有多根连接（多个标签页）")
    void supportsMultipleEmittersPerUser() {
        SseEmitter first = emitter();
        SseEmitter second = emitter();

        registry.add(7L, first);
        registry.add(7L, second);

        assertThat(registry.count(7L)).isEqualTo(2);
        assertThat(registry.totalConnections()).isEqualTo(2);
    }

    @Test
    @DisplayName("摘除一根后另一根仍在")
    void removeOnlyRemovesThatEmitter() {
        SseEmitter first = emitter();
        SseEmitter second = emitter();
        registry.add(7L, first);
        registry.add(7L, second);

        registry.remove(7L, first);

        assertThat(registry.count(7L)).isEqualTo(1);
        assertThat(registry.of(7L)).containsExactly(second);
    }

    @Test
    @DisplayName("摘空后不留下空 key")
    void removesUserEntryWhenLastEmitterGone() {
        SseEmitter only = emitter();
        registry.add(7L, only);
        registry.remove(7L, only);

        assertThat(registry.count(7L)).isZero();
        assertThat(registry.totalConnections()).isZero();
    }

    @Test
    @DisplayName("没有连接的用户返回空列表而不是 null")
    void unknownUserReturnsEmptyList() {
        assertThat(registry.of(404L)).isEmpty();
        assertThat(registry.count(404L)).isZero();
    }

    @Test
    @DisplayName("摘除一个从未注册过的 emitter 不会抛异常")
    void removingUnknownEmitterIsNoop() {
        SseEmitter stranger = emitter();

        registry.remove(7L, stranger);

        assertThat(registry.totalConnections()).isZero();
    }
}
