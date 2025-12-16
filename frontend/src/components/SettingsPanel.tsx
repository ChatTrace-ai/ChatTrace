import type { FormEvent } from 'react'
import './SettingsPanel.css'
import type { Settings } from '../types'

type Props = {
  open: boolean
  settings: Settings
  onChange: (s: Settings) => void
  onClose: () => void
}

export function SettingsPanel({ open, settings, onChange, onClose }: Props) {
  const update = (patch: Partial<Settings>) => onChange({ ...settings, ...patch })

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault()
    onClose()
  }

  if (!open) return null

  return (
    <div className="settings-backdrop">
      <div className="settings-card">
        <div className="settings-header">
          <h3>设置</h3>
          <button className="ghost" onClick={onClose}>
            关闭
          </button>
        </div>
        <form className="settings-form" onSubmit={handleSubmit}>
          <label>
            模型名称
            <input
              type="text"
              value={settings.model}
              onChange={(e) => update({ model: e.target.value })}
              placeholder="如 kimi"
            />
          </label>
          <label>
            API Key
            <input
              type="password"
              value={settings.apiKey}
              onChange={(e) => update({ apiKey: e.target.value })}
              placeholder="可留空使用后端配置"
            />
          </label>
          <label>
            系统提示词
            <textarea
              value={settings.systemPrompt}
              onChange={(e) => update({ systemPrompt: e.target.value })}
              placeholder="可选，覆盖默认总结提示词"
              rows={3}
            />
          </label>
          <label>
            最大记录数
            <input
              type="number"
              min={1}
              max={1000}
              value={settings.limit}
              onChange={(e) => update({ limit: Number(e.target.value) })}
            />
          </label>
          <div className="settings-actions">
            <button type="submit">保存</button>
          </div>
        </form>
      </div>
    </div>
  )
}
