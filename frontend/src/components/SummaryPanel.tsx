import type { FormEvent } from 'react'
import './SummaryPanel.css'
import { MarkdownRenderer } from './MarkdownRenderer'
import type { Settings, SummaryResponse } from '../types'

type Props = {
  chatroomId?: string
  chatroomName?: string
  time: string
  onTimeChange: (v: string) => void
  onSubmit: (e: FormEvent<HTMLFormElement>) => void
  loading: boolean
  error?: string | null
  result?: SummaryResponse | null
  settings: Settings
}

export function SummaryPanel({
  chatroomId,
  chatroomName,
  time,
  onTimeChange,
  onSubmit,
  loading,
  error,
  result,
  settings,
}: Props) {
  return (
    <div className="summary-panel">
      <div className="panel-header">
        <div>
          <h2>聊天总结</h2>
          <p className="muted">{chatroomName || chatroomId || '请选择群聊'}</p>
        </div>
        <div className="settings-chip">
          <span>模型: {settings.model || '未设置'}</span>
          <span>条数: {settings.limit}</span>
        </div>
      </div>

      <form className="summary-form" onSubmit={onSubmit}>
        <label>
          时间范围（YYYY-MM-DD 或 YYYY-MM-DD~YYYY-MM-DD）
          <input
            type="text"
            value={time}
            onChange={(e) => onTimeChange(e.target.value)}
            placeholder="如 2025-01-01~2025-01-07"
            disabled={!chatroomId || loading}
          />
        </label>
        <button type="submit" disabled={!chatroomId || loading}>
          {loading ? '总结中...' : '开始总结'}
        </button>
      </form>

      {error && <div className="error-box">错误：{error}</div>}

      <div className="summary-result">
        {loading && <p className="muted">正在生成总结...</p>}
        {!loading && result && <MarkdownRenderer content={result.summary} />}
        {!loading && !result && <p className="muted">等待开始总结</p>}
      </div>
    </div>
  )
}
