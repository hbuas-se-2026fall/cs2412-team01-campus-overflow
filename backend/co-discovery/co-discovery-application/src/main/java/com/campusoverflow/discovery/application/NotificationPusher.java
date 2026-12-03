package com.campusoverflow.discovery.application;

/**
 * 通知实时推送端口（PB-43）。
 *
 * <p>应用层只描述「有新通知要告诉谁」，不关心用什么通道。当前实现是 SSE
 * （{@code co-discovery-interfaces} 里的 {@code SseNotificationPusher}），
 * 将来换成 WebSocket 或长轮询只需要换实现，投影器一行不用改。
 *
 * <p>刻意不引入任何 Web 类型：端口在应用层，必须能脱离 Servlet 容器编译与测试。
 */
public interface NotificationPusher {

    /** 把一条刚创建的通知推给接收者；没有活跃连接时应当是**静默无操作**。 */
    void push(long recipientId, NotificationView view);
}
