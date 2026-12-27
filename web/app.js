'use strict';

// ---------------- 全局状态
let DATA = null;
let HEALTH = null;
let activeTab = 'overview';

// ---------------- 工具
function esc(s) {
  return String(s == null ? '' : s).replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
}
function el(id) { return document.getElementById(id); }

// 秒 → "1天2小时3分"
function fmtDur(sec) {
  sec = Math.max(0, Math.round(sec));
  const d = Math.floor(sec / 86400);
  const h = Math.floor((sec % 86400) / 3600);
  const m = Math.floor((sec % 3600) / 60);
  const s = sec % 60;
  if (d > 0) return `${d}天${h}小时${m}分`;
  if (h > 0) return `${h}小时${m}分`;
  if (m > 0) return `${m}分${s}秒`;
  return `${s}秒`;
}

function countdownSpan(tsMs, cls) {
  if (!tsMs) return `<span class="countdown ok">时间待定</span>`;
  const left = tsMs - Date.now();
  const extra = cls || (left < 3600e3 ? '' : left < 86400e3 ? 'soon' : 'ok');
  return `<span class="countdown ${extra}" data-end-ms="${tsMs}">${left < 0 ? '已截止' : fmtDur(left / 1000)}</span>`;
}

// 每秒刷新倒计时
function liveTick() {
  const now = Date.now();
  document.querySelectorAll('[data-end-ms]').forEach(n => {
    const ts = Number(n.getAttribute('data-end-ms'));
    const left = ts - now;
    const cls = left < 3600e3 ? '' : left < 86400e3 ? 'soon' : 'ok';
    n.className = 'countdown ' + cls;
    n.textContent = left < 0 ? '已截止' : fmtDur(left / 1000);
  });
}

function toast(msg) {
  const t = el('toast');
  t.textContent = msg;
  t.classList.add('show');
  clearTimeout(t._h);
  t._h = setTimeout(() => t.classList.remove('show'), 2600);
}

function setBusy(busy) {
  el('btnRefresh').classList.toggle('spin', busy);
  el('btnRefresh').disabled = busy;
}

// ---------------- 数据获取
const sleep = ms => new Promise(r => setTimeout(r, ms));

async function loadHealth() {
  try {
    const r = await fetch('/api/health', { cache: 'no-store' });
    HEALTH = await r.json();
  } catch (e) {
    HEALTH = null;
  }
}

async function loadCache() {
  el('loading').hidden = false;
  try {
    const [r, _h] = await Promise.all([
      fetch('/api/all', { cache: 'no-store' }),
      loadHealth(),
    ]);
    DATA = await r.json();
    render();
  } catch (e) {
    el('loading').innerHTML = `<div class="empty"><span class="big">⚠️</span>无法连接服务<br>请确认电脑端「校园助手」已启动</div>`;
  } finally {
    el('loading').hidden = true;
  }
}

function setOverlayText(s, sub) {
  el('overlay-text').innerHTML = esc(s) + (sub ? '<br><small>' + esc(sub) + '</small>' : '');
}

async function refresh() {
  setBusy(true);
  el('overlay').hidden = false;
  setOverlayText('正在启动刷新…');
  try {
    const r = await fetch('/api/refresh', { method: 'POST', cache: 'no-store' });
    const start = await r.json();
    if (!start.ok) throw new Error(start.error || '无法启动刷新');
    await pollRefresh();
  } catch (e) {
    el('overlay').hidden = true;
    setBusy(false);
    toast('刷新失败：' + (e.message || e));
  }
}

