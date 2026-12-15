import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { api, errorMessage } from '../api';
import { useAuth } from '../auth';
import { MarkdownEditor, MARKDOWN_MAX_LENGTH } from '../markdown';

export function AskPage() {
  const { me } = useAuth();
  const navigate = useNavigate();
  const [title, setTitle] = useState('');
  const [body, setBody] = useState('');
  const [tags, setTags] = useState('');
  const [courseId, setCourseId] = useState<string>('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const bodyTooLong = body.length > MARKDOWN_MAX_LENGTH;

  const submit = async () => {
    setError('');
    // 前端长度边界（验收标准⑦）：超长直接拦截，不发请求
    if (bodyTooLong) {
      setError(`正文超过 ${MARKDOWN_MAX_LENGTH} 字符上限，请精简后提交。`);
      return;
    }
    setSubmitting(true);
    try {
      const { id } = await api.ask({
        courseId: courseId ? Number(courseId) : undefined,
        title,
        body,
        tags: tags.split(/[,，\s]+/).filter(Boolean),
      });
      navigate(`/questions/${id}`);
    } catch (e) {
      setError(errorMessage(e, '发布失败，请稍后重试'));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="form-page">
      <h1>提出一个问题</h1>
      <label>标题（10–150 字，尽量具体）
        <input value={title} maxLength={150} onChange={(e) => setTitle(e.target.value)} />
      </label>
      <MarkdownEditor
        value={body}
        onChange={setBody}
        rows={12}
        placeholder="至少 20 字：说明你尝试过什么、卡在哪里。支持 Markdown。"
      />
      <label>标签（1–5 个，用空格或逗号分隔）
        <input value={tags} onChange={(e) => setTags(e.target.value)} placeholder="数据结构 红黑树" />
      </label>
      <label>所属课程（可选）
        <select value={courseId} onChange={(e) => setCourseId(e.target.value)}>
          <option value="">不关联课程</option>
          {me?.courses.map((c) => <option key={c.id} value={c.id}>{c.code} {c.name}</option>)}
        </select>
      </label>
      {error && <p className="error" role="alert">{error}</p>}
      <button className="primary" disabled={submitting || bodyTooLong} onClick={() => void submit()}>
        {submitting ? '发布中…' : '发布问题'}
      </button>
    </div>
  );
}
