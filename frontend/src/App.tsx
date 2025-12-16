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

  useEffect(() => {
    const load = async () => {
      setLoadingRooms(true)
      setRoomsError(null)
      try {
        const data = await fetchChatrooms()
        setChatrooms(data)
        if (data.length > 0) {
          setSelected(data[0])
        }
      } catch (err) {
        const msg = err instanceof Error ? err.message : '加载群聊失败'
        setRoomsError(msg)
      } finally {
        setLoadingRooms(false)
      }
    }
    load()
  }, [])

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

  const sortedChatrooms = useMemo(() => chatrooms, [chatrooms])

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
            chatrooms={sortedChatrooms}
            selectedId={selected?.id}
            onSelect={(room) => setSelected(room)}
            loading={loadingRooms}
            error={roomsError}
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
