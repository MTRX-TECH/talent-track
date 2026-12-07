import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import QRCode from 'qrcode';

const PORTALS = [
  {
    title: 'Administration',
    desc: 'Run the institution and oversee departments.',
    roles: ['Super Admin', 'Admin', 'HOD'],
  },
  {
    title: 'Academics',
    desc: 'Teach, mentor and build a career record.',
    roles: ['Mentor', 'Faculty', 'Student'],
  },
  {
    title: 'Family',
    desc: "Follow a ward's progress and message the mentor.",
    roles: ['Parent'],
  },
];

const FLOW_STEPS = [
  { num: '1', title: 'Learn', desc: 'Faculty share materials and log daily class topics.' },
  { num: '2', title: 'Track', desc: 'AI matches student logs to class topics automatically.' },
  { num: '3', title: 'Verify', desc: 'Students submit milestones and earn digital badges.' },
  { num: '4', title: 'Assess', desc: 'Run institutional tests and build ATS-ready resumes.' },
  { num: '5', title: 'Guide', desc: 'Mentors and parents track progress in real time.' },
  { num: '6', title: 'Place', desc: 'Eligible students apply to drives and track offers.' },
];

const COMPARISONS = [
  ['Student records & milestones in spreadsheets', 'One verified record per student, shared by every role'],
  ['Manual attendance and syllabus topic tracking', 'Daily topics matched to class materials with AI help'],
  ['Disconnected parents asking for updates', 'Live milestones, assessments, placements & mentor chat'],
  ['Unverified certificates and static resumes', 'Digital badges, ATS resume scoring & QR-verified certificates'],
];

