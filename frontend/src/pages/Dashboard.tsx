import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api, Job } from '../api/client'
import JobStatusBadge from '../components/JobStatusBadge'

export default function Dashboard() {
  const [jobs, setJobs] = useState<Job[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get<Job[]>('/jobs').then((r) => {
      setJobs(r.data.slice(0, 10))
    }).finally(() => setLoading(false))
  }, [])

  const counts = jobs.reduce((acc, j) => {
    acc[j.status] = (acc[j.status] || 0) + 1
    return acc
  }, {} as Record<string, number>)

  return (
    <div>
      <h1 style={{ marginBottom: '1.5rem' }}>Dashboard</h1>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '1rem', marginBottom: '2rem' }}>
        {[
          { label: 'Total', value: jobs.length, color: '#7c3aed' },
          { label: 'Concluídos', value: counts['completed'] || 0, color: '#16a34a' },
          { label: 'Em andamento', value: counts['running'] || 0, color: '#2563eb' },
          { label: 'Falhas', value: counts['failed'] || 0, color: '#dc2626' },
        ].map(({ label, value, color }) => (
          <div key={label} style={{ background: '#16213e', borderRadius: '0.5rem', padding: '1rem', borderLeft: `3px solid ${color}` }}>
            <div style={{ fontSize: '1.5rem', fontWeight: 700 }}>{value}</div>
            <div style={{ color: '#94a3b8', fontSize: '0.85rem' }}>{label}</div>
          </div>
        ))}
      </div>

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
        <h2>Jobs Recentes</h2>
        <Link to="/novo" style={{ background: '#7c3aed', color: 'white', padding: '0.5rem 1rem', borderRadius: '0.375rem', textDecoration: 'none' }}>
          + Novo Vídeo
        </Link>
      </div>

      {loading ? (
        <div style={{ color: '#6b7280' }}>Carregando...</div>
      ) : jobs.length === 0 ? (
        <div style={{ color: '#6b7280' }}>Nenhum job encontrado. <Link to="/novo" style={{ color: '#7c3aed' }}>Crie um vídeo</Link>.</div>
      ) : (
        <table style={{ width: '100%', borderCollapse: 'collapse' }}>
          <thead>
            <tr style={{ borderBottom: '1px solid #2d2d4e', textAlign: 'left', color: '#6b7280', fontSize: '0.85rem' }}>
              <th style={{ padding: '0.5rem' }}>Tópico</th>
              <th style={{ padding: '0.5rem' }}>Estilo</th>
              <th style={{ padding: '0.5rem' }}>Status</th>
              <th style={{ padding: '0.5rem' }}>Progresso</th>
              <th style={{ padding: '0.5rem' }}></th>
            </tr>
          </thead>
          <tbody>
            {jobs.map((job) => (
              <tr key={job.id} style={{ borderBottom: '1px solid #1a1a2e' }}>
                <td style={{ padding: '0.75rem 0.5rem' }}>{job.topic}</td>
                <td style={{ padding: '0.75rem 0.5rem', color: '#94a3b8' }}>{job.style_id}</td>
                <td style={{ padding: '0.75rem 0.5rem' }}><JobStatusBadge status={job.status} /></td>
                <td style={{ padding: '0.75rem 0.5rem' }}>
                  <div style={{ background: '#2d2d4e', borderRadius: '9999px', height: '6px', width: '100px' }}>
                    <div style={{ background: '#7c3aed', height: '6px', borderRadius: '9999px', width: `${job.progress}%` }} />
                  </div>
                </td>
                <td style={{ padding: '0.75rem 0.5rem' }}>
                  <Link to={`/jobs/${job.id}`} style={{ color: '#7c3aed', textDecoration: 'none', fontSize: '0.85rem' }}>Ver</Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  )
}
