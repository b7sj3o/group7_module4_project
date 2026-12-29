import { useEffect, useState } from 'react'
import { api } from './api.js'
import Keywords from './pages/Keywords.jsx'
import Logs from './pages/Logs.jsx'
import News from './pages/News.jsx'
import Posts from './pages/Posts.jsx'
import Sources from './pages/Sources.jsx'

const PAGES = {
  posts: ['Пости', Posts],
  news: ['Новини', News],
  sources: ['Джерела', Sources],
  keywords: ['Ключові слова', Keywords],
  logs: ['Помилки', Logs],
}

function Login({ onLogin }) {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(event) {
    event.preventDefault()
    setBusy(true)
    try {
      const me = await api('/auth/login', { method: 'POST', body: { username, password } })
      onLogin(me.username)
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <form className="login" onSubmit={submit}>
      <h1>News parser</h1>
      <label htmlFor="username">Логін</label>
      <input id="username" autoComplete="username" value={username} onChange={(e) => setUsername(e.target.value)} autoFocus required />
      <label htmlFor="password">Пароль</label>
      <input id="password" type="password" autoComplete="current-password" value={password} onChange={(e) => setPassword(e.target.value)} required />
      <button className="primary" disabled={busy}>Увійти</button>
      {error && <p className="error" role="alert">{error}</p>}
    </form>
  )
}

export default function App() {
  // undefined - ще перевіряємо сесію, null - не увійшли
  const [user, setUser] = useState(undefined)
  const [page, setPage] = useState('posts')

  useEffect(() => {
    api('/auth/me').then((me) => setUser(me.username), () => setUser(null))
    const onUnauthorized = () => setUser(null)
    window.addEventListener('unauthorized', onUnauthorized)
    return () => window.removeEventListener('unauthorized', onUnauthorized)
  }, [])

  async function logout() {
    await api('/auth/logout', { method: 'POST' }).catch(() => {})
    setUser(null)
  }

  if (user === undefined) return null
  if (user === null) return <Login onLogin={setUser} />

  const Page = PAGES[page][1]
  return (
    <>
      <header>
        <strong>News parser</strong>
        <nav>
          {Object.entries(PAGES).map(([id, [title]]) => (
            <button key={id} aria-current={id === page ? 'page' : undefined} onClick={() => setPage(id)}>
              {title}
            </button>
          ))}
        </nav>
        <span className="meta">{user}</span>
        <button onClick={logout}>Вийти</button>
      </header>
      <main><Page /></main>
    </>
  )
}