async function pollRefresh() {
  for (;;) {
    await sleep(2000);
    let h;
    try {
      h = await (await fetch('/api/health', { cache: 'no-store' })).json();
    } catch (e) {
      continue;
    }
    const rf = h.refresh || {};
    if (rf.running) {
      setOverlayText(rf.stage || '抓取中…', '约 1~3 分钟；若提示扫码请看向电脑屏幕');
      continue;
    }
    if (rf.error) {
      setOverlayText('刷新失败', rf.error);
      await sleep(1500);
      el('overlay').hidden = true;
      setBusy(false);
      toast('刷新失败：' + rf.error);
    } else {
      setOverlayText('刷新完成，正在读取数据…');
      await loadCache();
      el('overlay').hidden = true;
      setBusy(false);
      toast('刷新完成');
    }
    return;
  }
}

// ---------------- 渲染
function render() {
  const d = DATA || {};
  const p = d.profile || {};
  const name = p.name || (p.dreamspace_user && p.dreamspace_user.name) || '未登录';
  el('uname').textContent = name;
  el('avatar').textContent = (name || '?').trim().charAt(0) || '?';
  el('uschool').textContent = p.school || (d.dreamspace && d.dreamspace.user && '到梦空间 ' + d.dreamspace.user.name) || '—';
  el('stamp').textContent = (d.cache_used ? '缓存 · ' : '') + (d.generated_at || '');

  renderOverview(d);
  renderXuexitong(d);
  renderDreamspace(d);
  showTab(activeTab);
}

function errNotes(d) {
  const errs = (d && d.errors) || [];
  if (!errs.length) return '';
  return `<div class="err-note">⚠️ ${errs.map(esc).join('；')}</div>`;
}

function loginBanner() {
  const lg = HEALTH && HEALTH.login;
  if (!lg) return '';
  const missing = [];
  if (lg.xuexitong && lg.xuexitong.logged_in === false) missing.push('学习通');
  if (lg.dreamspace && lg.dreamspace.logged_in === false) missing.push('到梦空间');
  if (!missing.length) return '';
  return `<div class="err-note" style="margin-top:12px">🔑 ${missing.join('、')}未登录：点刷新后<b>电脑端会弹出浏览器二维码</b>，请到电脑上扫码登录一次。</div>`;
}

function renderOverview(d) {
  const s = d.summary || {};
  const cards = [];
  const tasks = s.tasks_unexpired || 0;
  const open = s.activities_open || 0;
  const up = s.activities_upcoming || 0;
  const unf = s.courses_unfinished || 0;
  cards.push(`<div class="stat"><div class="num">${tasks}</div><div class="label">待办作业/考试</div></div>`);
  cards.push(`<div class="stat green"><div class="num">${open}</div><div class="label">报名中活动</div></div>`);
  cards.push(`<div class="stat amber"><div class="num">${up}</div><div class="label">即将开始报名</div></div>`);
  cards.push(`<div class="stat red"><div class="num">${unf}</div><div class="label">未完成课程</div></div>`);

  let soon = '';
  const st = s.soonest_task;
  const ac = s.soonest_activity_close;
  if (st) {
    const ts = st.deadline_ts ? st.deadline_ts * 1000 : null;
    soon += `<div class="item"><div class="item-top"><div class="item-title">📚 ${esc(st.title)}</div>${countdownSpan(ts)}</div><div class="item-meta">${esc(st.course)} · ${esc(st.type || '')} · 截止 ${esc(st.deadline || '')}</div></div>`;
  }
  if (ac) {
    const ts = ac.join_end_time ? new Date(ac.join_end_time).getTime() : null;
    soon += `<div class="item"><div class="item-top"><div class="item-title">🎪 ${esc(ac.name)}</div>${countdownSpan(ts)}</div><div class="item-meta">报名截止 ${esc(ac.join_end_time || '')}</div></div>`;
  }
  const soonCard = soon
    ? `<div class="card"><h2>⏰ 最近截止</h2>${soon}</div>`
    : `<div class="card"><h2>⏰ 最近截止</h2><div class="empty">暂无进行中的截止项</div></div>`;

  el('pane-overview').innerHTML =
    `${loginBanner()}<div class="stat-grid">${cards.join('')}</div>${soonCard}${errNotes(d)}`;
}

