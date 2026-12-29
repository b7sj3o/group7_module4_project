import { useState } from 'react'
import { api, waitTask } from '../api.js'
import { useApi } from '../useApi.js'

const STATUSES = { new: 'Чекає публікації', published: 'Опубліковано', failed: 'Помилка' }

async function publish(postId) {
  const { task_id } = await api(`/posts/${postId}/publish`, { method: 'POST' })
  const { result } = await waitTask(task_id)
  if (result === 'failed') throw new Error('Не вдалося опублікувати, причина на сторінці «Помилки»')
}

function Post({ post, busy, run }) {
  const [text, setText] = useState(null)
  const published = post.status === 'published'

  async function save() {
    const body = { generated_text: text }
    if (await run(() => api(`/posts/${post.id}`, { method: 'PATCH', body }))) setText(null)
  }

  return (
    <li className="post">
      <div className="row">
        <span className={`tag ${post.status}`}>{STATUSES[post.status]}</span>
        <span className="meta grow">{post.news.title}</span>
      </div>
      {text === null
        ? <p className="text">{post.generated_text || 'Тексту ще немає'}</p>
        : <textarea value={text} onChange={(e) => setText(e.target.value)} rows={8} maxLength={4000} aria-label="Текст поста" />}
      {!published && text === null && (
        <div className="row">
          <button className="primary" disabled={busy || !post.generated_text} onClick={() => run(() => publish(post.id))}>
            Опублікувати
          </button>
          <button disabled={busy} onClick={() => setText(post.generated_text)}>Редагувати</button>
        </div>
      )}
      {text !== null && (
        <div className="row">
          <button className="primary" disabled={busy || !text.trim()} onClick={save}>Зберегти</button>
          <button onClick={() => setText(null)}>Скасувати</button>
        </div>
      )}
      {published && <div className="meta">{new Date(post.published_at).toLocaleString('uk-UA')}</div>}
    </li>
  )
}

export default function Posts() {
  const [status, setStatus] = useState('')
  const { data, error, busy, run } = useApi(`/posts?limit=50${status && `&status=${status}`}`)

  return (
    <>
      <h1>Пости</h1>
      <div className="row">
        <select value={status} onChange={(e) => setStatus(e.target.value)} aria-label="Статус">
          <option value="">Усі</option>
          <option value="new">Чекають публікації</option>
          <option value="published">Опубліковані</option>
          <option value="failed">З помилкою</option>
        </select>
      </div>
      {error && <p className="error" role="alert">{error}</p>}
      <ul className="list">
        {data?.map((post) => <Post key={post.id} post={post} busy={busy} run={run} />)}
      </ul>
      {data?.length === 0 && <p className="meta">Постів немає. Вони з'являться після збору новин.</p>}
    </>
  )
}
