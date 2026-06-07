<template>
  <div class="code-editor d-flex flex-column h-100">
    <div class="editor-toolbar d-flex align-items-center gap-2 px-3 py-2 border-bottom bg-light">
      <select v-model="language" class="form-select form-select-sm w-auto">
        <option value="html">HTML</option>
        <option value="css">CSS</option>
        <option value="javascript">JavaScript</option>
        <option value="vue">Vue</option>
      </select>
      <button class="btn btn-sm btn-success" :disabled="loading" @click="runReview">
        Проверить код
      </button>
      <button class="btn btn-sm btn-outline-secondary ms-auto" @click="clearEditor">
        Очистить
      </button>
    </div>
    <div ref="monacoEl" class="flex-grow-1" style="min-height: 0" />
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, watch } from 'vue'
import * as monaco from 'monaco-editor'

const props = defineProps({
  loading: { type: Boolean, default: false },
})
const emit = defineEmits(['review'])

const monacoEl = ref(null)
const language = ref('html')
let editor = null

const DEFAULT_CODE = {
  html: '<!DOCTYPE html>\n<html lang="ru">\n<head>\n  <meta charset="UTF-8">\n  <title>Моя страница</title>\n</head>\n<body>\n  <h1>Привет, мир!</h1>\n</body>\n</html>',
  css: 'body {\n  margin: 0;\n  font-family: sans-serif;\n}\n',
  javascript: '// Введите JavaScript-код\nconsole.log("Hello!");\n',
  vue: '<template>\n  <div>{{ message }}</div>\n</template>\n\n<script setup>\nconst message = "Привет, Vue!";\n<\/script>\n',
}

onMounted(() => {
  editor = monaco.editor.create(monacoEl.value, {
    value: DEFAULT_CODE[language.value],
    language: language.value,
    theme: 'vs-dark',
    fontSize: 14,
    minimap: { enabled: false },
    scrollBeyondLastLine: false,
    automaticLayout: true,
    wordWrap: 'on',
  })
})

watch(language, (lang) => {
  if (!editor) return
  const model = editor.getModel()
  const monacoLang = lang === 'vue' ? 'html' : lang
  monaco.editor.setModelLanguage(model, monacoLang)
  editor.setValue(DEFAULT_CODE[lang] ?? '')
})

function runReview() {
  if (!editor) return
  emit('review', { code: editor.getValue(), language: language.value })
}

function clearEditor() {
  editor?.setValue(DEFAULT_CODE[language.value] ?? '')
}

onBeforeUnmount(() => editor?.dispose())
</script>

<style scoped>
.code-editor { border: 1px solid #dee2e6; border-radius: .5rem; overflow: hidden; }
</style>
