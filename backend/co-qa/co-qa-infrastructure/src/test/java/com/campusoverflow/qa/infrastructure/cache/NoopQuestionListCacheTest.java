package com.campusoverflow.qa.infrastructure.cache;

import static org.assertj.core.api.Assertions.assertThat;

import com.campusoverflow.qa.application.query.QuestionFilter;
import com.campusoverflow.qa.application.query.QuestionSummaryView;
import com.campusoverflow.shared.page.PageRequest;
import com.campusoverflow.shared.page.PageResult;
import java.util.List;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * {@code nocache} profile 的空实现测试：压测对照组的行为必须与「真的没有缓存」一致，
 * 否则 A/B 数字会被污染（PB-45 / #113）。
 */
class NoopQuestionListCacheTest {

    private final NoopQuestionListCache cache = new NoopQuestionListCache();
    private final PageResult<QuestionSummaryView> value = new PageResult<>(List.of(), 0, 1, 20);

    @Test
    @DisplayName("永远不命中")
    void alwaysMisses() {
        assertThat(cache.get(QuestionFilter.ALL, new PageRequest(1, 20))).isEmpty();
    }

    @Test
    @DisplayName("写入被丢弃，随后仍然不命中")
    void putIsDiscarded() {
        cache.put(QuestionFilter.ALL, new PageRequest(1, 20), value);

        assertThat(cache.get(QuestionFilter.ALL, new PageRequest(1, 20))).isEmpty();
    }

    @Test
    @DisplayName("invalidateAll 是空操作，不抛异常")
    void invalidateAllIsNoop() {
        cache.invalidateAll();
    }
}
