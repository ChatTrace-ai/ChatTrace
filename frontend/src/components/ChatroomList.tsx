import './ChatroomList.css'
import type { ChatRoom } from '../types'
import { FaThumbtack } from 'react-icons/fa'

type Props = {
  chatrooms: ChatRoom[]
  selectedId?: string
  onSelect: (room: ChatRoom) => void
  loading: boolean
  error?: string | null
  pinnedIds: Set<string>
  onTogglePin: (id: string) => void
}

export function ChatroomList({
  chatrooms,
  selectedId,
  onSelect,
  loading,
  error,
  pinnedIds,
  onTogglePin,
}: Props) {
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
            <div className="row1">
              <span className="name">{room.name}</span>
              <button
                type="button"
                className={`pin ${pinnedIds.has(room.id) ? 'pinned' : ''}`}
                onClick={(e) => {
                  e.stopPropagation()
                  onTogglePin(room.id)
                }}
                aria-label="置顶"
              >
                <FaThumbtack
                  size={14}
                  color={pinnedIds.has(room.id) ? '#2563eb' : 'transparent'}
                  style={{
                    stroke: pinnedIds.has(room.id) ? 'none' : '#475569',
                    strokeWidth: pinnedIds.has(room.id) ? 0 : 22,
                  }}
                />
              </button>
            </div>
            <div className="row2">
              <div className="row2-left">
                <span className="badge">{room.member_count != null ? `${room.member_count}人` : '—'}</span>
                {pinnedIds.has(room.id) && <span className="pin-badge">已置顶</span>}
              </div>
              <span className="muted time">{room.last_datetime || '无时间'}</span>
            </div>
            <div className="row3">
              <span className="snippet">
                {room.last_speaker || room.last_message
                  ? `${room.last_speaker || ''}${room.last_speaker && room.last_message ? ': ' : ''}${room.last_message || ''}`
                  : '暂无消息'}
              </span>
            </div>
          </button>
        ))}
        {!loading && !chatrooms.length && !error && <p className="muted">暂无群聊</p>}
      </div>
    </div>
  )
}
