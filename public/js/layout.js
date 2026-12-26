import { apiFetch, esc, signOut } from './api.js';

export function initTheme() {
  const theme = localStorage.getItem('tt_theme') || 'dark';
  document.documentElement.setAttribute('data-theme', theme);
  return theme;
}

export function toggleTheme() {
  const cur = document.documentElement.getAttribute('data-theme') || 'dark';
  const next = cur === 'dark' ? 'light' : 'dark';
  document.documentElement.setAttribute('data-theme', next);
  localStorage.setItem('tt_theme', next);
  return next;
}

export function showToast(type, title, message, duration = 4000) {
  let container = document.getElementById('tt-toast-container');
  if (!container) {
    container = document.createElement('div');
    container.id = 'tt-toast-container';
    container.className = 'toast-container';
    document.body.appendChild(container);
  }
  const icons = { success: '✓', error: '✕', warning: '⚠', info: 'ℹ' };
  const el = document.createElement('div');
  el.className = `toast toast-${type}`;
  el.innerHTML = `
    <div class="toast-icon">${icons[type] || 'ℹ'}</div>
    <div class="toast-content">
      ${title ? `<div class="toast-title">${esc(title)}</div>` : ''}
      ${message ? `<div class="toast-message">${esc(message)}</div>` : ''}
    </div>
    <button class="toast-close" aria-label="Close">✕</button>
  `;
  el.querySelector('.toast-close').onclick = () => el.remove();
  container.appendChild(el);
  setTimeout(() => el.remove(), duration);
}

export function refreshIcons() {
  if (window.lucide && typeof window.lucide.createIcons === 'function') {
    window.lucide.createIcons();
  }
}

