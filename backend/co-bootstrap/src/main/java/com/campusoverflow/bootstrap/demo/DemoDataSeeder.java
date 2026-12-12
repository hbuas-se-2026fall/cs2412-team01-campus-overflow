package com.campusoverflow.bootstrap.demo;

import com.campusoverflow.identity.api.IdentityApi;
import com.campusoverflow.identity.application.AdminUserService;
import com.campusoverflow.identity.application.CourseService;
import com.campusoverflow.identity.application.CreateCourseCommand;
import com.campusoverflow.identity.application.CreateStaffCommand;
import com.campusoverflow.identity.application.RegisterUserCommand;
import com.campusoverflow.identity.application.UserRegistrationService;
import com.campusoverflow.identity.domain.CourseRole;
import com.campusoverflow.qa.application.command.AnswerCommandService;
import com.campusoverflow.qa.application.command.CommentService;
import com.campusoverflow.qa.application.command.PostCommentCommand;
import com.campusoverflow.qa.application.command.PostQuestionCommand;
import com.campusoverflow.qa.application.command.QuestionCommandService;
import com.campusoverflow.qa.application.command.VoteService;
import com.campusoverflow.qa.domain.TargetType;
import com.campusoverflow.reputation.application.BountyService;
import com.campusoverflow.shared.security.Actor;
import com.campusoverflow.shared.security.Role;
import java.util.List;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

/**
 * 演示数据（仅 demo profile 生效）：一门课、6 个账号、20 个问题、15 种标签，覆盖提问→回答→投票→认证→采纳→评论→悬赏全链路。
 * 问题数量按答辩材料模板「不少于 20 个问题、5 个标签、3 类账号」的要求补齐（docs/defense/README.md §2③）。
 * 课堂演示与验收时可直接登录查看效果；所有账号密码均为 {@value #PASSWORD}。
 */
@Component
@Profile("demo")
public class DemoDataSeeder implements ApplicationRunner {

    public static final String PASSWORD = "Campus2026";
    private static final Logger log = LoggerFactory.getLogger(DemoDataSeeder.class);

    private final IdentityApi identity;
    private final UserRegistrationService registration;
    private final AdminUserService admins;
    private final CourseService courses;
    private final QuestionCommandService questions;
    private final AnswerCommandService answers;
    private final VoteService votes;
    private final CommentService comments;
    private final BountyService bounties;

    public DemoDataSeeder(IdentityApi identity, UserRegistrationService registration, AdminUserService admins,
                          CourseService courses, QuestionCommandService questions, AnswerCommandService answers,
                          VoteService votes, CommentService comments, BountyService bounties) {
        this.identity = identity;
        this.registration = registration;
        this.admins = admins;
        this.courses = courses;
        this.questions = questions;
        this.answers = answers;
        this.votes = votes;
        this.comments = comments;
        this.bounties = bounties;
    }

