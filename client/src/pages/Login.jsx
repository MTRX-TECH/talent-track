import React, { useState, useEffect, useContext } from 'react';
import { Shield, Building, UserCheck, GraduationCap, Users, LogIn, Sparkles, ChevronRight, Lock, BookOpen, Heart } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { apiFetch, setToken } from '../services/api';
import { ToastContext } from '../App';
import TeamInfoModal from '../components/TeamInfoModal';
import InstitutionOnboardingModal from '../components/InstitutionOnboardingModal';
import ResetPasswordModal from '../components/ResetPasswordModal';
import SystemDiagnosticsModal from '../components/SystemDiagnosticsModal';

const PORTALS = [
  {
    id: 'admin',
    label: 'Administration',
    roles: [
      { id: 'superadmin', label: 'Super Admin', icon: Shield,    desc: 'Platform level' },
      { id: 'admin',      label: 'Admin',       icon: Building,  desc: 'Institution' },
      { id: 'hod',        label: 'HOD',         icon: UserCheck, desc: 'Department head' }
    ]
  },
  {
    id: 'academics',
    label: 'Academics',
    roles: [
      { id: 'mentor',  label: 'Mentor',  icon: Users,         desc: 'Student guide' },
      { id: 'faculty', label: 'Faculty', icon: BookOpen,      desc: 'Class materials' },
      { id: 'student', label: 'Student', icon: GraduationCap, desc: 'Learner portal' }
    ]
  },
  {
    id: 'family',
    label: 'Family',
    roles: [
      { id: 'parent', label: 'Parent', icon: Heart, desc: 'Monitor progress' }
    ]
  }
];

