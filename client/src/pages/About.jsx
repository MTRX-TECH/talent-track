import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, Star, GraduationCap, Shield, Zap, Award, CheckCircle } from 'lucide-react';

export default function About() {
  const navigate = useNavigate();

  return (
    <div style={{
      minHeight: '100vh',
      background: 'radial-gradient(circle at 50% 15%, rgba(20, 184, 166, 0.08) 0%, #070810 55%)',
      color: '#f8fafc',
      fontFamily: "'Inter', system-ui, -apple-system, sans-serif",
      padding: '32px 24px 64px',
    }}>
      <div style={{ maxWidth: '860px', margin: '0 auto' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '36px' }}>
          <button
            onClick={() => navigate('/')}
            style={{
              display: 'inline-flex', alignItems: 'center', gap: '8px',
              padding: '8px 14px', borderRadius: '8px',
              border: '1px solid rgba(255,255,255,0.14)', background: '#111326',
              color: '#f8fafc', fontSize: '0.85rem', fontWeight: '600', cursor: 'pointer',
            }}
          >
            <ArrowLeft size={16} /> Back to Home
          </button>
          <button
            onClick={() => navigate('/login')}
            style={{
              padding: '8px 18px', borderRadius: '8px', border: 'none',
              background: '#14b8a6', color: '#070810', fontSize: '0.85rem', fontWeight: '700', cursor: 'pointer',
            }}
          >
            Sign in
          </button>
        </div>

        {/* What is TalentTrack */}
        <section style={{
          background: '#111326',
          border: '1px solid rgba(255,255,255,0.1)',
          borderRadius: '16px',
          padding: '32px',
          marginBottom: '28px',
        }}>
          <div style={{ fontSize: '0.75rem', fontWeight: '700', color: '#2dd4bf', letterSpacing: '0.08em', textTransform: 'uppercase', marginBottom: '8px' }}>
            Platform Overview
          </div>
          <h1 style={{ fontSize: 'clamp(1.75rem, 3vw, 2.3rem)', fontWeight: '800', color: '#f8fafc', marginBottom: '14px', fontFamily: "'Syne', 'Inter', sans-serif" }}>
            What is TalentTrack?
          </h1>
          <p style={{ fontSize: '0.96rem', lineHeight: 1.7, color: '#cbd5e1', marginBottom: '22px' }}>
            <strong style={{ color: '#f8fafc' }}>TalentTrack Enterprise</strong> is a multi-tenant SaaS campus, academic milestone, and placement intelligence platform developed by <strong style={{ color: '#2dd4bf' }}>MTRX TECH</strong>. It unifies students, faculty, mentors, HODs, administrators, and parents around one verified student record—connecting daily class learning, verified milestones, assessments, AI career tools, and campus placement drives.
          </p>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '12px' }}>
            {[
              '7 Role-Based Portals & Multi-Tenant Isolation',
              'AI Topic Matching & ATS Resume Scoring',
              'Verified Milestones, Badges & QR Certificates',
              'End-to-End Placement Drives & Parent Updates',
            ].map((item) => (
              <div key={item} style={{
                display: 'flex', alignItems: 'center', gap: '10px',
                padding: '12px 14px', borderRadius: '10px',
                background: '#0d0e1a', border: '1px solid rgba(255,255,255,0.08)',
                fontSize: '0.84rem', color: '#e2e8f0',
              }}>
                <CheckCircle size={16} color="#2dd4bf" style={{ flexShrink: 0 }} />
                <span>{item}</span>
              </div>
            ))}
          </div>
        </section>

        {/* About Team */}
        <section style={{
          background: '#111326',
          border: '1px solid rgba(255,255,255,0.1)',
          borderRadius: '16px',
          padding: '32px',
        }}>
          <div style={{ fontSize: '0.75rem', fontWeight: '700', color: '#2dd4bf', letterSpacing: '0.08em', textTransform: 'uppercase', marginBottom: '8px' }}>
            MTRX TECH
          </div>
          <h2 style={{ fontSize: '1.6rem', fontWeight: '800', color: '#f8fafc', marginBottom: '22px' }}>
            About the Team
          </h2>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: '16px', marginBottom: '24px' }}>
            {[
              { name: 'MARAPATHRAN V', role: 'Founder & Chief Executive Officer', sub: 'MTRX TECH', icon: Star, color: '#a855f7' },
              { name: 'DURGA MIKILA S.V', role: 'Product Lead & Advisor', sub: 'Product Strategy & Financial Advisory', icon: GraduationCap, color: '#38bdf8' },
              { name: 'MURUGAN S', role: 'Lead Full-Stack Engineer', sub: 'Core Engineering Team', icon: Shield, color: '#2dd4bf' },
              { name: 'SUNDHARESWARAN S.K', role: 'Systems Architect', sub: 'Core Engineering Team', icon: Zap, color: '#fbbf24' },
            ].map((member) => {
              const Icon = member.icon;
              return (
                <div key={member.name} style={{
                  padding: '18px',
                  borderRadius: '12px',
                  background: '#0d0e1a',
                  border: '1px solid rgba(255,255,255,0.08)',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '14px',
                }}>
                  <div style={{
                    width: '42px', height: '42px', borderRadius: '10px',
                    background: 'rgba(255,255,255,0.06)', color: member.color,
                    display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0,
                  }}>
                    <Icon size={20} />
                  </div>
                  <div style={{ minWidth: 0 }}>
                    <div style={{ fontWeight: '700', fontSize: '0.95rem', color: '#f8fafc' }}>{member.name}</div>
                    <div style={{ fontSize: '0.78rem', fontWeight: '600', color: member.color, marginTop: '2px' }}>{member.role}</div>
                    <div style={{ fontSize: '0.72rem', color: '#94a3b8', marginTop: '2px' }}>{member.sub}</div>
                  </div>
                </div>
              );
            })}
          </div>

          <div style={{
            textAlign: 'center',
            padding: '20px',
            borderRadius: '12px',
            background: '#0d0e1a',
            border: '1px solid rgba(255,255,255,0.08)',
          }}>
            <Award size={22} color="#2dd4bf" style={{ margin: '0 auto 8px' }} />
            <div style={{ fontSize: '0.7rem', color: '#94a3b8', fontWeight: '700', letterSpacing: '0.12em' }}>PROUDLY DEVELOPED AT</div>
            <div style={{ fontSize: '1.05rem', fontWeight: '800', color: '#f8fafc', marginTop: '4px' }}>
              RAMCO INSTITUTE OF TECHNOLOGY
            </div>
          </div>
        </section>
      </div>
    </div>
  );
}
