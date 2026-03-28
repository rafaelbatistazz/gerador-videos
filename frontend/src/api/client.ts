import axios from 'axios'

const USERNAME = import.meta.env.VITE_API_USERNAME || 'admin'
const PASSWORD = import.meta.env.VITE_API_PASSWORD || 'admin'

export const api = axios.create({
  baseURL: '/api',
  auth: { username: USERNAME, password: PASSWORD },
})

export interface Job {
  id: string
  style_id: string
  topic: string
  status: string
  progress: number
  error_message: string | null
  youtube_url: string | null
  drive_url: string | null
  created_at: string
  updated_at: string
}

export interface Style {
  id: string
  name: string
  description: string
  aspect_ratio: string
}

export interface Credential {
  key: string
  value: string
}
