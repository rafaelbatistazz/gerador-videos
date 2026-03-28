interface Props {
  status: string
}

const STATUS_COLORS: Record<string, { bg: string; text: string }> = {
  pending:    { bg: '#374151', text: '#9ca3af' },
  running:    { bg: '#1e3a5f', text: '#60a5fa' },
  completed:  { bg: '#14532d', text: '#4ade80' },
  failed:     { bg: '#7f1d1d', text: '#f87171' },
  cancelled:  { bg: '#374151', text: '#d1d5db' },
}

export default function JobStatusBadge({ status }: Props) {
  const colors = STATUS_COLORS[status] || STATUS_COLORS['pending']
  return (
    <span style={{
      background: colors.bg,
      color: colors.text,
      padding: '0.2rem 0.6rem',
      borderRadius: '9999px',
      fontSize: '0.75rem',
      fontWeight: 600,
      textTransform: 'capitalize',
    }}>
      {status}
    </span>
  )
}
