import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api, Style } from '../api/client'
import StyleCard from '../components/StyleCard'

export default function NewVideo() {
  const [styles, setStyles] = useState<Style[]>([])
  const [selectedStyle, setSelectedStyle] = useState('')
  const [topic, setTopic] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const navigate = useNavigate()

  useEffect(() => {
    api.get<Style[]>('/styles').then((r) => setStyles(r.data))
  }, [])

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (!selectedStyle) { setError('Selecione um estilo.'); return }
    if (!topic.trim()) { setError('Informe um tópico.'); return }
    setLoading(true)
    setError('')
    try {
      const r = await api.post('/jobs', { style_id: selectedStyle, topic: topic.trim() })
      navigate(`/jobs/${r.data.id}`)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Erro ao criar job.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{ maxWidth: 800 }}>
      <h1 style={{ marginBottom: '1.5rem' }}>Novo Vídeo</h1>
      <form onSubmit={handleSubmit}>
        <div style={{ marginBottom: '1.5rem' }}>
          <label style={{ display: 'block', marginBottom: '0.5rem', color: '#94a3b8' }}>Tópico</label>
          <input
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            placeholder="Ex: Lobisomem na floresta assombrada"
            style={{
              width: '100%', padding: '0.75rem', background: '#16213e', border: '1px solid #2d2d4e',
              borderRadius: '0.375rem', color: '#e2e8f0', fontSize: '1rem', boxSizing: 'border-box',
            }}
          />
        </div>

        <div style={{ marginBottom: '1.5rem' }}>
          <label style={{ display: 'block', marginBottom: '0.75rem', color: '#94a3b8' }}>Estilo</label>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))', gap: '0.75rem' }}>
            {styles.map((s) => (
              <StyleCard
                key={s.id}
                style={s}
                selected={selectedStyle === s.id}
                onClick={() => setSelectedStyle(s.id)}
              />
            ))}
          </div>
        </div>

        {error && <div style={{ color: '#f87171', marginBottom: '1rem' }}>{error}</div>}

        <button
          type="submit"
          disabled={loading}
          style={{
            background: loading ? '#4c1d95' : '#7c3aed', color: 'white', padding: '0.75rem 2rem',
            borderRadius: '0.375rem', border: 'none', fontSize: '1rem', cursor: loading ? 'not-allowed' : 'pointer',
          }}
        >
          {loading ? 'Criando...' : 'Gerar Vídeo'}
        </button>
      </form>
    </div>
  )
}
