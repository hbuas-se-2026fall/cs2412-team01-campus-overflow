package com.campusoverflow.qa.infrastructure.cache;

import com.campusoverflow.qa.application.port.QuestionListCache;
import com.campusoverflow.qa.application.query.QuestionFilter;
import com.campusoverflow.qa.application.query.QuestionSummaryView;
import com.campusoverflow.shared.page.PageRequest;
import com.campusoverflow.shared.page.PageResult;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Component;

/**
 * 关闭列表缓存时的空实现（profile {@code nocache}）。
 *
 * <p>用途只有一个：给压测做对照组。生产与默认 profile 走 {@link RedisQuestionListCache}，
 * 加 {@code --spring.profiles.active=nocache} 后本实现接管，每次请求都回源查库，
 * 于是「开/关缓存」可以在同一份代码、同一台机器上跑出可比的两组数字（PB-45 / #113 的验收标准）。
 *
 * <p>不做 try/catch，因为它本来就不碰任何外部依赖。
 */
@Component
@Profile("nocache")
public class NoopQuestionListCache implements QuestionListCache {

    @Override
    public Optional<PageResult<QuestionSummaryView>> get(QuestionFilter filter, PageRequest page) {
        return Optional.empty();
    }

    @Override
    public void put(QuestionFilter filter, PageRequest page, PageResult<QuestionSummaryView> value) {
        // 故意空实现：不缓存
    }

    @Override
    public void invalidateAll() {
        // 没有缓存可失效
    }
}
