export type ChatRoom = {
  id: string
  name: string
  member_count?: number | null
  app: string
  last_datetime?: string | null
  last_speaker?: string | null
  last_message?: string | null
}

export type SummaryResponse = {
  summary: string
  model: string
  chatroom_id: string
  chatroom_name?: string | null
  time?: string | null
  limit: number
  system_prompt: string
}

export type Settings = {
  model: string
  apiKey: string
  systemPrompt: string
  limit: number
}