export function openTeamModal() {
  const existing = document.getElementById('tt-team-modal');
  if (existing) existing.remove();
  const modal = document.createElement('div');
  modal.id = 'tt-team-modal';
  modal.className = 'modal-overlay';
  modal.style.cssText = 'z-index:9999;background:rgba(4,6,14,0.85);backdrop-filter:blur(12px);';
  modal.innerHTML = `
    <div class="modal-card animate-slideup" style="padding:0;overflow:hidden;background:#0d0e1a;border-radius:20px;border:1px solid rgba(255,255,255,0.12);box-shadow:0 24px 64px rgba(0,0,0,0.85);max-width:500px;">
      <div style="background:linear-gradient(135deg,#0f172a 0%,#1e1b4b 100%);padding:28px 24px;position:relative;border-bottom:1px solid rgba(255,255,255,0.08);">
        <button id="tt-team-close" class="icon-btn" style="position:absolute;top:16px;right:16px;color:#cbd5e1;background:rgba(255,255,255,0.08);border:1px solid rgba(255,255,255,0.14);">✕</button>
        <h2 style="color:#fff;margin:0;font-size:1.5rem;font-weight:800;">TalentTrack <span style="color:#818cf8;">Enterprise</span></h2>
        <p style="color:rgba(255,255,255,0.72);font-size:0.86rem;margin:6px 0 0;">Ultra-Premium SaaS Student Management</p>
      </div>
      <div style="padding:24px;background:#0d0e1a;color:#f8fafc;max-height:70vh;overflow-y:auto;display:flex;flex-direction:column;gap:14px;">
        <div style="font-size:0.72rem;color:#94a3b8;font-weight:800;letter-spacing:0.1em;">EXECUTIVE LEADERSHIP</div>
        <div style="padding:14px 16px;background:#13172b;border-radius:14px;border:1px solid rgba(255,255,255,0.1);">
          <div style="font-weight:800;font-size:1rem;color:#f8fafc;">MARAPATHRAN V</div>
          <div style="font-size:0.8rem;color:#c084fc;font-weight:600;">Founder &amp; Chief Executive Officer · MTRX TECH</div>
        </div>
        <div style="font-size:0.72rem;color:#94a3b8;font-weight:800;letter-spacing:0.1em;">PRODUCT &amp; ADVISORY</div>
        <div style="padding:14px 16px;background:#13172b;border-radius:14px;border:1px solid rgba(255,255,255,0.1);">
          <div style="font-weight:800;font-size:1rem;color:#f8fafc;">DURGA MIKILA S.V</div>
          <div style="font-size:0.8rem;color:#38bdf8;font-weight:600;">Product Lead &amp; Advisor · Product Strategy &amp; Financial Advisory</div>
        </div>
        <div style="font-size:0.72rem;color:#94a3b8;font-weight:800;letter-spacing:0.1em;">CORE ENGINEERING TEAM</div>
        <div style="padding:12px 16px;background:#13172b;border-radius:12px;border:1px solid rgba(255,255,255,0.08);display:flex;justify-content:space-between;align-items:center;">
          <span style="font-weight:700;color:#f8fafc;">MURUGAN S</span>
          <span style="font-size:0.7rem;font-weight:700;padding:4px 10px;background:rgba(99,102,241,0.18);color:#a5b4fc;border-radius:99px;">LEAD FULL-STACK ENGINEER</span>
        </div>
        <div style="padding:12px 16px;background:#13172b;border-radius:12px;border:1px solid rgba(255,255,255,0.08);display:flex;justify-content:space-between;align-items:center;">
          <span style="font-weight:700;color:#f8fafc;">SUNDHARESWARAN S.K</span>
          <span style="font-size:0.7rem;font-weight:700;padding:4px 10px;background:rgba(99,102,241,0.18);color:#a5b4fc;border-radius:99px;">SYSTEMS ARCHITECT</span>
        </div>
        <div style="text-align:center;padding:18px;background:#13172b;border-radius:14px;border:1px solid rgba(255,255,255,0.08);">
          <div style="font-size:0.7rem;color:#94a3b8;font-weight:800;letter-spacing:0.14em;">PROUDLY DEVELOPED AT</div>
          <div style="font-weight:900;color:#f8fafc;font-size:1.05rem;margin-top:4px;">RAMCO INSTITUTE OF TECHNOLOGY</div>
        </div>
      </div>
    </div>
  `;
  modal.onclick = () => modal.remove();
  modal.querySelector('.modal-card').onclick = e => e.stopPropagation();
  modal.querySelector('#tt-team-close').onclick = () => modal.remove();
  document.body.appendChild(modal);
}

