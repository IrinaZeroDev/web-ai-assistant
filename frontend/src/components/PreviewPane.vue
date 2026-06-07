<template>
  <div class="preview-pane d-flex flex-column h-100">
    <div class="d-flex align-items-center px-3 py-2 border-bottom bg-light gap-2">
      <span class="fw-semibold small">Предпросмотр HTML</span>
      <button class="btn btn-sm btn-outline-primary ms-auto" @click="refresh">Обновить</button>
    </div>
    <iframe ref="frame" class="flex-grow-1 border-0 w-100" sandbox="allow-scripts" />
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'

const props = defineProps({
  code: { type: String, default: '' },
})

const frame = ref(null)

function refresh() {
  if (!frame.value) return
  const doc = frame.value.contentDocument || frame.value.contentWindow.document
  doc.open()
  doc.write(props.code)
  doc.close()
}

watch(() => props.code, refresh, { immediate: true })
</script>

<style scoped>
.preview-pane { border: 1px solid #dee2e6; border-radius: .5rem; overflow: hidden; }
iframe { min-height: 0; }
</style>
