import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api, Job } from '../api/client'
import JobStatusBadge from '../components/JobStatusBadge'

export default function Jobs() {
  const [jobs, setJobs] = useState<Job[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get<Job[]>('/jobs').then((r) => setJobs(r.data)).finally(() => setLoading(false))
    const interval = setInterval(() => {
      api.get<Job[]>('/jobs').then((r) => setJobs(r.data))
    }, 5000)
    return () => clearInterval(interval)
  }, [])

  if (loading) return <div style={{ color: '#6b7280' }}>Carregando...</div>

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
        <h1>Jobs</h1>
        <Link to="/novo" style={{ background: '#7c3aed', color: 'white', padding: '0.5rem 1rem', borderRadius: '0.375rem', textDecoration: 'none' }}>
          + Novo Vídeo
        </Link>
      </div>

      {jobs.length === 0 ? (
        <div style={{ color: '#6b7280' }}>Nenhum job ainda.</div>
      ) : (
        <table style={{ width: '100%', borderCollapse: 'collapse' }}>
          <thead>
            <tr style={{ borderBottom: '1px solid #2d2d4e', textAlign: 'left', color: '#6b7280', fontSize: '0.85rem' }}>
              <th style={{ padding: '0.5rem' }}>Tópico</th>
              <th style={{ padding: '0.5rem' }}>Estilo</th>
              <th style={{ padding: '0.5rem' }}>Status</th>
              <th style={{ padding: '0.5rem' }}>Progresso</th>
              <th style={{ padding: '0.5rem' }}>Criado em</th>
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
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    <div style={{ background: '#2d2d4e', borderRadius: '9999px', height: '6px', width: '80px' }}>
                      <div style={{ background: '#7c3aed', height: '6px', borderRadius: '9999px', width: `${job.progress}%` }} />
                    </div>
                    <span style={{ fontSize: '0.75rem', color: '#6b7280' }}>{job.progress}%</span>
                  </div>
                </td>
                <td style={{ padding: '0.75rem 0.5rem', color: '#6b7280', fontSize: '0.8rem' }}>
                  {new Date(job.created_at).toLocaleString('pt-BR')}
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
