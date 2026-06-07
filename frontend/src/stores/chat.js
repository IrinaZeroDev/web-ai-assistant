import { defineStore } from 'pinia'
import { ref } from 'vue'
import { askStream, reviewStream } from '../api/index.js'

export const useChatStore = defineStore('chat', () => {
  const messages = ref([])
  const loading = ref(false)
  const error = ref(null)

  function addMessage(role, content, sources = [], lintResult = null) {
    messages.value.push({ id: Date.now(), role, content, sources, lintResult })
  }

  async function ask(question) {
    if (!question.trim() || loading.value) return
    error.value = null
    addMessage('user', question)

    const assistantMsg = { id: Date.now() + 1, role: 'assistant', content: '', sources: [], lintResult: null }
    messages.value.push(assistantMsg)
    loading.value = true

    try {
      await askStream(
        question,
        messages.value.slice(0, -1).map(m => ({ role: m.role, content: m.content })),
        (token) => { assistantMsg.content += token },
        (sources) => { assistantMsg.sources = sources },
      )
    } catch (e) {
      assistantMsg.content = `Ошибка: ${e.message}`
      error.value = e.message
    } finally {
      loading.value = false
    }
  }

  async function review(code, language) {
    if (!code.trim() || loading.value) return
    error.value = null
    addMessage('user', `Проверь мой ${language.toUpperCase()}-код`)

    const assistantMsg = { id: Date.now() + 1, role: 'assistant', content: '', sources: [], lintResult: null }
    messages.value.push(assistantMsg)
    loading.value = true

    try {
      await reviewStream(
        code,
        language,
        (token) => { assistantMsg.content += token },
        (lint) => { assistantMsg.lintResult = lint },
      )
    } catch (e) {
      assistantMsg.content = `Ошибка: ${e.message}`
      error.value = e.message
    } finally {
      loading.value = false
    }
  }

  function clear() {
    messages.value = []
    error.value = null
  }

  return { messages, loading, error, ask, review, clear }
})
