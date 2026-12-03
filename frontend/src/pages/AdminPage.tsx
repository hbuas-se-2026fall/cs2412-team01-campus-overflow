import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api, errorMessage } from '../api';
import type { Role, UserView } from '../types';

/**
 * 管理页（PB-47 / #114）：
 *   ① 认证学生——列表按 verified 筛选，逐个完成校园身份认证；
 *   ② 创建教职工账号——助教 / 教师 / 管理员。
 *
 * 后端接口没有 age 之类的批量能力，`verify` 是单条的，所以这里只做单条操作，不做批量勾选——
 * 批量循环调用是前端自己实现的事务，中途失败会留下半完成状态，不如一条一条确认。
 *
 * 三条约束由后端把关，前端不做预判，让它们以中文提示回到操作人面前：
 *   - 不能改自己的角色（ID-1006）
 *   - 不能禁用自己（ID-1007）
 *   - 不能改课程教师的角色（ID-1013）
 * 前端拿不到「当前登录的是哪一行」，硬猜只会误伤，所以统一交给后端，`errors.ts` 已有中文文案。
 */

const ROLES: { value: Role; label: string }[] = [
  { value: 'TA', label: '助教' },
  { value: 'TEACHER', label: '教师' },
  { value: 'ADMIN', label: '管理员' },
];

const ROLE_LABEL: Record<string, string> = { STUDENT: '学生', TA: '助教', TEACHER: '教师', ADMIN: '管理员' };

const PAGE_SIZE = 20;

