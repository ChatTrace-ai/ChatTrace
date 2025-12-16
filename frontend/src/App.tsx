import { useEffect, useMemo, useState } from 'react'
import { fetchChatrooms, fetchSummary } from './api'
import { ChatroomList } from './components/ChatroomList'
import { SettingsPanel } from './components/SettingsPanel'
import { SummaryPanel } from './components/SummaryPanel'
import type { ChatRoom, Settings, SummaryResponse } from './types'
import './App.css'

const defaultSettings: Settings = {
  model: 'kimi',
  apiKey: '',
  systemPrompt: '',
  limit: 200,
}

const PINNED_STORAGE_KEY = 'chat_summary_pinned_chatrooms'

function App() {
  const [chatrooms, setChatrooms] = useState<ChatRoom[]>([])
  const [loadingRooms, setLoadingRooms] = useState(false)
  const [roomsError, setRoomsError] = useState<string | null>(null)
  const [selected, setSelected] = useState<ChatRoom | null>(null)

  const [time, setTime] = useState('')
  const [summaryLoading, setSummaryLoading] = useState(false)
  const [summaryError, setSummaryError] = useState<string | null>(null)
  const [summaryResult, setSummaryResult] = useState<SummaryResponse | null>(null)

  const [settings, setSettings] = useState<Settings>(defaultSettings)
  const [settingsOpen, setSettingsOpen] = useState(false)
  const [pinnedIds, setPinnedIds] = useState<Set<string>>(() => {
    if (typeof window === 'undefined') return new Set()
    try {
      const raw = localStorage.getItem(PINNED_STORAGE_KEY)
      if (!raw) return new Set()
      const parsed = JSON.parse(raw)
      if (Array.isArray(parsed)) {
        return new Set(parsed.filter((item) => typeof item === 'string'))
      }
    } catch (e) {
      // ignore parse errors
    }
    return new Set()
  })

  useEffect(() => {
    const load = async () => {
      setLoadingRooms(true)
      setRoomsError(null)
      try {
        const data = await fetchChatrooms()
        setChatrooms(data)
      } catch (err) {
        const msg = err instanceof Error ? err.message : '加载群聊失败'
        setRoomsError(msg)
      } finally {
        setLoadingRooms(false)
      }
    }
    load()
  }, [])

  useEffect(() => {
    if (typeof window === 'undefined') return
    const list = Array.from(pinnedIds)
    localStorage.setItem(PINNED_STORAGE_KEY, JSON.stringify(list))
  }, [pinnedIds])

  const visibleChatrooms = useMemo(() => {
    const cutoff = new Date()
    cutoff.setMonth(cutoff.getMonth() - 6)

    return chatrooms.filter((room) => {
      if (!room.last_datetime) return false
      const parsed = parseDateTime(room.last_datetime)
      if (!parsed) return false
      return parsed >= cutoff
    })
  }, [chatrooms])

  const orderedChatrooms = useMemo(() => {
    const copy = [...visibleChatrooms]
    const parse = (v: string | null | undefined) => parseDateTime(v)?.getTime() ?? 0
    copy.sort((a, b) => {
      const pinnedA = pinnedIds.has(a.id) ? 1 : 0
      const pinnedB = pinnedIds.has(b.id) ? 1 : 0
      if (pinnedA !== pinnedB) return pinnedB - pinnedA
      return parse(b.last_datetime) - parse(a.last_datetime)
    })
    return copy
  }, [visibleChatrooms, pinnedIds])

  useEffect(() => {
    if (selected && orderedChatrooms.find((r) => r.id === selected.id)) {
      return
    }
    if (orderedChatrooms.length > 0) {
      setSelected(orderedChatrooms[0])
    } else {
      setSelected(null)
    }
  }, [orderedChatrooms, selected])

  const togglePin = (id: string) => {
    setPinnedIds((prev) => {
      const next = new Set(prev)
      if (next.has(id)) next.delete(id)
      else next.add(id)
      return next
    })
  }

  const handleSummarize = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    if (!selected) {
      setSummaryError('请先选择群聊')
      return
    }
    setSummaryError(null)
    setSummaryLoading(true)
    setSummaryResult(null)
    try {
      const result = await fetchSummary({
        chatroom_id: selected.id,
        chatroom_name: selected.name,
        time: time || undefined,
        limit: settings.limit,
        model: settings.model,
        api_key: settings.apiKey || undefined,
        system_prompt: settings.systemPrompt || undefined,
      })
      setSummaryResult(result)
    } catch (err) {
      const msg = err instanceof Error ? err.message : '总结失败'
      setSummaryError(msg)
    } finally {
      setSummaryLoading(false)
    }
  }

  return (
    <div className="app-shell">
      <header className="app-header">
        <div>
          <h1>聊天总结</h1>
          <p className="muted">选择群聊，指定时间范围，一键生成总结</p>
        </div>
        <div className="header-actions">
          <button className="ghost" onClick={() => setSettingsOpen(true)}>
            设置
          </button>
        </div>
      </header>

      <main className="layout">
        <aside className="sidebar">
          <ChatroomList
            chatrooms={orderedChatrooms}
            selectedId={selected?.id}
            onSelect={(room) => setSelected(room)}
            loading={loadingRooms}
            error={roomsError}
            pinnedIds={pinnedIds}
            onTogglePin={togglePin}
          />
        </aside>
        <section className="content">
          <SummaryPanel
            chatroomId={selected?.id}
            chatroomName={selected?.name}
            time={time}
            onTimeChange={setTime}
            onSubmit={handleSummarize}
            loading={summaryLoading}
            error={summaryError}
            result={summaryResult}
            settings={settings}
          />
        </section>
      </main>

      <SettingsPanel open={settingsOpen} settings={settings} onChange={setSettings} onClose={() => setSettingsOpen(false)} />
    </div>
  )
}

export default App

function parseDateTime(value: string | null | undefined): Date | null {
  if (!value) return null
  // Normalize "YYYY-MM-DD HH:MM:SS" -> ISO-friendly
  const normalized = value.replace(' ', 'T')
  const time = Date.parse(normalized)
  if (Number.isNaN(time)) return null
  return new Date(time)
}
