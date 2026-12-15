import type { ReactNode } from 'react';

/**
 * 轻量 Markdown 渲染器（PB-42 实时预览）。
 *
 * 设计取舍：
 * - 不引入 marked / DOMPurify 等新依赖。项目是纯 React + TS + Vite，答辩现场可能离线，
 *   加依赖意味着 npm install 可能失败、构建变脆。这里用一个白名单解析器覆盖验收要求
 *   （粗体、斜体、行内代码、代码块、标题、链接），够用且零依赖。
 * - 安全：先把所有 HTML 元字符转义成文本，再在**转义后的文本**上做白名单替换，
 *   因此 `<script>alert(1)</script>` 只会显示成文字，绝不会变成可执行节点。
 *   链接只放行 http/https/mailto，杜绝 javascript: 伪协议。
 * - 与后端一致：后端用 safelist 渲染 bodyHtml，这里同样走"转义 + 白名单"，
 *   实时预览与最终渲染在验收要求覆盖的语法上口径相同。
 */

export const MARKDOWN_MAX_LENGTH = 30000;

function escapeHtml(raw: string): string {
  return raw
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

/** 只放行安全协议；其余协议一律降级为纯文本，不做成链接。 */
function safeHref(raw: string): string | undefined {
  const v = raw.trim().replace(/&amp;/g, '&');
  if (/^(https?:\/\/|mailto:)/i.test(v)) return v;
  return undefined;
}

/** 行内解析：输入必须是已转义文本。先抽代码段，再处理强调与链接。 */
function inline(escaped: string): string {
  const codeSpans: string[] = [];
  let text = escaped.replace(/`([^`]+)`/g, (_m, code: string) => {
    codeSpans.push(`<code>${code}</code>`);
    return `\u0000CODE${codeSpans.length - 1}\u0000`;
  });

  text = text
    .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
    .replace(/\*([^*]+)\*/g, '<em>$1</em>')
    .replace(/\[([^\]]+)\]\(([^)]+)\)/g, (m, label: string, url: string) => {
      const href = safeHref(url);
      return href ? `<a href="${href}" target="_blank" rel="noopener noreferrer">${label}</a>` : m;
    });

  return text.replace(/\u0000CODE(\d+)\u0000/g, (_m, i: string) => codeSpans[Number(i)]);
}

/** Markdown 源文 → 安全 HTML。仅用于实时预览，最终展示仍以后端 bodyHtml 为准。 */
export function renderMarkdown(source: string): string {
  if (!source) return '';
  const lines = escapeHtml(source.replace(/\r\n?/g, '\n')).split('\n');
  const out: string[] = [];
  let inCode = false;
  let codeBuf: string[] = [];

  const flushCode = () => {
    if (codeBuf.length) out.push(`<pre><code>${codeBuf.join('\n')}</code></pre>`);
    codeBuf = [];
  };

  for (const line of lines) {
    if (/^\s*```/.test(line)) {
      if (inCode) { flushCode(); inCode = false; } else { inCode = true; }
      continue;
    }
    if (inCode) { codeBuf.push(line); continue; }
    if (/^#{1,6}\s/.test(line)) {
      const level = line.match(/^#+/)?.[0].length ?? 1;
      out.push(`<h${level}>${inline(line.replace(/^#{1,6}\s+/, ''))}</h${level}>`);
      continue;
    }
    if (/^\s*$/.test(line)) { out.push('<br/>'); continue; }
    out.push(`<p>${inline(line)}</p>`);
  }
  if (inCode) flushCode();
  return out.join('');
}

/**
 * 编辑 + 实时预览并排组件。textarea 始终可见，右侧随输入即时刷新——
 * 这是验收标准「输入 `**粗体**` 与代码块，预览区实时渲染」的要求。
 */
export function MarkdownEditor({
  value, onChange, rows = 12, placeholder,
}: {
  value: string;
  onChange: (next: string) => void;
  rows?: number;
  placeholder?: string;
}): ReactNode {
  const tooLong = value.length > MARKDOWN_MAX_LENGTH;

  return (
    <div className="md-editor">
      <div className="md-panes">
        <textarea rows={rows} value={value} placeholder={placeholder}
                  onChange={(e) => onChange(e.target.value)} aria-label="Markdown 输入" />
        <div className="md-preview" aria-label="Markdown 实时预览"
             dangerouslySetInnerHTML={{ __html: renderMarkdown(value) }} />
      </div>
      <div className="md-foot">
        <span className="md-hint">支持 **粗体**、*斜体*、`代码`、``` 代码块、标题与链接</span>
        <span className={tooLong ? 'md-count over' : 'md-count'}>
          {value.length} / {MARKDOWN_MAX_LENGTH}
        </span>
      </div>
      {tooLong && (
        <p className="error" role="alert">正文超过 {MARKDOWN_MAX_LENGTH} 字符上限，请精简后提交。</p>
      )}
    </div>
  );
}
