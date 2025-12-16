import './ChatroomList.css'
import type { ChatRoom } from '../types'

type Props = {
  chatrooms: ChatRoom[]
  selectedId?: string
  onSelect: (room: ChatRoom) => void
  loading: boolean
  error?: string | null
}

export function ChatroomList({ chatrooms, selectedId, onSelect, loading, error }: Props) {
  return (
    <div className="chatroom-list">
      <div className="list-header">
        <h2>群聊</h2>
        {loading && <span className="muted">加载中...</span>}
        {error && <span className="error">{error}</span>}
      </div>
      <div className="list-body">
        {chatrooms.map((room) => (
          <button
            key={room.id}
            className={`list-item ${selectedId === room.id ? 'active' : ''}`}
            onClick={() => onSelect(room)}
          >
            <div className="title">
              <span className="name">{room.name}</span>
              {room.member_count != null && <span className="pill">{room.member_count}</span>}
            </div>
            <div className="meta">
              <span>{room.last_speaker || '—'}</span>
              <span className="muted">{room.last_datetime || '无时间'}</span>
            </div>
            {room.last_message && <div className="snippet">{room.last_message}</div>}
          </button>
        ))}
        {!loading && !chatrooms.length && !error && <p className="muted">暂无群聊</p>}
      </div>
    </div>
  )
}