export default function Login() {
  const [portal, setPortal]   = useState('admin');
  const [role, setRole]       = useState('superadmin');
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError]     = useState('');
  const [showInfo, setShowInfo] = useState(false);
  const [showOnboarding, setShowOnboarding] = useState(false);
  const [showResetPassword, setShowResetPassword] = useState(false);
  const [showDiagnostics, setShowDiagnostics] = useState(false);
  const { addToast }          = useContext(ToastContext);
  const navigate              = useNavigate();

  const handleRoleSelect = (r) => {
    setRole(r);
    setError('');
    document.documentElement.setAttribute('data-role', r);
    setUsername('');
    setPassword('');
  };

  useEffect(() => {
    document.documentElement.setAttribute('data-role', role);
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const data = await apiFetch('/auth/login', {
        method: 'POST',
        body: JSON.stringify({ username, password })
      });
      if (data.success && data.token) {
        setToken(data.token);
        localStorage.setItem('talenttrack_user', JSON.stringify(data.user));
        addToast('success', 'Welcome back!', `Signed in as ${data.user.name}`);
        navigate(`/${data.user.role}`);
      }
    } catch (err) {
      setError(err.message || 'Invalid credentials. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const activePortal = PORTALS.find(p => p.id === portal) || PORTALS[0];

  const handlePortalSelect = (portalId) => {
    setPortal(portalId);
    const nextPortal = PORTALS.find(p => p.id === portalId);
    if (nextPortal && nextPortal.roles.length > 0) {
      handleRoleSelect(nextPortal.roles[0].id);
    }
  };

  return (
    <div className="login-wrapper">
      <div className="glass-card-login animate-fadein" style={{ position: 'relative', zIndex: 2 }}>
        {/* Logo */}
        <div className="login-logo">T</div>
        <h1 className="login-brand-title">TalentTrack</h1>
        <p className="login-subtitle">Enterprise Campus Management & Placement Intelligence Platform</p>

        {/* 3-Portal Segmented Switcher */}
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(3, 1fr)',
          gap: '6px',
          padding: '4px',
          background: 'rgba(255,255,255,0.04)',
          border: '1px solid var(--card-border)',
          borderRadius: '12px',
          marginBottom: '14px'
        }}>
          {PORTALS.map(p => (
            <button
              key={p.id}
              type="button"
              onClick={() => handlePortalSelect(p.id)}
              style={{
                padding: '8px 10px',
                borderRadius: '9px',
                border: 'none',
                cursor: 'pointer',
                fontSize: '0.78rem',
                fontWeight: portal === p.id ? '700' : '500',
                background: portal === p.id ? 'var(--role-primary)' : 'transparent',
                color: portal === p.id ? '#fff' : 'var(--text-muted)',
                transition: 'all 0.2s ease'
              }}
            >
              {p.label}
            </button>
          ))}
        </div>

        {/* Compact Role Pills for Active Portal */}
        <div style={{
          display: 'grid',
          gridTemplateColumns: `repeat(${activePortal.roles.length}, 1fr)`,
          gap: '8px',
          marginBottom: '22px'
        }}>
          {activePortal.roles.map(r => {
            const Icon = r.icon;
            return (
              <button
                key={r.id}
                type="button"
                className={`role-tab ${role === r.id ? 'active' : ''}`}
                onClick={() => handleRoleSelect(r.id)}
                style={{ padding: '10px 8px' }}
              >
                <Icon size={16} />
                <span>{r.label}</span>
                <span style={{ fontSize: '0.62rem', opacity: 0.7 }}>{r.desc}</span>
              </button>
            );
          })}
        </div>



        {/* Error */}
        {error && (
          <div className="error-alert">
            <Lock size={14} /> {error}
          </div>
        )}

        {/* Form */}
        <form onSubmit={handleSubmit}>
          <div className="input-group">
            <label className="input-label">{role.toUpperCase()} Username or Email</label>
            <input
              type="text" value={username}
              onChange={e => setUsername(e.target.value)} required
              placeholder="Enter username..."
            />
          </div>
          <div className="input-group">
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '6px' }}>
              <label className="input-label" style={{ margin: 0 }}>Account Password</label>
              <span 
                style={{ fontSize: '0.72rem', color: 'var(--role-primary)', cursor: 'pointer', fontWeight: '500' }}
                onClick={() => setShowResetPassword(true)}
              >
                Forgot Password?
              </span>
            </div>
            <input
              type="password" value={password}
              onChange={e => setPassword(e.target.value)} required
              placeholder="Enter password..."
            />
          </div>
          <button type="submit" className="btn btn-primary btn-block btn-lg" disabled={loading}>
            {loading ? (
              <><div className="spinner" style={{ width: '18px', height: '18px', borderWidth: '2px' }} /> Signing In...</>
            ) : (
              <><LogIn size={16} /> Sign In to Enterprise Portal</>
            )}
          </button>
        </form>

        {role === 'admin' && (
          <div style={{ marginTop: '16px' }}>
            <button className="btn btn-outline btn-block" onClick={() => setShowOnboarding(true)}>
              <Sparkles size={16} style={{ color: 'var(--color-purple)' }} /> Onboard Institution (Payment & Setup)
            </button>
          </div>
        )}

        <div style={{ marginTop: '20px', textAlign: 'center', fontSize: '0.72rem', color: 'var(--text-faint)' }}>
          Protected by Multi-Tenant Zero-Trust JWT Authentication
          <br />
          <strong style={{ color: 'var(--text-muted)' }}>MTRX TECH</strong> · Enterprise Edition<br />
          <span style={{ cursor: 'pointer', textDecoration: 'underline' }} onClick={() => setShowInfo(true)}>About Team</span> · <span style={{ cursor: 'pointer', textDecoration: 'underline' }} onClick={() => setShowDiagnostics(true)}>System Diagnostics</span>
        </div>
      </div>
      <TeamInfoModal isOpen={showInfo} onClose={() => setShowInfo(false)} />
      <InstitutionOnboardingModal isOpen={showOnboarding} onClose={() => setShowOnboarding(false)} />
      <ResetPasswordModal isOpen={showResetPassword} onClose={() => setShowResetPassword(false)} addToast={addToast} />
      <SystemDiagnosticsModal isOpen={showDiagnostics} onClose={() => setShowDiagnostics(false)} />
    </div>
  );
}
