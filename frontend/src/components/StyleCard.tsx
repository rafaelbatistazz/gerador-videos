import { Style } from '../api/client'

interface Props {
  style: Style
  selected: boolean
  onClick: () => void
}

export default function StyleCard({ style, selected, onClick }: Props) {
  return (
    <div
      onClick={onClick}
      style={{
        border: selected ? '2px solid #7c3aed' : '2px solid #2d2d4e',
        borderRadius: '0.5rem',
        padding: '1rem',
        cursor: 'pointer',
        background: selected ? '#1e1b4b' : '#16213e',
        transition: 'all 0.15s',
      }}
    >
      <div style={{ fontWeight: 600, marginBottom: '0.25rem' }}>{style.name}</div>
      <div style={{ fontSize: '0.85rem', color: '#94a3b8' }}>{style.description}</div>
      <div style={{ fontSize: '0.75rem', color: '#6b7280', marginTop: '0.5rem' }}>
        {style.aspect_ratio}
      </div>
    </div>
  )
}
