import { useApi } from '../useApi.js'

const STAGES = { collect: 'Збір', generate: 'Генерація', publish: 'Публікація' }

export default function Logs() {
  const { data, error } = useApi('/logs')

  return (
    <>
      <h1>Помилки</h1>
      {error && <p className="error" role="alert">{error}</p>}
      <ul className="list">
        {data?.map((log) => (
          <li key={log.id}>
            <div className="grow">
              <span className="tag">{STAGES[log.stage] ?? log.stage}</span> {log.message}
              <div className="meta">{new Date(log.created_at).toLocaleString('uk-UA')}</div>
            </div>
          </li>
        ))}
      </ul>
      {data?.length === 0 && <p className="meta">Помилок немає.</p>}
    </>
  )
}
