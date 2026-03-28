import { useEffect, useState } from 'react'
import { api } from '../api/client'

const CREDENTIAL_KEYS = [
  { key: 'openai_api_key', label: 'OpenAI API Key', placeholder: 'sk-...' },
  { key: 'elevenlabs_api_key', label: 'ElevenLabs API Key', placeholder: 'Chave da API ElevenLabs' },
  { key: 'elevenlabs_voice_id', label: 'ElevenLabs Voice ID', placeholder: 'ID da voz padrão' },
  { key: 'kling_access_key', label: 'Kling Access Key', placeholder: 'Access key Kling AI' },
  { key: 'kling_secret_key', label: 'Kling Secret Key', placeholder: 'Secret key Kling AI' },
]

export default function Settings() {
  const [values, setValues] = useState<Record<string, string>>({})
  const [saved, setSaved] = useState<Record<string, boolean>>({})
  const [oauthUrl, setOauthUrl] = useState<string | null>(null)

  useEffect(() => {
    api.get<string | null>('/oauth/url').then((r) => setOauthUrl(r.data)).catch(() => {})
  }, [])

  async function handleSave(key: string) {
    const value = values[key]
    if (!value) return
    await api.put('/credentials', { key, value })
    setSaved((prev) => ({ ...prev, [key]: true }))
    setTimeout(() => setSaved((prev) => ({ ...prev, [key]: false })), 2000)
  }

  return (
    <div style={{ maxWidth: 600 }}>
      <h1 style={{ marginBottom: '1.5rem' }}>Configurações</h1>

      <h2 style={{ marginBottom: '1rem', fontSize: '1rem', color: '#94a3b8' }}>Credenciais de API</h2>

      {CREDENTIAL_KEYS.map(({ key, label, placeholder }) => (
        <div key={key} style={{ marginBottom: '1rem' }}>
          <label style={{ display: 'block', marginBottom: '0.35rem', fontSize: '0.85rem', color: '#94a3b8' }}>{label}</label>
          <div style={{ display: 'flex', gap: '0.5rem' }}>
            <input
              type="password"
              placeholder={placeholder}
              value={values[key] || ''}
              onChange={(e) => setValues((prev) => ({ ...prev, [key]: e.target.value }))}
              style={{
                flex: 1, padding: '0.5rem 0.75rem', background: '#16213e',
                border: '1px solid #2d2d4e', borderRadius: '0.375rem',
                color: '#e2e8f0', fontSize: '0.9rem',
              }}
            />
            <button
              onClick={() => handleSave(key)}
              style={{
                background: saved[key] ? '#16a34a' : '#7c3aed', color: 'white',
                padding: '0.5rem 1rem', border: 'none', borderRadius: '0.375rem', cursor: 'pointer',
                minWidth: 70, fontSize: '0.85rem',
              }}
            >
              {saved[key] ? 'Salvo!' : 'Salvar'}
            </button>
          </div>
        </div>
      ))}

      <hr style={{ border: 'none', borderTop: '1px solid #2d2d4e', margin: '1.5rem 0' }} />

      <h2 style={{ marginBottom: '1rem', fontSize: '1rem', color: '#94a3b8' }}>Google OAuth (YouTube / Drive)</h2>
      {oauthUrl ? (
        <a
          href={oauthUrl}
          style={{ display: 'inline-block', background: '#1a73e8', color: 'white', padding: '0.5rem 1rem', borderRadius: '0.375rem', textDecoration: 'none' }}
        >
          Conectar com Google
        </a>
      ) : (
        <div style={{ color: '#6b7280', fontSize: '0.9rem' }}>Configure as credenciais OAuth no servidor para habilitar uploads.</div>
      )}
    </div>
  )
}