export default function Landing() {
  const navigate = useNavigate();
  const [qrUrl, setQrUrl] = useState('');

  useEffect(() => {
    const target = `${window.location.origin}/about`;
    QRCode.toDataURL(target, { width: 160, margin: 1, color: { dark: '#0f172a', light: '#ffffff' } })
      .then(setQrUrl)
      .catch(() => {});
  }, []);

  const scrollToFlow = () => {
    const el = document.getElementById('placement-flow');
    if (el) el.scrollIntoView({ behavior: 'smooth' });
  };

  return (
    <div style={{
      minHeight: '100vh',
      background: 'radial-gradient(circle at 50% 15%, rgba(20, 184, 166, 0.08) 0%, #070810 55%)',
      color: '#f8fafc',
      fontFamily: "'Inter', system-ui, -apple-system, sans-serif",
      overflowX: 'hidden',
    }}>
      {/* Top Navigation */}
      <header style={{
        maxWidth: '1120px',
        margin: '0 auto',
        padding: '22px 24px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
      }}>
        <div style={{ fontWeight: '800', fontSize: '1.05rem', color: '#f8fafc', letterSpacing: '-0.02em' }}>
          TalentTrack
        </div>
        <button
          onClick={() => navigate('/login')}
          style={{
            padding: '8px 18px',
            borderRadius: '8px',
            border: '1px solid rgba(255,255,255,0.14)',
            background: '#111326',
            color: '#f8fafc',
            fontWeight: '600',
            fontSize: '0.85rem',
            cursor: 'pointer',
          }}
        >
          Sign in
        </button>
      </header>

      {/* Hero Section */}
      <section style={{
        maxWidth: '1120px',
        margin: '0 auto',
        padding: '36px 24px 64px',
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
        gap: '48px',
        alignItems: 'center',
      }}>
        <div>
          <h1 style={{
            fontSize: 'clamp(2.2rem, 4.2vw, 3.35rem)',
            fontWeight: '800',
            lineHeight: 1.08,
            letterSpacing: '-0.03em',
            color: '#f8fafc',
            marginBottom: '20px',
            fontFamily: "'Syne', 'Inter', sans-serif",
          }}>
            Every student<br />
            milestone, skill,<br />
            and career goal<br />
            in one place
          </h1>
          <p style={{
            fontSize: '1rem',
            lineHeight: 1.6,
            color: '#94a3b8',
            maxWidth: '460px',
            marginBottom: '28px',
          }}>
            One unified campus platform for students, faculty, mentors, HODs, administrators and parents. Track daily learning, verified milestones, assessments, internships and placements together.
          </p>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '12px' }}>
            <button
              onClick={() => navigate('/login')}
              style={{
                padding: '12px 20px',
                borderRadius: '8px',
                border: 'none',
                background: '#14b8a6',
                color: '#070810',
                fontWeight: '700',
                fontSize: '0.9rem',
                cursor: 'pointer',
              }}
            >
              Sign in to your portal
            </button>
            <button
              onClick={scrollToFlow}
              style={{
                padding: '12px 20px',
                borderRadius: '8px',
                border: '1px solid rgba(255,255,255,0.14)',
                background: '#111326',
                color: '#f8fafc',
                fontWeight: '600',
                fontSize: '0.9rem',
                cursor: 'pointer',
              }}
            >
              See how TalentTrack works
            </button>
          </div>
        </div>

        {/* Sample Student Readiness Card */}
        <div style={{
          background: '#111326',
          borderRadius: '14px',
          border: '1px solid rgba(255,255,255,0.1)',
          boxShadow: '0 20px 50px rgba(0, 0, 0, 0.5)',
          padding: '28px',
        }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '22px' }}>
            <div>
              <div style={{ fontWeight: '700', fontSize: '0.95rem', color: '#f8fafc' }}>Sample student</div>
              <div style={{ fontSize: '0.78rem', color: '#94a3b8', marginTop: '2px' }}>Campus &amp; Career Readiness</div>
            </div>
            <div style={{ fontSize: '2.25rem', fontWeight: '800', color: '#2dd4bf', lineHeight: 1 }}>72</div>
          </div>

          {[
            { label: 'Verified milestones', pct: 80, color: '#14b8a6' },
            { label: 'Class & topic mastery', pct: 74, color: '#14b8a6' },
            { label: 'Assessments & badges', pct: 68, color: '#60a5fa' },
            { label: 'Internships & drives', pct: 35, color: '#fbbf24' },
          ].map((item) => (
            <div key={item.label} style={{ marginBottom: '14px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', color: '#cbd5e1', marginBottom: '6px' }}>
                <span>{item.label}</span>
                <span style={{ fontWeight: '600', color: '#94a3b8' }}>{item.pct}%</span>
              </div>
              <div style={{ height: '6px', background: 'rgba(255,255,255,0.08)', borderRadius: '999px', overflow: 'hidden' }}>
                <div style={{ width: `${item.pct}%`, height: '100%', background: item.color, borderRadius: '999px' }} />
              </div>
            </div>
          ))}

          <div style={{
            marginTop: '18px',
            padding: '12px 14px',
            borderRadius: '8px',
            background: 'rgba(245, 158, 11, 0.14)',
            border: '1px solid rgba(251, 191, 36, 0.28)',
            color: '#fcd34d',
            fontSize: '0.78rem',
            lineHeight: 1.5,
          }}>
            Needs attention: no internship logged. Mentor can assign a follow-up.
          </div>
        </div>
      </section>

      {/* Role Portals Section */}
      <section style={{ maxWidth: '1120px', margin: '0 auto', padding: '48px 24px 72px' }}>
        <h2 style={{
          fontSize: 'clamp(1.6rem, 3vw, 2.1rem)',
          fontWeight: '800',
          color: '#f8fafc',
          lineHeight: 1.15,
          letterSpacing: '-0.02em',
          marginBottom: '10px',
          fontFamily: "'Syne', 'Inter', sans-serif",
        }}>
          Sign in through the portal<br />that fits your role
        </h2>
        <p style={{ fontSize: '0.92rem', color: '#94a3b8', marginBottom: '32px', maxWidth: '520px' }}>
          Every role sees its own dashboard. Each institution&apos;s data stays separate from every other.
        </p>

        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))',
          gap: '20px',
        }}>
          {PORTALS.map((portal) => (
            <div
              key={portal.title}
              onClick={() => navigate('/login')}
              style={{
                background: '#111326',
                border: '1px solid rgba(255,255,255,0.1)',
                borderRadius: '12px',
                padding: '24px',
                cursor: 'pointer',
              }}
            >
              <div style={{ fontWeight: '700', fontSize: '1.05rem', color: '#f8fafc', marginBottom: '6px' }}>{portal.title}</div>
              <div style={{ fontSize: '0.82rem', color: '#94a3b8', marginBottom: '18px', lineHeight: 1.5 }}>{portal.desc}</div>
              <div style={{ borderLeft: '2px solid #14b8a6', paddingLeft: '14px', display: 'flex', flexDirection: 'column', gap: '10px' }}>
                {portal.roles.map((r) => (
                  <div key={r} style={{ fontSize: '0.86rem', fontWeight: '600', color: '#e2e8f0', position: 'relative' }}>
                    <span style={{
                      position: 'absolute',
                      left: '-19px',
                      top: '6px',
                      width: '8px',
                      height: '8px',
                      borderRadius: '50%',
                      background: '#14b8a6',
                    }} />
                    {r}
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Dark Placement Flow Section */}
      <section id="placement-flow" style={{ background: '#0f1a2b', color: '#f8fafc', padding: '72px 24px' }}>
        <div style={{ maxWidth: '1120px', margin: '0 auto' }}>
          <h2 style={{
            fontSize: 'clamp(1.6rem, 3vw, 2.1rem)',
            fontWeight: '800',
            color: '#ffffff',
            lineHeight: 1.15,
            letterSpacing: '-0.02em',
            marginBottom: '10px',
            fontFamily: "'Syne', 'Inter', sans-serif",
          }}>
            From first semester<br />to final offer
          </h2>
          <p style={{ fontSize: '0.92rem', color: '#94a3b8', marginBottom: '36px', maxWidth: '520px' }}>
            Academic tracking, mentor guidance, assessments and campus drives connected in one continuous record.
          </p>

          <div style={{ height: '1px', background: '#d97706', opacity: 0.7, marginBottom: '28px' }} />

          <div style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))',
            gap: '20px',
          }}>
            {FLOW_STEPS.map((s) => (
              <div key={s.num}>
                <div style={{ fontSize: '0.78rem', fontWeight: '700', color: '#f59e0b', marginBottom: '8px' }}>{s.num}</div>
                <div style={{ fontSize: '0.98rem', fontWeight: '700', color: '#ffffff', marginBottom: '6px' }}>{s.title}</div>
                <div style={{ fontSize: '0.8rem', color: '#94a3b8', lineHeight: 1.5 }}>{s.desc}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Comparison Section */}
      <section style={{ maxWidth: '1120px', margin: '0 auto', padding: '72px 24px 48px' }}>
        <h2 style={{
          fontSize: 'clamp(1.6rem, 3vw, 2.1rem)',
          fontWeight: '800',
          color: '#f8fafc',
          lineHeight: 1.15,
          letterSpacing: '-0.02em',
          marginBottom: '28px',
          fontFamily: "'Syne', 'Inter', sans-serif",
        }}>
          Replace the spreadsheets<br />and email chains
        </h2>

        <div style={{ borderTop: '1px solid rgba(255,255,255,0.12)' }}>
          {COMPARISONS.map(([oldWay, newWay]) => (
            <div key={oldWay} style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))',
              gap: '16px',
              padding: '16px 0',
              borderBottom: '1px solid rgba(255,255,255,0.08)',
              fontSize: '0.88rem',
            }}>
              <div style={{ color: '#94a3b8' }}>{oldWay}</div>
              <div style={{ color: '#f8fafc', fontWeight: '600' }}>{newWay}</div>
            </div>
          ))}
        </div>
      </section>

      {/* Certificates Section */}
      <section style={{
        maxWidth: '1120px',
        margin: '0 auto',
        padding: '32px 24px 72px',
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))',
        gap: '40px',
        alignItems: 'center',
      }}>
        <div>
          <h2 style={{
            fontSize: 'clamp(1.6rem, 3vw, 2.1rem)',
            fontWeight: '800',
            color: '#f8fafc',
            lineHeight: 1.15,
            letterSpacing: '-0.02em',
            marginBottom: '12px',
            fontFamily: "'Syne', 'Inter', sans-serif",
          }}>
            Certificates anyone can<br />check in seconds
          </h2>
          <p style={{ fontSize: '0.9rem', color: '#94a3b8', lineHeight: 1.6, marginBottom: '20px' }}>
            Each certificate carries a QR code that opens a public verification page. Recruiters confirm it without logging in.
          </p>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', fontSize: '0.86rem', color: '#cbd5e1' }}>
            <div>Resume ATS scanning and an AI career assistant for students</div>
            <div>Bulk Excel import, audit logs and a Cmd+K command palette for admins</div>
            <div>Role-based access, rate limiting and sanitised inputs on every request</div>
          </div>
        </div>

        <div
          onClick={() => navigate('/about')}
          style={{
            background: '#111326',
            border: '1px solid rgba(255,255,255,0.1)',
            borderRadius: '12px',
            padding: '24px',
            display: 'flex',
            alignItems: 'center',
            gap: '20px',
            boxShadow: '0 10px 30px rgba(0, 0, 0, 0.35)',
            cursor: 'pointer',
          }}
        >
          {/* Real Scannable QR Code -> /about */}
          <div style={{
            width: '88px',
            height: '88px',
            flexShrink: 0,
            borderRadius: '8px',
            background: '#ffffff',
            padding: '4px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
          }}>
            {qrUrl ? (
              <img src={qrUrl} alt="Scan for What is TalentTrack & About Team" style={{ width: '100%', height: '100%', display: 'block' }} />
            ) : null}
          </div>
          <div>
            <div style={{ fontWeight: '700', fontSize: '0.98rem', color: '#f8fafc' }}>Scan to learn more</div>
            <div style={{ fontSize: '0.8rem', color: '#94a3b8', margin: '4px 0 10px' }}>What is TalentTrack &amp; About Team</div>
            <span style={{
              display: 'inline-block',
              padding: '3px 10px',
              borderRadius: '999px',
              background: 'rgba(16, 185, 129, 0.18)',
              color: '#34d399',
              fontSize: '0.75rem',
              fontWeight: '700',
            }}>
              Verified · Click or Scan
            </span>
          </div>
        </div>
      </section>

      {/* Bottom Dark CTA */}
      <section style={{ background: '#0f1a2b', color: '#ffffff', padding: '56px 24px' }}>
        <div style={{ maxWidth: '1120px', margin: '0 auto' }}>
          <h2 style={{
            fontSize: 'clamp(1.4rem, 2.5vw, 1.85rem)',
            fontWeight: '800',
            color: '#ffffff',
            lineHeight: 1.2,
            marginBottom: '8px',
            fontFamily: "'Syne', 'Inter', sans-serif",
          }}>
            Bring your campus onto<br />one platform
          </h2>
          <p style={{ fontSize: '0.9rem', color: '#94a3b8', marginBottom: '22px' }}>
            Ready to try it with your institution?
          </p>
          <div style={{ display: 'flex', gap: '12px', flexWrap: 'wrap' }}>
            <button
              onClick={() => navigate('/login')}
              style={{
                padding: '10px 18px',
                borderRadius: '8px',
                border: 'none',
                background: '#e6a100',
                color: '#0f172a',
                fontWeight: '700',
                fontSize: '0.86rem',
                cursor: 'pointer',
              }}
            >
              Request a demo
            </button>
            <button
              onClick={() => navigate('/login')}
              style={{
                padding: '10px 18px',
                borderRadius: '8px',
                border: '1px solid #475569',
                background: 'transparent',
                color: '#ffffff',
                fontWeight: '600',
                fontSize: '0.86rem',
                cursor: 'pointer',
              }}
            >
              Sign in
            </button>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer style={{ maxWidth: '1120px', margin: '0 auto', padding: '22px 24px', fontSize: '0.78rem', color: '#94a3b8' }}>
        TalentTrack, a product of MTRX TECH.
      </footer>
    </div>
  );
}
