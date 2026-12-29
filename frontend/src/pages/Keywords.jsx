import { useState } from 'react'
import { api } from '../api.js'
import { useApi } from '../useApi.js'

export default function Keywords() {
  const { data, error, busy, run } = useApi('/keywords')
  const [word, setWord] = useState('')

  async function add(event) {
    event.preventDefault()
    if (await run(() => api('/keywords', { method: 'POST', body: { word } }))) setWord('')
  }

  return (
    <>
      <h1>Ключові слова</h1>
      <p className="meta">
        Новина проходить далі, якщо містить хоча б одне слово. Слова до трьох літер шукаються цілими, довші - з будь-яким
        закінченням. Порожній список пропускає все.
      </p>
      <form className="row" onSubmit={add}>
        <input className="grow" value={word} onChange={(e) => setWord(e.target.value)} placeholder="ракет" aria-label="Слово" required />
        <button className="primary" disabled={busy}>Додати</button>
      </form>
      {error && <p className="error" role="alert">{error}</p>}
      <ul className="chips">
        {data?.map((keyword) => (
          <li key={keyword.id}>
            {keyword.word}
            <button disabled={busy} aria-label={`Видалити ${keyword.word}`}
              onClick={() => run(() => api(`/keywords/${keyword.id}`, { method: 'DELETE' }))}>×</button>
          </li>
        ))}
      </ul>
    </>
  )
}
