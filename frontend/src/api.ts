import type { ChatRoom, SummaryResponse } from './types'

const jsonHeaders = { 'Content-Type': 'application/json' }

export async function fetchChatrooms(): Promise<ChatRoom[]> {
  const res = await fetch('/api/chatrooms?sort_by=last_datetime&limit=200')
  if (!res.ok) {
    throw new Error(`获取群聊失败：${res.status}`)
  }
  return res.json()
}

type SummaryPayload = {
  chatroom_id: string
  chatroom_name?: string
  time?: string
  limit: number
  model: string
  api_key?: string
  system_prompt?: string
}

export async function fetchSummary(payload: SummaryPayload): Promise<SummaryResponse> {
  const res = await fetch('/api/summary', {
    method: 'POST',
    headers: jsonHeaders,
    body: JSON.stringify(payload),
  })
  if (!res.ok) {
    const text = await res.text()
    throw new Error(text || `总结失败：${res.status}`)
  }
  return res.json()
}
