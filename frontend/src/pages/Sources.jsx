import { useState } from 'react'
import { api } from '../api.js'
import { useApi } from '../useApi.js'

const EMPTY = { type: 'rss', name: '', url: '' }

export default function Sources() {
  const { data, error, busy, run } = useApi('/sources')
  const [form, setForm] = useState(EMPTY)
  const change = (e) => setForm({ ...form, [e.target.name]: e.target.value })

  async function add(event) {
    event.preventDefault()
    if (await run(() => api('/sources', { method: 'POST', body: form }))) setForm(EMPTY)
  }

  return (
    <>
      <h1>Джерела</h1>
      <form className="row" onSubmit={add}>
        <select name="type" value={form.type} onChange={change} aria-label="Тип">
          <option value="rss">RSS</option>
          <option value="tg">Telegram</option>
        </select>
        <input name="name" value={form.name} onChange={change} placeholder="Назва" aria-label="Назва" required />
        <input className="grow" name="url" value={form.url} onChange={change} aria-label="Адреса" required
          placeholder={form.type === 'rss' ? 'https://ain.ua/feed/' : '@channel'} />
        <button className="primary" disabled={busy}>Додати</button>
      </form>
      {error && <p className="error" role="alert">{error}</p>}
      <ul className="list">
        {data?.map((source) => (
          <li key={source.id} className={source.enabled ? '' : 'muted'}>
            <div className="grow">
              <b>{source.name}</b> <span className="tag">{source.type}</span>
              <div className="meta">{source.url}</div>
            </div>
            <button disabled={busy}
              onClick={() => run(() => api(`/sources/${source.id}`, { method: 'PATCH', body: { enabled: !source.enabled } }))}>
              {source.enabled ? 'Вимкнути' : 'Увімкнути'}
            </button>
            <button className="danger" disabled={busy}
              onClick={() => run(() => api(`/sources/${source.id}`, { method: 'DELETE' }))}>
              Видалити
            </button>
          </li>
        ))}
      </ul>
      {data?.length === 0 && <p className="meta">Додай перше джерело: RSS-стрічку або публічний канал.</p>}
    </>
  )
}
