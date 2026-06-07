<template>
  <div class="app d-flex flex-column vh-100">
    <!-- Header -->
    <header class="navbar navbar-dark bg-primary px-3 py-2 flex-shrink-0">
      <span class="navbar-brand mb-0 fs-6 fw-bold">⚡ Web AI Ассистент — кафедра ИСТ ДГТУ</span>
      <div class="d-flex gap-2">
        <button
          v-for="tab in tabs"
          :key="tab.id"
          class="btn btn-sm"
          :class="activeTab === tab.id ? 'btn-light' : 'btn-outline-light'"
          @click="activeTab = tab.id"
        >{{ tab.label }}</button>
      </div>
    </header>

    <!-- Чат -->
    <div v-show="activeTab === 'chat'" class="flex-grow-1 overflow-hidden">
      <ChatWindow
        :messages="store.messages"
        :loading="store.loading"
        @send="store.ask"
        @clear="store.clear"
      />
    </div>

    <!-- Редактор + превью -->
    <div v-show="activeTab === 'editor'" class="flex-grow-1 overflow-hidden d-flex gap-0">
      <div class="editor-col h-100" style="width:50%">
        <CodeEditor :loading="store.loading" @review="handleReview" />
      </div>
      <div class="preview-col h-100 border-start" style="width:50%">
        <PreviewPane :code="previewCode" />
      </div>
    </div>

    <!-- Загрузка корпуса -->
    <div v-show="activeTab === 'upload'" class="flex-grow-1 p-4">
      <div class="card mx-auto" style="max-width:540px">
        <div class="card-body">
          <h5 class="card-title">Загрузка базы знаний</h5>
          <p class="text-muted small">Загрузите файл .jsonl (чанки) или .txt (текст) для пополнения корпуса ассистента.</p>
          <input type="file" class="form-control mb-3" accept=".jsonl,.txt" @change="onFileChange" />
          <button class="btn btn-primary w-100" :disabled="!uploadFile || uploading" @click="doUpload">
            {{ uploading ? 'Загружаю...' : 'Загрузить' }}
          </button>
          <div v-if="uploadResult" class="alert mt-3 mb-0" :class="uploadResult.error ? 'alert-danger' : 'alert-success'">
            {{ uploadResult.message }}
          </div>
          <div v-if="stats" class="mt-3 text-muted small">
            В базе знаний: <strong>{{ stats.count }}</strong> чанков
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useChatStore } from './stores/chat.js'
import { uploadFile as apiUpload, getStats } from './api/index.js'
import ChatWindow from './components/ChatWindow.vue'
import CodeEditor from './components/CodeEditor.vue'
import PreviewPane from './components/PreviewPane.vue'

const store = useChatStore()
const activeTab = ref('chat')
const tabs = [
  { id: 'chat', label: 'Чат' },
  { id: 'editor', label: 'Редактор + превью' },
  { id: 'upload', label: 'База знаний' },
]

// Редактор: код для превью
const previewCode = ref('')

function handleReview({ code, language }) {
  if (language === 'html') previewCode.value = code
  store.review(code, language)
  activeTab.value = 'chat'
}

// Загрузка корпуса
const uploadFile = ref(null)
const uploading = ref(false)
const uploadResult = ref(null)
const stats = ref(null)

function onFileChange(e) {
  uploadFile.value = e.target.files[0] ?? null
  uploadResult.value = null
}

async function doUpload() {
  if (!uploadFile.value) return
  uploading.value = true
  uploadResult.value = null
  try {
    const res = await apiUpload(uploadFile.value)
    uploadResult.value = { message: `Добавлено ${res.chunks_added} чанков. Всего в базе: ${res.collection_size}.` }
    stats.value = { count: res.collection_size }
  } catch (e) {
    uploadResult.value = { error: true, message: `Ошибка: ${e.message}` }
  } finally {
    uploading.value = false
  }
}

onMounted(async () => {
  try { stats.value = await getStats() } catch {}
})
</script>

<style>
* { box-sizing: border-box; }
body { margin: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }
.app { overflow: hidden; }
.editor-col, .preview-col { overflow: hidden; }
</style>
