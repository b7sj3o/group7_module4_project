import { useState } from 'react'
import { api, waitTask } from '../api.js'
import { useApi } from '../useApi.js'

const LIMIT = 20

async function collect() {
  const { task_id } = await api('/news/collect', { method: 'POST' })
  const sources = await waitTask(task_id)
  await Promise.all(Object.values(sources).map((id) => waitTask(id)))
}

async function generate(newsId) {
  const { task_id } = await api(`/generate/${newsId}`, { method: 'POST' })
  const result = await waitTask(task_id, 90)
  if (result.error) throw new Error(result.error)
  if (!result.post_id) throw new Error('AI вирішив, що це не новина: пост не створено')
}

export default function News() {
  const [filter, setFilter] = useState('')
  const [offset, setOffset] = useState(0)
  const { data, error, busy, run } = useApi(
    `/news?limit=${LIMIT}&offset=${offset}${filter && `&is_relevant=${filter}`}`,
  )

  return (
    <>
      <h1>Новини</h1>
      <div className="row">
        <select value={filter} onChange={(e) => { setFilter(e.target.value); setOffset(0) }} aria-label="Фільтр">
          <option value="">Усі</option>
          <option value="true">Підійшли</option>
          <option value="false">Відсіяні</option>
        </select>
        <span className="grow" />
        <button className="primary" disabled={busy} onClick={() => run(collect)}>
          {busy ? 'Працюю…' : 'Зібрати зараз'}
        </button>
      </div>
      {error && <p className="error" role="alert">{error}</p>}
      <ul className="list">
        {data?.map((item) => (
          <li key={item.id} className={item.is_relevant ? '' : 'muted'}>
            <div className="grow">
              {item.url ? <a href={item.url} target="_blank" rel="noreferrer">{item.title}</a> : item.title}
              <div className="meta">
                {new Date(item.published_at).toLocaleString('uk-UA')}
                {item.language && ` · ${item.language}`}
                {!item.is_relevant && ' · відсіяно'}
              </div>
            </div>
            <button disabled={busy} onClick={() => run(() => generate(item.id))}>Згенерувати пост</button>
          </li>
        ))}
      </ul>
      {data?.length === 0 && <p className="meta">Новин немає.</p>}
      <div className="row">
        <button disabled={offset === 0} onClick={() => setOffset(offset - LIMIT)}>Новіші</button>
        <button disabled={!data || data.length < LIMIT} onClick={() => setOffset(offset + LIMIT)}>Старіші</button>
      </div>
    </>
  )
}