/** 日期只展示到分钟，管理后台不需要秒 */
function shortTime(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  const pad = (n: number) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`;
}

const EMPTY_FORM = {
  username: '', displayName: '', email: '', password: '', role: 'TA' as Role, college: '',
};

/** 与后端 CreateStaffRequest 上的 @NotBlank/@NotNull 一一对应，这里先拦一次。 */
function validateStaff(f: typeof EMPTY_FORM): string | null {
  if (!/^[A-Za-z0-9]{4,20}$/.test(f.username.trim())) return '工号应为 4–20 位字母或数字';
  if (f.displayName.trim().length < 2 || f.displayName.trim().length > 20) return '昵称需为 2–20 个字符';
  if (f.displayName.includes('@') || /\s/.test(f.displayName)) return '昵称不能包含 @ 或空格';
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(f.email.trim())) return '邮箱格式不正确';
  if (f.password.length < 8 || f.password.length > 64 || !/[A-Za-z]/.test(f.password) || !/\d/.test(f.password)) {
    return '密码需为 8–64 位，且同时包含字母和数字';
  }
  if (f.college.trim().length > 50) return '学院不超过 50 个字符';
  return null;
}

export function AdminPage() {
  const [verified, setVerified] = useState(false);
  const [page, setPage] = useState(1);
  const [rows, setRows] = useState<UserView[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [listError, setListError] = useState('');

  const [busyId, setBusyId] = useState<number | null>(null);
  const [notice, setNotice] = useState('');
  const [actionError, setActionError] = useState('');

  const [showCreate, setShowCreate] = useState(false);
  const [form, setForm] = useState({ ...EMPTY_FORM });
  const [formError, setFormError] = useState('');
  const [creating, setCreating] = useState(false);

  const load = () => {
    setLoading(true);
    setListError('');
    api.adminUsers(verified, page)
      .then((r) => {
        setRows(r.items);
        setTotal(r.total);
        // 认证后当前页可能空掉，自动回退一页，避免停在空白页
        if (r.items.length === 0 && page > 1) setPage((p) => Math.max(1, p - 1));
      })
      .catch((e) => {
        setRows([]);
        setTotal(0);
        setListError(errorMessage(e, '用户列表加载失败'));
      })
      .finally(() => setLoading(false));
  };

  // 依赖只放 verified/page：load 每次渲染都是新函数，放进去会死循环
  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [verified, page]);

  const pageCount = Math.max(1, Math.ceil(total / PAGE_SIZE));

  /** 每条操作走一遍同样的流程：置忙 → 调接口 → 重拉列表 → 给一句结果。 */
  const run = async (id: number, ok: string, action: () => Promise<void>) => {
    setBusyId(id);
    setNotice('');
    setActionError('');
    try {
      await action();
      setNotice(ok);
      load();
    } catch (e) {
      setActionError(errorMessage(e, '操作失败'));
    } finally {
      setBusyId(null);
    }
  };

  const verify = (u: UserView) =>
    run(u.id, `已认证：${u.displayName}`, () => api.verifyUser(u.id));

  const disable = (u: UserView) => {
    if (!window.confirm(`确定禁用「${u.displayName}」？该账号已登录的会话会立即失效。`)) return;
    run(u.id, `已禁用并强制下线：${u.displayName}`, () => api.disableUser(u.id));
  };

  const changeRole = (u: UserView, role: string) => {
    if (role === u.role) return;
    if (!window.confirm(`把「${u.displayName}」的角色从「${ROLE_LABEL[u.role] ?? u.role}」改为「${ROLE_LABEL[role] ?? role}」？`)) {
      return;
    }
    run(u.id, `已调整角色：${u.displayName} → ${ROLE_LABEL[role] ?? role}`, () => api.changeUserRole(u.id, role as Role));
  };

  const submitCreate = async () => {
    const bad = validateStaff(form);
    if (bad) {
      setFormError(bad);
      return;
    }
    setCreating(true);
    setFormError('');
    try {
      const r = await api.createStaff({
        username: form.username.trim(),
        displayName: form.displayName.trim(),
        email: form.email.trim(),
        password: form.password,
        role: form.role,
        college: form.college.trim() || undefined,
      });
      setShowCreate(false);
      setForm({ ...EMPTY_FORM });
      setNotice(`已创建${ROLE_LABEL[form.role]}账号：${form.displayName}（id ${r.id}）`);
      load();
    } catch (e) {
      setFormError(errorMessage(e, '创建失败，请检查填写内容'));
    } finally {
      setCreating(false);
    }
  };

  return (
    <div className="admin-page">
      <div className="admin-head">
        <div>
          <h1>管理</h1>
          <p className="muted">认证学生、创建教职工账号。学号/工号在这里只显示脱敏结果。</p>
        </div>
        <button className="primary" onClick={() => { setShowCreate(true); setFormError(''); }}>
          创建教职工账号
        </button>
      </div>

      <div className="admin-bar">
        <div className="tabs">
          <button className={verified ? '' : 'active'} onClick={() => { setVerified(false); setPage(1); }}>
            待认证
          </button>
          <button className={verified ? 'active' : ''} onClick={() => { setVerified(true); setPage(1); }}>
            已认证
          </button>
        </div>
        <span className="spacer" />
        <span className="muted">共 {total} 人</span>
      </div>

      {notice && <p className="success">{notice}</p>}
      {actionError && <p className="error">{actionError}</p>}
      {listError && <p className="error">{listError}</p>}

      {loading ? (
        <p className="muted">加载中…</p>
      ) : rows.length === 0 ? (
        <div className="empty">
          <p>{verified ? '还没有已认证的用户。' : '没有待认证的用户，全部处理完了。'}</p>
        </div>
      ) : (
        <table className="board">
          <thead>
            <tr>
              <th>学号 / 工号</th>
              <th>昵称</th>
              <th>角色</th>
              <th>学院 / 班级</th>
              <th>注册时间</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((u) => {
              const busy = busyId === u.id;
              return (
                <tr key={u.id}>
                  <td>{u.maskedUsername}</td>
                  <td>
                    {u.displayName}
                    {u.verified && <span className="verified" title="已认证">✔</span>}
                  </td>
                  <td>
                    <select
                      value={u.role}
                      disabled={busy}
                      onChange={(e) => changeRole(u, e.target.value)}
                    >
                      {Object.entries(ROLE_LABEL).map(([v, label]) => (
                        <option key={v} value={v}>{label}</option>
                      ))}
                    </select>
                  </td>
                  <td className="muted">{[u.college, u.className].filter(Boolean).join(' / ') || '—'}</td>
                  <td className="muted">{shortTime(u.createdAt)}</td>
                  <td>
                    <div className="actions">
                      {!u.verified && (
                        <button className="primary" disabled={busy} onClick={() => verify(u)}>
                          {busy ? '处理中…' : '认证'}
                        </button>
                      )}
                      <button className="danger" disabled={busy} onClick={() => disable(u)}>
                        禁用
                      </button>
                    </div>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      )}

      {pageCount > 1 && (
        <div className="admin-pager">
          <button disabled={page <= 1} onClick={() => setPage((p) => p - 1)}>上一页</button>
          <span className="muted">第 {page} / {pageCount} 页</span>
          <button disabled={page >= pageCount} onClick={() => setPage((p) => p + 1)}>下一页</button>
        </div>
      )}

      {showCreate && (
        <div className="modal-overlay" onClick={() => !creating && setShowCreate(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h3>创建教职工账号</h3>
            <p className="muted">学生账号请让学生自己用登录页的「注册」创建，这里只建教职工。</p>
            <div className="form-page">
              <label>工号（4–20 位字母或数字）
                <input value={form.username} maxLength={20}
                       onChange={(e) => setForm({ ...form, username: e.target.value })} />
              </label>
              <label>昵称（2–20 字，不含 @ 与空格）
                <input value={form.displayName} maxLength={20}
                       onChange={(e) => setForm({ ...form, displayName: e.target.value })} />
              </label>
              <label>邮箱
                <input type="email" value={form.email}
                       onChange={(e) => setForm({ ...form, email: e.target.value })} />
              </label>
              <label>初始密码（8–64 位，含字母与数字）
                <input type="password" value={form.password} maxLength={64} autoComplete="new-password"
                       onChange={(e) => setForm({ ...form, password: e.target.value })} />
              </label>
              <label>角色
                <select value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value as Role })}>
                  {ROLES.map((r) => <option key={r.value} value={r.value}>{r.label}</option>)}
                </select>
              </label>
              <label>学院（可留空，≤50 字）
                <input value={form.college} maxLength={50}
                       onChange={(e) => setForm({ ...form, college: e.target.value })} />
              </label>
              {formError && <p className="error">{formError}</p>}
              <div className="actions">
                <button disabled={creating} onClick={() => setShowCreate(false)}>取消</button>
                <button className="primary" disabled={creating} onClick={submitCreate}>
                  {creating ? '创建中…' : '创建'}
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      <p className="muted admin-foot">
        禁用会立刻让该用户的已登录会话失效；角色调整对下次登录生效。返回 <Link to="/">问题列表</Link>
      </p>
    </div>
  );
}