function renderXuexitong(d) {
  const xt = d.xuexitong;
  if (!xt) {
    el('pane-xuexitong').innerHTML = `<div class="empty"><span class="big">📚</span>暂无学习通数据<br>请在「概览」页点右上角刷新抓取</div>`;
    return;
  }
  const ts = xt.tasks || {};
  const unexpired = ts.unexpired || [];
  const expired = ts.expired || [];
  const courses = xt.courses || [];
  const tt = xt.timetable || {};
  const prof = xt.profile || {};

  // 课表
  let timetable = '';
  const days = tt.days || [];
  if (days.length) {
    const rows = days.map(day => {
      const cs = (day.courses || []).map(c =>
        `<div class="course-chip" style="background:${esc(c.color || '#2f6bff')}"><span>${esc(c.name)}${c.room && c.room !== '无' ? ' · ' + esc(c.room) : ''}</span><span class="tm">${esc(c.start_time || '')}</span></div>`
      ).join('');
      return `<div class="day-row"><div class="day-label"><div class="wd">${esc(day.weekday)}</div><div class="dt">${esc(day.date || '')}</div></div><div class="day-courses">${cs || '<span class="day-empty">无课</span>'}</div></div>`;
    }).join('');
    timetable = `<div class="card"><h2>📅 本周课表 <span class="badge blue">${esc(tt.semester || '')} · 第${esc(tt.week || '?')}周</span></h2><div class="timetable">${rows}</div></div>`;
  }

  // 待办任务
  let tasksHtml = '';
  if (unexpired.length) {
    tasksHtml = unexpired.map(t => {
      const tsMs = t.deadline_ts ? t.deadline_ts * 1000 : null;
      const typeTag = t.type === '考试' ? '<span class="tag red">考试</span>' : '<span class="tag blue">作业</span>';
      const status = t.status ? `<span class="tag gray">${esc(t.status)}</span>` : '';
      return `<div class="item"><div class="item-top"><div class="item-title">${esc(t.title)}</div>${countdownSpan(tsMs)}</div><div class="item-meta">${typeTag} ${status} ${esc(t.course)} · 截止 ${esc(t.deadline || t.deadline_text || '')}</div></div>`;
    }).join('');
  } else {
    tasksHtml = '<div class="empty">🎉 暂无未过期任务</div>';
  }

  // 课程进度
  const courseRows = courses.slice(0, 20).map(c => {
    const pct = c.percent == null ? 0 : c.percent;
    const done = pct >= 100;
    return `<div class="item"><div class="item-top"><div class="item-title">${esc(c.name)}</div>${done ? '<span class="tag green">已完成</span>' : `<span class="tag amber">${pct}%</span>`}</div>${c.teacher ? `<div class="item-meta">${esc(c.teacher)} · ${esc(c.progress || '')}</div>` : `<div class="item-meta">${esc(c.progress || '')}</div>`}<div class="progress ${done ? 'done' : ''}"><i style="width:${Math.min(100, pct)}%"></i></div></div>`;
  }).join('');

  const expiredHtml = expired.length
    ? `<div class="card"><h2>🗂️ 已过期 <span class="badge gray">${expired.length}</span></h2>${expired.slice(0, 8).map(t => `<div class="item"><div class="item-title" style="color:var(--muted)">${esc(t.title)}</div><div class="item-meta">${esc(t.course)} · 截止 ${esc(t.deadline || '')}</div></div>`).join('')}</div>`
    : '';

  el('pane-xuexitong').innerHTML =
    (timetable || '') +
    `<div class="card"><h2>✅ 待办 <span class="badge ${unexpired.length ? 'red' : 'green'}">${unexpired.length}</span></h2>${tasksHtml}</div>` +
    `<div class="card"><h2>📖 课程进度 <span class="badge blue">${courses.length} 门</span></h2>${courseRows || '<div class="empty">暂无课程</div>'}</div>` +
    expiredHtml;
}

