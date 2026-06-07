<template>
  <div class="chat-window d-flex flex-column h-100">
    <div ref="scrollEl" class="chat-messages flex-grow-1 overflow-auto p-3">
      <div v-if="messages.length === 0" class="text-center text-muted mt-5">
        <div class="fs-1 mb-2">💬</div>
        <p>Задай вопрос по HTML, CSS, JavaScript, Bootstrap или Vue.js</p>
      </div>

      <div
        v-for="msg in messages"
        :key="msg.id"
        class="message mb-3"
        :class="msg.role === 'user' ? 'message--user' : 'message--assistant'"
      >
        <div class="message__bubble" v-html="renderContent(msg.content)" />

        <!-- Результат линтера -->
        <div v-if="msg.lintResult" class="lint-result mt-1 small">
          <strong>Линтер:</strong>
          <pre class="mb-0">{{ msg.lintResult }}</pre>
        </div>

        <!-- Источники из базы знаний -->
        <div v-if="msg.sources?.length" class="sources mt-1 small text-muted">
          <span>Источники: </span>
          <span v-for="(s, i) in msg.sources" :key="i">
            {{ s.title || s.source }}{{ i < msg.sources.length - 1 ? ', ' : '' }}
          </span>
        </div>
      </div>

      <div v-if="loading" class="message message--assistant mb-3">
        <div class="message__bubble">
          <span class="typing-dot" /><span class="typing-dot" /><span class="typing-dot" />
        </div>
      </div>
    </div>

    <!-- Поле ввода -->
    <div class="chat-input border-top p-3">
      <div class="input-group">
        <textarea
          v-model="input"
          class="form-control"
          rows="2"
          placeholder="Задай вопрос или вставь код для проверки..."
          @keydown.enter.exact.prevent="submit"
        />
        <button class="btn btn-primary" :disabled="loading || !input.trim()" @click="submit">
          Отправить
        </button>
      </div>
      <div class="d-flex gap-2 mt-2">
        <button class="btn btn-sm btn-outline-secondary" @click="$emit('clear')">Очистить чат</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, nextTick } from 'vue'
import MarkdownIt from 'markdown-it'
import hljs from 'highlight.js'

const props = defineProps({
  messages: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
})
const emit = defineEmits(['send', 'clear'])

const input = ref('')
const scrollEl = ref(null)

const md = new MarkdownIt({
  highlight(code, lang) {
    if (lang && hljs.getLanguage(lang)) {
      return `<pre class="hljs"><code>${hljs.highlight(code, { language: lang }).value}</code></pre>`
    }
    return `<pre class="hljs"><code>${md.utils.escapeHtml(code)}</code></pre>`
  },
})

function renderContent(text) {
  return md.render(text || '')
}

function submit() {
  const q = input.value.trim()
  if (!q) return
  emit('send', q)
  input.value = ''
}

watch(
  () => props.messages.length,
  () => nextTick(() => {
    if (scrollEl.value) scrollEl.value.scrollTop = scrollEl.value.scrollHeight
  }),
)
</script>

<style scoped>
.chat-messages { min-height: 0; }

.message--user { display: flex; flex-direction: column; align-items: flex-end; }
.message--assistant { display: flex; flex-direction: column; align-items: flex-start; }

.message__bubble {
  max-width: 85%;
  padding: .6rem 1rem;
  border-radius: 1rem;
  word-break: break-word;
}
.message--user .message__bubble {
  background: #0d6efd;
  color: #fff;
  border-bottom-right-radius: .25rem;
}
.message--assistant .message__bubble {
  background: #f1f3f5;
  border-bottom-left-radius: .25rem;
}

.lint-result { background: #fff3cd; border-radius: .4rem; padding: .4rem .6rem; max-width: 85%; }
.sources { max-width: 85%; }

.typing-dot {
  display: inline-block;
  width: 8px; height: 8px;
  border-radius: 50%;
  background: #999;
  margin: 0 2px;
  animation: blink 1.2s infinite;
}
.typing-dot:nth-child(2) { animation-delay: .2s; }
.typing-dot:nth-child(3) { animation-delay: .4s; }
@keyframes blink { 0%,80%,100% { opacity: .2 } 40% { opacity: 1 } }
</style>
