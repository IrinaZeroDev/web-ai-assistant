const BASE = import.meta.env.VITE_API_BASE ?? '/api'

/**
 * Отправляет вопрос и стримит ответ через SSE.
 * @param {string} question
 * @param {Array} history
 * @param {(token: string) => void} onToken
 * @param {(sources: Array) => void} onSources
 * @returns {Promise<void>}
 */
export async function askStream(question, history, onToken, onSources) {
  const resp = await fetch(`${BASE}/ask`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question, history }),
  })
  if (!resp.ok) throw new Error(`HTTP ${resp.status}`)
  await readSSE(resp, onToken, onSources)
}

/**
 * Отправляет код на ревью и стримит ответ.
 */
export async function reviewStream(code, language, onToken, onLint) {
  const resp = await fetch(`${BASE}/review`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ code, language }),
  })
  if (!resp.ok) throw new Error(`HTTP ${resp.status}`)
  await readSSE(resp, onToken, null, onLint)
}

/**
 * Загружает файл корпуса (.jsonl или .txt).
 */
export async function uploadFile(file) {
  const form = new FormData()
  form.append('file', file)
  const resp = await fetch(`${BASE}/upload`, { method: 'POST', body: form })
  if (!resp.ok) throw new Error(`HTTP ${resp.status}`)
  return resp.json()
}

export async function getStats() {
  const resp = await fetch(`${BASE}/stats`)
  return resp.json()
}

async function readSSE(resp, onToken, onSources, onLint) {
  const reader = resp.body.getReader()
  const decoder = new TextDecoder()
  let buf = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    buf += decoder.decode(value, { stream: true })

    const parts = buf.split('\n\n')
    buf = parts.pop()

    for (const part of parts) {
      const lines = part.trim().split('\n')
      let eventType = 'message'
      let dataLine = ''

      for (const line of lines) {
        if (line.startsWith('event: ')) eventType = line.slice(7).trim()
        if (line.startsWith('data: ')) dataLine = line.slice(6).trim()
      }

      if (dataLine === '[DONE]') return

      try {
        const data = JSON.parse(dataLine)
        if (eventType === 'sources' && onSources) onSources(data)
        else if (eventType === 'lint' && onLint) onLint(data.result)
        else if (data.token && onToken) onToken(data.token)
      } catch {}
    }
  }
}