function renderDreamspace(d) {
  const ds = d.dreamspace;
  if (!ds) {
    el('pane-dreamspace').innerHTML = `<div class="empty"><span class="big">🎪</span>暂无到梦空间数据<br>请在「概览」页点右上角刷新抓取</div>`;
    return;
  }
  const followed = ds.followed || [];
  const joined = ds.joined || [];
  const openItems = followed.filter(a => (a.registration || {}).status_code === 'open')
    .sort((a, b) => ((a.registration || {}).end_ts || 0) - ((b.registration || {}).end_ts || 0));
  const upcomingItems = followed.filter(a => (a.registration || {}).status_code === 'upcoming')
    .sort((a, b) => ((a.registration || {}).start_ts || 0) - ((b.registration || {}).start_ts || 0));

  const actRow = a => {
    const reg = a.registration || {};
    const tsMs = reg.end_ts || (reg.status_code === 'upcoming' ? reg.start_ts : null);
    const tag = reg.status === '报名中' ? '<span class="tag green">报名中</span>'
      : reg.status === '未开始' ? '<span class="tag amber">未开始</span>'
      : reg.status === '已结束' ? '<span class="tag gray">已结束</span>'
      : (reg.status ? `<span class="tag gray">${esc(reg.status)}</span>` : '');
    return `<div class="item"><div class="item-top"><div class="item-title">${esc(a.name)}</div>${countdownSpan(tsMs)}</div><div class="item-meta">${tag} ${esc(a.credit_text || a.credit_summary || '')} · ${esc(a.location || '')}<br>报名：${esc(reg.time_text || reg.start_text + ' ~ ' + reg.end_text || '')}</div></div>`;
  };

  const openHtml = openItems.length
    ? openItems.map(actRow).join('')
    : '<div class="empty">暂无报名中活动</div>';

  const upcomingHtml = upcomingItems.length
    ? upcomingItems.map(actRow).join('')
    : '<div class="empty">暂无即将开始报名的活动</div>';

  const joinedHtml = joined.length
    ? joined.slice(0, 20).map(a => {
        const st = a.activity_status === '报名中' ? '<span class="tag green">报名中</span>'
          : a.activity_status === '已结束' ? '<span class="tag gray">已结束</span>'
          : `<span class="tag blue">${esc(a.activity_status || '')}</span>`;
        return `<div class="item"><div class="item-top"><div class="item-title">${esc(a.name)}</div>${st}</div><div class="item-meta">${esc(a.credit_text || '')} · ${esc(a.location || '')}<br>${esc(a.time_text || '')}</div></div>`;
      }).join('')
    : '<div class="empty">暂无已报名活动</div>';

  el('pane-dreamspace').innerHTML =
    `<div class="card"><h2>🔥 报名中 <span class="badge green">${openItems.length}</span></h2>${openHtml}</div>` +
    `<div class="card"><h2>⏳ 即将开始报名 <span class="badge amber">${upcomingItems.length}</span></h2>${upcomingHtml}</div>` +
    `<div class="card"><h2>✅ 我报名的 <span class="badge blue">${joined.length}</span></h2>${joinedHtml}</div>` +
    errNotes(d);
}

// ---------------- 标签切换
function showTab(tab) {
  activeTab = tab;
  ['overview', 'xuexitong', 'dreamspace'].forEach(t => {
    el('pane-' + t).hidden = t !== tab;
  });
  document.querySelectorAll('.tab').forEach(b => b.classList.toggle('active', b.dataset.tab === tab));
}

// ---------------- 初始化
function init() {
  document.querySelectorAll('.tab').forEach(b => {
    b.addEventListener('click', () => showTab(b.dataset.tab));
  });
  el('btnRefresh').addEventListener('click', refresh);
  el('subtitle').textContent = '学习通 · 到梦空间';

  if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('/sw.js').catch(() => {});
  }
  setInterval(liveTick, 1000);
  loadCache();
}

document.addEventListener('DOMContentLoaded', init);