export function mountDashboardShell({ user, portalTitle, navItems, activeTab, onTabChange }) {
  const app = document.getElementById('app');
  const initials = (user.name || 'U').split(' ').map(w => w[0]).slice(0, 2).join('').toUpperCase();

  app.innerHTML = `
    <div class="app-container">
      <div id="tt-sidebar-backdrop" class="mobile-sidebar-backdrop" style="display:none;"></div>
      <aside id="tt-sidebar" class="sidebar">
        <div class="sidebar-header">
          <div class="sidebar-brand-logo">T</div>
          <div style="min-width:0;flex:1;">
            <div class="sidebar-title">TalentTrack</div>
            <span class="badge badge-role" style="font-size:0.62rem;padding:2px 6px;margin-top:2px;">${esc((user.role || '').toUpperCase())}</span>
          </div>
        </div>
        <nav class="sidebar-nav" id="tt-sidebar-nav">
          ${navItems.map(item => item.section ? `<div class="sidebar-section-label">${esc(item.section)}</div>` : `
            <button class="nav-item ${item.id === activeTab ? 'active' : ''}" data-tab="${esc(item.id)}">
              <span class="nav-icon"><i data-lucide="${esc(item.icon || 'circle')}" style="width:16px;height:16px;"></i></span>
              <span class="nav-text">${esc(item.label)}</span>
            </button>
          `).join('')}
        </nav>
        <div class="sidebar-footer">
          <div class="user-chip">
            <div class="user-avatar">${esc(initials)}</div>
            <div class="user-details">
              <div class="user-name">${esc(user.name || user.username)}</div>
              <div style="font-size:0.72rem;color:var(--text-muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${esc(user.email || user.role)}</div>
            </div>
          </div>
          <button id="tt-about-btn" class="btn btn-ghost btn-sm" style="justify-content:flex-start;">
            <i data-lucide="info" style="width:14px;height:14px;"></i> About Team
          </button>
          <button id="tt-signout-btn" class="btn btn-ghost btn-sm" style="justify-content:flex-start;color:var(--color-red);">
            <i data-lucide="log-out" style="width:14px;height:14px;"></i> Sign Out
          </button>
        </div>
      </aside>
      <div class="main-wrapper">
        <header class="topbar">
          <div style="display:flex;align-items:center;gap:12px;">
            <button id="tt-mobile-menu" class="icon-btn mobile-topbar-toggle" aria-label="Menu">
              <i data-lucide="menu" style="width:18px;height:18px;"></i>
            </button>
            <div class="topbar-title">${esc(portalTitle)}</div>
          </div>
          <div class="topbar-actions">
            <button id="tt-theme-btn" class="icon-btn" title="Toggle Theme">
              <i data-lucide="sun" style="width:16px;height:16px;"></i>
            </button>
            <button id="tt-notif-btn" class="icon-btn" title="Notifications" style="position:relative;">
              <i data-lucide="bell" style="width:16px;height:16px;"></i>
            </button>
          </div>
        </header>
        <main id="tt-page-content" class="page-content"></main>
      </div>
    </div>
  `;

  const sidebar = document.getElementById('tt-sidebar');
  const backdrop = document.getElementById('tt-sidebar-backdrop');
  document.getElementById('tt-mobile-menu').onclick = () => {
    sidebar.classList.toggle('open');
    backdrop.style.display = sidebar.classList.contains('open') ? 'block' : 'none';
  };
  backdrop.onclick = () => {
    sidebar.classList.remove('open');
    backdrop.style.display = 'none';
  };

  document.getElementById('tt-theme-btn').onclick = () => toggleTheme();
  document.getElementById('tt-about-btn').onclick = () => openTeamModal();
  document.getElementById('tt-signout-btn').onclick = () => signOut();

  document.getElementById('tt-notif-btn').onclick = async () => {
    const existing = document.getElementById('tt-notif-panel');
    if (existing) { existing.remove(); return; }
    const panel = document.createElement('div');
    panel.id = 'tt-notif-panel';
    panel.className = 'notif-panel';
    panel.innerHTML = `<div class="notif-panel-header"><span>Notifications</span><button id="tt-notif-close" class="btn btn-ghost btn-sm">✕</button></div><div id="tt-notif-list" style="padding:16px;color:var(--text-muted);font-size:0.82rem;">Loading...</div>`;
    document.querySelector('.topbar-actions').appendChild(panel);
    panel.querySelector('#tt-notif-close').onclick = () => panel.remove();
    try {
      const res = await apiFetch('/notifications');
      const items = res.notifications || [];
      document.getElementById('tt-notif-list').innerHTML = items.length
        ? items.slice(0, 8).map(n => `<div class="notif-item"><div class="notif-dot-badge"></div><div><div class="notif-text">${esc(n.message || n.title)}</div><div class="notif-time">${new Date(n.createdAt).toLocaleString()}</div></div></div>`).join('')
        : '<div style="padding:12px;text-align:center;">No notifications</div>';
    } catch {
      document.getElementById('tt-notif-list').textContent = 'Could not load notifications.';
    }
  };

  document.querySelectorAll('#tt-sidebar-nav .nav-item').forEach(btn => {
    btn.onclick = () => {
      document.querySelectorAll('#tt-sidebar-nav .nav-item').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      sidebar.classList.remove('open');
      backdrop.style.display = 'none';
      onTabChange(btn.dataset.tab);
    };
  });

  refreshIcons();
  return document.getElementById('tt-page-content');
}
