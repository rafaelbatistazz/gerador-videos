import { useEffect, useRef, useState } from 'react'

interface Props {
  jobId: string
}

export default function LogStream({ jobId }: Props) {
  const [lines, setLines] = useState<string[]>([])
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const USERNAME = import.meta.env.VITE_API_USERNAME || 'admin'
    const PASSWORD = import.meta.env.VITE_API_PASSWORD || 'admin'
    const token = btoa(`${USERNAME}:${PASSWORD}`)
    const url = `/api/jobs/${jobId}/stream`

    const es = new EventSource(url)
    // EventSource doesn't support custom headers natively; use URL param for auth
    // The backend must accept token via query param or we fetch via XHR polling
    es.onmessage = (e) => {
      setLines((prev) => [...prev, e.data])
    }
    es.onerror = () => es.close()
    return () => es.close()
  }, [jobId])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [lines])

  return (
    <div style={{
      background: '#0a0a1a',
      border: '1px solid #2d2d4e',
      borderRadius: '0.5rem',
      padding: '1rem',
      fontFamily: 'monospace',
      fontSize: '0.8rem',
      maxHeight: '300px',
      overflowY: 'auto',
      color: '#a3e635',
    }}>
      {lines.length === 0 && <span style={{ color: '#6b7280' }}>Aguardando logs...</span>}
      {lines.map((line, i) => (
        <div key={i}>{line}</div>
      ))}
      <div ref={bottomRef} />
    </div>
  )
}