    @Override
    @Transactional
    public void run(ApplicationArguments args) {
        if (identity.findByDisplayName("系统管理员").isPresent()) {
            log.info("演示数据已存在，跳过初始化");
            return;
        }
        Actor system = new Actor(0L, "system", Role.ADMIN); // 引导用虚拟主体，仅用于创建第一个管理员

        long adminId = admins.createStaff(system, new CreateStaffCommand("admin01", "系统管理员",
                "admin@campus.edu.cn", PASSWORD, Role.ADMIN, "信息中心"));
        Actor admin = new Actor(adminId, "系统管理员", Role.ADMIN);

        long teacherId = admins.createStaff(admin, new CreateStaffCommand("T2001", "王老师", "wang@campus.edu.cn",
                PASSWORD, Role.TEACHER, "计算机工程学院"));
        long taId = admins.createStaff(admin, new CreateStaffCommand("TA3001", "李助教", "li@campus.edu.cn",
                PASSWORD, Role.TA, "计算机工程学院"));
        Actor teacher = new Actor(teacherId, "王老师", Role.TEACHER);
        Actor ta = new Actor(taId, "李助教", Role.TA);

        long mingId = registration.register(new RegisterUserCommand("2023001", "小明", "ming@campus.edu.cn",
                PASSWORD, "计算机工程学院", "计科2301"));
        long hongId = registration.register(new RegisterUserCommand("2023002", "小红", "hong@campus.edu.cn",
                PASSWORD, "计算机工程学院", "计科2301"));
        long gangId = registration.register(new RegisterUserCommand("2023003", "小刚", "gang@campus.edu.cn",
                PASSWORD, "计算机工程学院", "计科2302"));
        Actor ming = new Actor(mingId, "小明", Role.STUDENT);
        Actor hong = new Actor(hongId, "小红", Role.STUDENT);
        Actor gang = new Actor(gangId, "小刚", Role.STUDENT);
        // 留一个未认证的学生（小刚），用于演示「管理员在 /admin 认证学生」（D6 第 8 步）。
        // 未认证不影响发帖/回答（认证只影响徽章与管理员列表归类，见用户手册 §10.1），
        // 因此他仍可作为 q2 / q4 的作者参与演示。
        List.of(mingId, hongId).forEach(id -> admins.verify(admin, id));

        long courseId = courses.create(teacher, new CreateCourseCommand("CS2001", "数据结构", "2026-秋"));
        courses.join(ta, courseId);
        courses.assignRole(teacher, courseId, taId, CourseRole.TA);
        List.of(ming, hong, gang).forEach(s -> courses.join(s, courseId));

        long q1 = questions.post(ming, new PostQuestionCommand(courseId, "红黑树插入新节点后为什么必须旋转？",
                """
                课上讲到红黑树插入后要做变色和旋转，我理解变色是为了维持“红节点不能相邻”，
                但是为什么某些情况下仅靠变色不够、一定要旋转？有没有一个直观的解释方式？

                ```java
                void insertFixup(Node z) { /* ... */ }
                ```
                """, List.of("数据结构", "红黑树")));

        long a1 = answers.submit(hong, q1, """
                关键在于**黑高**这个不变量：变色只能在局部交换红黑属性，不能改变某条路径上的黑节点个数分布；
                当“父节点与叔节点”颜色不同（叔节点为黑）时，单纯变色会破坏黑高平衡，只能通过旋转把子树结构改成
                可以合法变色的形态。可以这样记：**叔红变色、叔黑旋转**。
                """);
        answers.submit(teacher, q1, """
                补充一个动手的办法：用 5、3、7、1、2 这个序列手工插入一遍，
                在每一步画出树并标注黑高，你会看到第 5 个元素插入时不旋转必然出现两个相邻红节点。
                """);

        votes.cast(gang, TargetType.ANSWER, a1, 1);
        votes.cast(ming, TargetType.ANSWER, a1, 1);
        votes.cast(gang, TargetType.QUESTION, q1, 1);
        answers.endorse(teacher, a1);
        answers.accept(ming, q1, a1);
        comments.post(gang, new PostCommentCommand(TargetType.ANSWER, a1, null, "@小红 “叔红变色、叔黑旋转”这个口诀太好记了，谢谢！"));

        long q2 = questions.post(gang, new PostQuestionCommand(courseId,
                "Spring Boot 中 @Transactional 为什么在同类方法调用时会失效？",
                """
                我在 Service 里写了 `public void a() { b(); }`，其中 `b()` 上标了 `@Transactional`，
                但是抛异常后数据并没有回滚。换成从另一个 Bean 调用 `b()` 就正常了，这是为什么？
                """, List.of("java", "spring-boot", "事务")));
        bounties.open(teacher, q2, 50, 7);

        questions.post(hong, new PostQuestionCommand(courseId, "MySQL 的 ngram 全文索引是如何支持中文检索的？",
                """
                默认的全文索引按空格分词，对中文几乎无效。课程项目里用到了 `WITH PARSER ngram`，
                想知道它的分词粒度 `ngram_token_size` 如何影响检索效果和索引体积？
                """, List.of("mysql", "全文检索")));

        // 与 q1 共享标签，使搜索“跳表”可命中、q1 详情页的相关问题栏有内容（PB-31 / PB-33）
        long q4 = questions.post(gang, new PostQuestionCommand(courseId, "跳表和红黑树在工程上应该怎么取舍？",
                """
                课程项目需要一个有序集合，跳表和红黑树的查找复杂度都是 O(log n)，
                但实现难度和并发友好程度差别很大。实际工程里一般怎么选？
                """, List.of("数据结构", "红黑树", "跳表")));
        answers.submit(ming, q4, """
                并发场景优先**跳表**：插入删除只改局部指针，容易做成无锁结构，Java 的 `ConcurrentSkipListMap` 就是例子；
                单线程、内存敏感的场景用**红黑树**更省空间，`TreeMap` 就是红黑树实现。
                """);

        questions.post(hong, new PostQuestionCommand(courseId, "跳表的层数为什么用随机数决定？",
                """
                跳表插入时用抛硬币的方式决定新节点的层数，为什么不按固定规则分层？
                随机化之后最坏情况会不会退化成链表？
                """, List.of("数据结构", "跳表")));


        // ---- 以下 15 条补齐「不少于 20 个问题」（docs/defense/README.md §2③），
        // 同时让搜索、标签筛选、分页与「相关问题」有足够样本。
        long q6 = questions.post(ming, new PostQuestionCommand(courseId,
                "B+ 树为什么比 B 树更适合做数据库索引？",
                "B 树每个节点都存数据，B+ 树只有叶子存数据、内部节点只存键，所以同样一页能放下更多键，树更矮、磁盘 IO 更少；而且 B+ 树的叶子用链表串起来，范围查询顺着链表扫就行。我这样理解对吗，还是有更关键的原因？",
                List.of("数据结构", "算法", "mysql")));
        answers.submit(teacher, q6, "补充一个工程上的点：B+ 树把内部节点做薄，是为了让一个 16KB 的页装下更多键。按 8 字节键加 6 字节指针算，一页能放上千个键，三层就能索引上千万行；B 树因为节点里要放整行数据，扇出小得多，同样的数据量往往要多一层 IO。");

        questions.post(hong, new PostQuestionCommand(courseId,
                "HashMap 扩容时容量为什么总是 2 的幂？",
                "源码里 `newCap = oldCap << 1`，定位下标用的是 `(n - 1) & hash`。如果容量不是 2 的幂，这个位运算就不等价于取模了吧？那为什么不用任意容量加 `%` 来实现，非要限制成 2 的幂？",
                List.of("java", "数据结构")));

        questions.post(gang, new PostQuestionCommand(courseId,
                "快速排序在什么输入下会退化成 O(n²)？",
                "课本说快排平均 O(n log n)、最坏 O(n²)。最坏情况到底出现在什么样的输入上？工程里比如 Java 的 `Arrays.sort`，是怎么规避的，靠的是换 pivot 策略吗？",
                List.of("算法", "数据结构")));

        questions.post(ming, new PostQuestionCommand(courseId,
                "Dijkstra 为什么不能处理负权边？",
                "Dijkstra 贪心选出的「当前最短」可能在后面被更短的路径推翻，所以要求边权非负。那有负权边是不是只能用 Bellman-Ford？SPFA 算它的优化版吗，为什么有时候又说 SPFA 会被卡成 O(VE)？",
                List.of("算法", "数据结构")));

        questions.post(hong, new PostQuestionCommand(courseId,
                "并查集的路径压缩和按秩合并能同时用吗？",
                "两种优化单独用都能把复杂度降下来，一起用会不会互相冲突？我记得一起用之后均摊复杂度是反阿克曼函数，但想不通为什么不是常数，这个界是怎么推出来的？",
                List.of("数据结构", "算法")));

        long q11 = questions.post(gang, new PostQuestionCommand(courseId,
                "JDK 8 之后 HashMap 的链表为什么改成红黑树，阈值为什么是 8？",
                "注释里写链表长度到 8 且容量不小于 64 时转红黑树，退化回 6 时转回链表。为什么是 8 和 6 这两个数，而不是 4 或者 10？这个阈值是拍脑袋定的还是有推导？",
                List.of("java", "数据结构", "红黑树")));
        answers.submit(ta, q11, "阈值 8 有泊松分布的推导：在负载因子 0.75 下，链表长度达到 8 的概率约为千万分之六，所以「长到 8」本身就说明哈希函数异常或有人在构造冲突，这时才值得付红黑树的代价。");

        questions.post(ming, new PostQuestionCommand(courseId,
                "Spring Boot 的自动配置是怎么生效的？",
                "`@SpringBootApplication` 里带了 `@EnableAutoConfiguration`，但我在自己的配置类上写 `@Bean` 也能覆盖它。中间的加载顺序，和 `@ConditionalOnMissingBean` 这类条件装配是怎么配合的？",
                List.of("spring-boot", "java")));

        long q13 = questions.post(hong, new PostQuestionCommand(courseId,
                "MySQL 的 MVCC 能彻底解决幻读吗？",
                "RR 隔离级别下快照读靠 MVCC 看不到别的事务新插入的行，但当前读 `SELECT ... FOR UPDATE` 还是会读到。所以幻读到底算解决了还是没解决？间隙锁在这里起什么作用？",
                List.of("mysql", "事务")));
        answers.submit(teacher, q13, "严格说 RR 下快照读看不到幻影行，但当前读会，所以 MySQL 用间隙锁把「要读的区间」锁住。真正的坑是：快照读和当前读混用时会看到两套视图，业务里最好别在同一个事务里混着用。");

        long q14 = questions.post(gang, new PostQuestionCommand(courseId,
                "缓存和数据库的一致性用延迟双删够吗？",
                "更新时先删缓存、再更新库、再延迟删一次缓存。如果第二次删除失败，或者读写并发卡在中间，是不是还是会脏？除了加锁和订阅 binlog，还有更轻的做法吗？",
                List.of("redis", "缓存")));
        answers.submit(ta, q14, "延迟双删解决的是「更新后旧缓存被并发回填」这一个场景。更稳的是写请求串行化，或者干脆给缓存设短 TTL、接受短暂不一致——关键是想清楚业务能容忍多久的脏。");

        long q15 = questions.post(ming, new PostQuestionCommand(courseId,
                "Redis 单线程为什么还能支撑十万级 QPS？",
                "一直以为单线程会很慢。是因为操作都在内存里、又用了 IO 多路复用，所以瓶颈不在 CPU 吗？那 6.0 引入多线程 IO 又是为了解决什么问题？",
                List.of("redis", "缓存")));
        answers.submit(teacher, q15, "单线程省掉了锁与上下文切换，所有操作都是内存里的 O(1) 查表；瓶颈在网络 IO 而不是计算。6.0 的多线程只是把「读请求 + 解析协议」并行化，命令执行仍然是单线程，所以不用考虑并发安全。");

        questions.post(hong, new PostQuestionCommand(courseId,
                "SQL 索引在哪些写法下会失效？",
                "我知道的有：在索引列上做函数运算、隐式类型转换、`like '%xx'` 前置通配。还有哪些常见坑？比如 `or` 连接两个不同列，以及联合索引的最左前缀，怎么判断到底走没走索引？",
                List.of("sql", "mysql")));

        questions.post(gang, new PostQuestionCommand(courseId,
                "G1 与 CMS 收集器在生产环境该怎么选？",
                "CMS 是并发标记清除，G1 是分区回收，都说 G1 停顿更可控。JDK 21 上 CMS 已经被移除了，那现在还有必要了解它的取舍吗，还是直接上 G1 就行？",
                List.of("jvm", "java")));

        questions.post(ming, new PostQuestionCommand(courseId,
                "仓储层依赖数据库，单元测试该怎么写？",
                "我们的 `Repository` 实现直接用 `JdbcTemplate`，写单测要么起容器、要么 mock 一堆 SQL 字符串。哪种更值得投入？项目里是怎么取舍的，纯 mock 会不会测了个寂寞？",
                List.of("测试", "java")));

        questions.post(hong, new PostQuestionCommand(courseId,
                "限界上下文的边界和事务边界不一致时怎么办？",
                "领域模型按上下文切，但一次业务操作要改两个上下文的表，又不能跨库事务。是不是只能靠事件加最终一致？那如果下游处理失败，用户已经看到的「成功」怎么解释？",
                List.of("架构", "事务")));

        questions.post(gang, new PostQuestionCommand(courseId,
                "链表反转除了迭代还有哪些写法？",
                "迭代版用三个指针我能写出来，递归版总是绕不清 `head.next.next = head` 这一步。有没有更好记的推导方式，或者干脆用栈来实现？",
                List.of("数据结构", "算法")));
        log.info("演示数据初始化完成：1 门课 / 6 账号 / 20 问题 / 15 标签；管理员 admin01 / 教师 T2001 / 助教 TA3001 / 学生 2023001-2023003，密码 {}", PASSWORD);
    }
}
