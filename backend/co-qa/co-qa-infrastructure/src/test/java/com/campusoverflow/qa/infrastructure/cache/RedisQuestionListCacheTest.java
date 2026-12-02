package com.campusoverflow.qa.infrastructure.cache;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatCode;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.campusoverflow.qa.application.query.QuestionFilter;
import com.campusoverflow.qa.application.query.QuestionSummaryView;
import com.campusoverflow.shared.page.PageRequest;
import com.campusoverflow.shared.page.PageResult;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.time.Duration;
import java.util.List;
import java.util.Optional;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.core.ValueOperations;
import org.springframework.transaction.support.TransactionSynchronization;
import org.springframework.transaction.support.TransactionSynchronizationManager;

/**
 * 列表缓存的单元测试。
 *
 * <p>这一层此前没有测试（infrastructure 下只有 {@code CommonmarkContentRendererTest}），
 * 而缓存是「读写都可能静默失败」的组件：Redis 挂掉时不允许把异常抛给用户，写操作后的失效
 * 还必须在事务提交之后才执行。这些行为都值得钉住。
 *
 * <p>用 mock 的 {@link StringRedisTemplate} 而不是真 Redis：单测不该依赖外部服务，
 * 真正的 Redis 行为由 {@code CampusOverflowFlowIT} 覆盖。
 */
class RedisQuestionListCacheTest {

    private static final String GEN_KEY = "qa:list:gen";

    private StringRedisTemplate redis;
    private ValueOperations<String, String> ops;
    private RedisQuestionListCache cache;
    private final ObjectMapper mapper = new ObjectMapper();

    private final QuestionFilter filter = QuestionFilter.ALL;
    private final PageRequest page = new PageRequest(1, 20);

    @BeforeEach
    void setUp() {
        redis = mock(StringRedisTemplate.class);
        @SuppressWarnings("unchecked")
        ValueOperations<String, String> mocked = mock(ValueOperations.class);
        ops = mocked;
        when(redis.opsForValue()).thenReturn(ops);
        cache = new RedisQuestionListCache(redis, mapper);
    }

    @AfterEach
    void tearDown() {
        if (TransactionSynchronizationManager.isSynchronizationActive()) {
            TransactionSynchronizationManager.clearSynchronization();
        }
    }

    private PageResult<QuestionSummaryView> sample() {
        QuestionSummaryView view = new QuestionSummaryView(
                1L, "跳表的层数为什么用随机数决定？", "摘要", List.of("数据结构"), null, null, 0, 0, 0, false, null);
        return new PageResult<>(List.of(view), 1, 1, 20);
    }

    // ---------- get ----------

    @Test
    @DisplayName("未命中时返回空，且 key 带代际号/筛选/分页")
    void missReturnsEmptyWithExpectedKey() {
        // 代际号 key 返回 "7"，其余 key 未命中（用 Answer 区分，避免 stub 覆盖）
        when(ops.get(anyString())).thenAnswer(inv -> GEN_KEY.equals(inv.getArgument(0)) ? "7" : null);

        Optional<PageResult<QuestionSummaryView>> result = cache.get(filter, page);

        assertThat(result).isEmpty();
        ArgumentCaptor<String> key = ArgumentCaptor.forClass(String.class);
        verify(ops, org.mockito.Mockito.atLeastOnce()).get(key.capture());
        assertThat(key.getAllValues())
                .anySatisfy(k -> assertThat(k).startsWith("qa:list:7:"))
                .anySatisfy(k -> assertThat(k).endsWith(":" + page.page() + ":" + page.size()));
    }

    @Test
    @DisplayName("命中时把 JSON 反序列化回来")
    void hitDeserializesValue() throws Exception {
        PageResult<QuestionSummaryView> stored = sample();
        when(ops.get(GEN_KEY)).thenReturn("3");
        // key() 会用 GEN_KEY 取一次，这里让所有 get 都返回同一份 JSON 也能覆盖命中分支
        when(ops.get(anyString())).thenReturn(mapper.writeValueAsString(stored));

        Optional<PageResult<QuestionSummaryView>> result = cache.get(filter, page);

        assertThat(result).isPresent();
        assertThat(result.get().total()).isEqualTo(1);
        assertThat(result.get().items()).hasSize(1);
        assertThat(result.get().items().get(0).title()).contains("跳表");
    }

    @Test
    @DisplayName("Redis 读异常时不抛出，退化为未命中（回源数据库）")
    void redisFailureDegradesToMiss() {
        when(ops.get(anyString())).thenThrow(new RuntimeException("redis down"));

        assertThatCode(() -> assertThat(cache.get(filter, page)).isEmpty())
                .doesNotThrowAnyException();
    }

    @Test
    @DisplayName("缓存的 JSON 损坏时也不抛出")
    void corruptedJsonDegradesToMiss() {
        when(ops.get(GEN_KEY)).thenReturn("0");
        when(ops.get(anyString())).thenReturn("{not-json");

        assertThat(cache.get(filter, page)).isEmpty();
    }

    // ---------- put ----------

    @Test
    @DisplayName("写入时带 60~74 秒 TTL（含抖动，防雪崩）")
    void putWritesWithJitteredTtl() {
        when(ops.get(GEN_KEY)).thenReturn("5");

        cache.put(filter, page, sample());

        ArgumentCaptor<Duration> ttl = ArgumentCaptor.forClass(Duration.class);
        verify(ops).set(anyString(), anyString(), ttl.capture());
        assertThat(ttl.getValue().getSeconds()).isBetween(60L, 74L);
    }

    @Test
    @DisplayName("写入失败（Redis 异常）时静默丢弃，不影响主流程")
    void putSwallowsRedisFailure() {
        when(ops.get(GEN_KEY)).thenReturn("0");
        org.mockito.Mockito.doThrow(new RuntimeException("write failed"))
                .when(ops).set(anyString(), anyString(), any(Duration.class));

        assertThatCode(() -> cache.put(filter, page, sample())).doesNotThrowAnyException();
    }

    // ---------- invalidateAll ----------

    @Test
    @DisplayName("不在事务中时立即把代际号加一")
    void invalidateAllBumpsGenerationImmediately() {
        cache.invalidateAll();

        verify(ops).increment(GEN_KEY);
    }

    @Test
    @DisplayName("在事务中时延迟到提交之后才失效")
    void invalidateAllWaitsForCommit() {
        TransactionSynchronizationManager.initSynchronization();

        cache.invalidateAll();

        verify(ops, never()).increment(anyString());

        List<TransactionSynchronization> syncs = TransactionSynchronizationManager.getSynchronizations();
        assertThat(syncs).hasSize(1);
        syncs.get(0).afterCommit();

        verify(ops).increment(GEN_KEY);
    }

    @Test
    @DisplayName("失效失败只记日志，不把异常带回业务（旧 key 最多 75 秒自然过期）")
    void invalidateAllSwallowsRedisFailure() {
        when(ops.increment(eq(GEN_KEY))).thenThrow(new RuntimeException("redis down"));

        assertThatCode(() -> cache.invalidateAll()).doesNotThrowAnyException();
    }
}
