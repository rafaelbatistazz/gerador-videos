import { BrowserRouter, NavLink, Routes, Route, Navigate } from 'react-router-dom'
import Dashboard from './pages/Dashboard'
import NewVideo from './pages/NewVideo'
import Jobs from './pages/Jobs'
import JobDetail from './pages/JobDetail'
import Settings from './pages/Settings'

export default function App() {
  return (
    <BrowserRouter>
      <div style={{ display: 'flex', minHeight: '100vh', fontFamily: 'sans-serif' }}>
        <nav style={{ width: 200, background: '#1a1a2e', padding: '1rem', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
          <div style={{ color: '#e2e8f0', fontWeight: 'bold', fontSize: '1.1rem', marginBottom: '1rem' }}>
            🎬 Gerador de Vídeos
          </div>
          {[
            { to: '/', label: 'Dashboard' },
            { to: '/novo', label: 'Novo Vídeo' },
            { to: '/jobs', label: 'Jobs' },
            { to: '/configuracoes', label: 'Configurações' },
          ].map(({ to, label }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              style={({ isActive }) => ({
                color: isActive ? '#7c3aed' : '#94a3b8',
                textDecoration: 'none',
                padding: '0.5rem 0.75rem',
                borderRadius: '0.375rem',
                background: isActive ? '#2d2d4e' : 'transparent',
              })}
            >
              {label}
            </NavLink>
          ))}
        </nav>
        <main style={{ flex: 1, padding: '2rem', background: '#0f0f23', color: '#e2e8f0' }}>
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/novo" element={<NewVideo />} />
            <Route path="/jobs" element={<Jobs />} />
            <Route path="/jobs/:id" element={<JobDetail />} />
            <Route path="/configuracoes" element={<Settings />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  )
}
