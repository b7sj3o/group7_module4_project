import { useCallback, useEffect, useState } from 'react'
import { api } from './api.js'

// завантажує список і дає run() для дій: помилка показується, список оновлюється
export function useApi(path) {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const load = useCallback(
    () => api(path).then((result) => { setData(result); setError('') }, (e) => setError(e.message)),
    [path],
  )

  useEffect(() => {
    let actual = true
    api(path).then(
      (result) => { if (actual) { setData(result); setError('') } },
      (e) => { if (actual) setError(e.message) },
    )
    return () => { actual = false }
  }, [path])

  async function run(action) {
    setBusy(true)
    try {
      await action()
      await load()
      return true
    } catch (e) {
      setError(e.message)
      return false
    } finally {
      setBusy(false)
    }
  }

  return { data, error, busy, run }
}
