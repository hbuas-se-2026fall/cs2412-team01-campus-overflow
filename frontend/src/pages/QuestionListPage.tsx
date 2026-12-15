import { useCallback, useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { api, errorMessage, ApiError } from '../api';
import { useAuth } from '../auth';
import type { Page, QuestionSummary, SearchResult } from '../types';

const PAGE_SIZE = 20;

/** 错误是否可重试：5xx、网络断（status=0）、未知码可重试；4xx 一律不可重试。 */
function isRetryable(e: unknown): boolean {
  if (!(e instanceof ApiError)) return true;
  return e.status === 0 || e.status >= 500 || e.code === 'SYS-500';
}

export function QuestionListPage() {
  const { me } = useAuth();
  const [searchParams, setSearchParams] = useSearchParams();
  const [data, setData] = useState<Page<QuestionSummary | SearchResult> | null>(null);
  const [tags, setTags] = useState<{ name: string; questionCount: number }[]>([]);

  // URL 是分页与筛选的唯一真相：刷新后仍停在第 2 页（验收标准①）
  const keyword = searchParams.get('q') ?? '';
  const activeTag = searchParams.get('tag') ?? undefined;
  const sort = searchParams.get('sort') ?? 'newest';
  const unanswered = searchParams.get('unanswered') === 'true';
  const page = Math.max(1, Number(searchParams.get('page') ?? '1') || 1);

  const [draftKeyword, setDraftKeyword] = useState(keyword);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [retryable, setRetryable] = useState(false);
  const [reloadKey, setReloadKey] = useState(0);

  // 输入框与 URL 解耦：打字不立即请求，回车或点搜索才写回 URL
  const applyFilter = useCallback((patch: Record<string, string | undefined>) => {
    const next = new URLSearchParams(searchParams);
    for (const [k, v] of Object.entries(patch)) {
      if (v === undefined || v === '' || v === 'newest' || v === 'false') next.delete(k);
      else next.set(k, v);
    }
    next.delete('page'); // 改筛选条件回到第一页
    setSearchParams(next);
  }, [searchParams, setSearchParams]);

  const goPage = useCallback((p: number) => {
    const next = new URLSearchParams(searchParams);
    if (p <= 1) next.delete('page'); else next.set('page', String(p));
    setSearchParams(next);
  }, [searchParams, setSearchParams]);

  useEffect(() => {
    api.popularTags().then(setTags).catch(() => undefined);
  }, []);

  useEffect(() => {
    const searching = keyword !== '' || activeTag || unanswered || sort !== 'newest';
    const promise = searching
      ? api.search(keyword, { tag: activeTag, sort, unanswered, page })
      : api.questionPage(page, PAGE_SIZE);

    setLoading(true);
    setError('');
    setRetryable(false);
    let cancelled = false;
    promise
      .then((r) => { if (!cancelled) setData(r); })
      .catch((e) => {
        if (cancelled) return;
        setData(null);
        setRetryable(isRetryable(e));
        // 401 跳登录；业务错误（4xx）显示文案但不给「重试」按钮
        if (e instanceof ApiError && (e.status === 401 || e.code === 'AUTH-401')) {
          window.location.assign('/login');
          return;
        }
        setError(errorMessage(e, '加载问题列表失败'));
      })
      .finally(() => { if (!cancelled) setLoading(false); });
    return () => { cancelled = true; };
  }, [keyword, activeTag, sort, unanswered, page, reloadKey]);

  const totalPages = data ? Math.max(1, Math.ceil(data.total / (data.size || PAGE_SIZE))) : 1;
  const isLastPage = page >= totalPages;

  return (
    <div className="layout">
      <section>
        <div className="toolbar">
          <input
            placeholder="搜索问题（支持中文全文检索）"
            value={draftKeyword}
            onChange={(e) => setDraftKeyword(e.target.value)}
            onKeyDown={(e) => { if (e.key === 'Enter') applyFilter({ q: draftKeyword.trim() }); }}
          />
          <button onClick={() => applyFilter({ q: draftKeyword.trim() })}>搜索</button>
          <select value={sort} onChange={(e) => applyFilter({ sort: e.target.value })}>
            <option value="newest">最新</option>
            <option value="active">最近活跃</option>
            <option value="hot">得分最高</option>
            <option value="relevance">相关度</option>
          </select>
          <label className="check">
            <input type="checkbox" checked={unanswered}
                   onChange={(e) => applyFilter({ unanswered: e.target.checked ? 'true' : undefined })} />
            仅看未回答
          </label>
          {me && <Link className="primary" to="/ask">我要提问</Link>}
        </div>

        {activeTag && (
          <p className="muted">
            标签筛选：<b>{activeTag}</b>{' '}
            <button onClick={() => applyFilter({ tag: undefined })}>清除</button>
          </p>
        )}

        {error && (
          <div className="load-error" role="alert">
            <span>{error}</span>
            {retryable && <button onClick={() => setReloadKey((k) => k + 1)}>重试</button>}
          </div>
        )}

        {/* 骨架屏：加载中或首次无数据时显示占位，避免数据返回后页面跳动 */}
        {loading ? (
          <ul className="qlist" aria-busy="true" aria-label="加载中">
            {Array.from({ length: 5 }).map((_, i) => (
              <li key={i} className="skeleton-row">
                <div className="skeleton-block" style={{ width: 90, height: 48 }} />
                <div className="skeleton-main">
                  <div className="skeleton-block" style={{ width: '72%', height: 18 }} />
                  <div className="skeleton-block" style={{ width: '92%', height: 12 }} />
                  <div className="skeleton-block" style={{ width: '40%', height: 12 }} />
                </div>
              </li>
            ))}
          </ul>
        ) : (
          <ul className="qlist">
            {data?.items.map((q) => (
              <li key={q.id}>
                <div className="stats">
                  <span><b>{q.score}</b> 票</span>
                  <span className={q.accepted ? 'accepted' : ''}><b>{q.answerCount}</b> 回答</span>
                  <span>{q.viewCount} 浏览</span>
                </div>
                <div className="qmain">
                  <Link className="qtitle" to={`/questions/${q.id}`}>{q.title}</Link>
                  <p className="excerpt">{q.excerpt}</p>
                  <div className="tagrow">
                    {q.tags.map((t) => (
                      <button key={t} className="tag" onClick={() => applyFilter({ tag: t })}>{t}</button>
                    ))}
                    <span className="muted">
                      {q.author.displayName} · {new Date(q.createdAt).toLocaleString('zh-CN')}
                    </span>
                  </div>
                </div>
              </li>
            ))}
          </ul>
        )}

        {!loading && data?.items.length === 0 && (
          <p className="muted empty-state">没有匹配的问题，换个关键词或筛选条件试试。</p>
        )}

        {/* 分页：URL 同步，刷新保持；末页禁用「下一页」 */}
        {!loading && data && data.total > 0 && (
          <nav className="pager" aria-label="问题列表分页">
            <button disabled={page <= 1} onClick={() => goPage(page - 1)}>上一页</button>
            <span>第 {page} / {totalPages} 页 · 共 {data.total} 条</span>
            <button disabled={isLastPage} onClick={() => goPage(page + 1)}>下一页</button>
          </nav>
        )}
      </section>

      <aside>
        <h3>热门标签</h3>
        <div className="tagrow">
          {tags.map((t) => (
            <button key={t.name} className="tag" onClick={() => applyFilter({ tag: t.name })}>
              {t.name}<span className="count">{t.questionCount}</span>
            </button>
          ))}
        </div>
      </aside>
    </div>
  );
}
