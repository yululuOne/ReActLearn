import axios from 'axios'

const client = axios.create({
  baseURL: '/api',
})

export interface ChatRequest {
  session_id: string
  message: string
}

export interface ChatResponse {
  code: number
  message: string
  data: {
    answer: string
    trace: any[]
  }
}

export async function chat(request: ChatRequest): Promise<ChatResponse> {
  const response = await client.post<ChatResponse>('/agent/chat', request)
  return response.data
}

export async function getConfig() {
  const response = await client.get('/config')
  return response.data
}