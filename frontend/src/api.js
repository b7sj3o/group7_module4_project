function errorText(detail) {
  if (Array.isArray(detail)) return detail.map((e) => e.msg).join('; ')
  return detail || 'Сервер відповів помилкою'
}

// кука сесії httpOnly: JS її не бачить, браузер сам додає до запитів на той самий домен
export async function api(path, { method = 'GET', body } = {}) {
  const response = await fetch(`/api${path}`, {
    method,
    headers: body ? { 'Content-Type': 'application/json' } : {},
    body: body && JSON.stringify(body),
    signal: AbortSignal.timeout(20_000),
  })
  if (response.status === 204) return null
  const data = await response.json().catch(() => ({}))
  if (!response.ok) {
    const error = new Error(errorText(data.detail))
    error.status = response.status
    if (response.status === 401) window.dispatchEvent(new Event('unauthorized'))
    throw error
  }
  return data
}

// чекає, поки Celery виконає задачу
export async function waitTask(taskId, attempts = 60) {
  for (let i = 0; i < attempts; i++) {
    const task = await api(`/tasks/${taskId}`)
    if (task.status === 'SUCCESS') return task.result
    if (task.status === 'FAILURE') throw new Error(task.error)
    await new Promise((resolve) => setTimeout(resolve, 1000))
  }
  throw new Error('Задача досі в черзі. Перевір, чи запущений воркер')
}
