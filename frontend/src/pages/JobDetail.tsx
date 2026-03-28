import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { api, Job } from '../api/client'
import JobStatusBadge from '../components/JobStatusBadge'
import LogStream from '../components/LogStream'

export default function JobDetail() {
  const { id } = useParams<{ id: string }>()
  const [job, setJob] = useState<Job | null>(null)
  const [loading, setLoading] = useState(true)
  const navigate = useNavigate()

  useEffect(() => {
    if (!id) return
    api.get<Job>(`/jobs/${id}`).then((r) => setJob(r.data)).finally(() => setLoading(false))
    const interval = setInterval(() => {
      api.get<Job>(`/jobs/${id}`).then((r) => setJob(r.data))
    }, 3000)
    return () => clearInterval(interval)
  }, [id])

  async function handleCancel() {
    if (!id) return
    await api.post(`/jobs/${id}/cancel`)
    api.get<Job>(`/jobs/${id}`).then((r) => setJob(r.data))
  }

  async function handleRetry() {
    if (!id) return
    const r = await api.post(`/jobs/${id}/retry`)
    navigate(`/jobs/${r.data.id}`)
  }

  async function handleUpload() {
    if (!id) return
    await api.post(`/jobs/${id}/upload`)
  }

  if (loading) return <div style={{ color: '#6b7280' }}>Carregando...</div>
  if (!job) return <div style={{ color: '#f87171' }}>Job não encontrado.</div>

  return (
    <div style={{ maxWidth: 800 }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '1.5rem' }}>
        <button onClick={() => navigate('/jobs')} style={{ background: 'none', border: 'none', color: '#7c3aed', cursor: 'pointer', fontSize: '0.9rem' }}>
          ← Voltar
        </button>
        <h1 style={{ margin: 0 }}>{job.topic}</h1>
        <JobStatusBadge status={job.status} />
      </div>

      <div style={{ background: '#16213e', borderRadius: '0.5rem', padding: '1rem', marginBottom: '1.5rem', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem' }}>
        <div><span style={{ color: '#6b7280', fontSize: '0.8rem' }}>Estilo</span><div>{job.style_id}</div></div>
        <div><span style={{ color: '#6b7280', fontSize: '0.8rem' }}>Progresso</span>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginTop: '0.25rem' }}>
            <div style={{ background: '#2d2d4e', borderRadius: '9999px', height: '8px', flex: 1 }}>
              <div style={{ background: '#7c3aed', height: '8px', borderRadius: '9999px', width: `${job.progress}%`, transition: 'width 0.5s' }} />
            </div>
            <span>{job.progress}%</span>
          </div>
        </div>
        <div><span style={{ color: '#6b7280', fontSize: '0.8rem' }}>Criado em</span><div style={{ fontSize: '0.9rem' }}>{new Date(job.created_at).toLocaleString('pt-BR')}</div></div>
        <div><span style={{ color: '#6b7280', fontSize: '0.8rem' }}>Atualizado em</span><div style={{ fontSize: '0.9rem' }}>{new Date(job.updated_at).toLocaleString('pt-BR')}</div></div>
        {job.youtube_url && (
          <div><span style={{ color: '#6b7280', fontSize: '0.8rem' }}>YouTube</span><div><a href={job.youtube_url} target="_blank" style={{ color: '#7c3aed' }}>{job.youtube_url}</a></div></div>
        )}
        {job.drive_url && (
          <div><span style={{ color: '#6b7280', fontSize: '0.8rem' }}>Drive</span><div><a href={job.drive_url} target="_blank" style={{ color: '#7c3aed' }}>{job.drive_url}</a></div></div>
        )}
      </div>

      {job.error_message && (
        <div style={{ background: '#7f1d1d', borderRadius: '0.5rem', padding: '1rem', marginBottom: '1.5rem', color: '#fca5a5', fontFamily: 'monospace', fontSize: '0.85rem' }}>
          {job.error_message}
        </div>
      )}

      <div style={{ marginBottom: '1.5rem' }}>
        <h3 style={{ marginBottom: '0.5rem' }}>Logs</h3>
        <LogStream jobId={job.id} />
      </div>

      <div style={{ display: 'flex', gap: '0.75rem' }}>
        {job.status === 'running' && (
          <button onClick={handleCancel} style={{ background: '#7f1d1d', color: 'white', padding: '0.5rem 1rem', border: 'none', borderRadius: '0.375rem', cursor: 'pointer' }}>
            Cancelar
          </button>
        )}
        {job.status === 'failed' && (
          <button onClick={handleRetry} style={{ background: '#7c3aed', color: 'white', padding: '0.5rem 1rem', border: 'none', borderRadius: '0.375rem', cursor: 'pointer' }}>
            Tentar novamente
          </button>
        )}
        {job.status === 'completed' && !job.youtube_url && (
          <button onClick={handleUpload} style={{ background: '#16a34a', color: 'white', padding: '0.5rem 1rem', border: 'none', borderRadius: '0.375rem', cursor: 'pointer' }}>
            Fazer upload
          </button>
        )}
      </div>
    </div>
  )
}
