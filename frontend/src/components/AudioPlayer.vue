<script setup lang="ts">
import { computed } from 'vue'
import { mediaUrl } from '../api'

const props = defineProps<{ src?: string; texto?: string; titulo?: string }>()

const url = computed(() => (props.src ? mediaUrl(props.src) : ''))
const soportaTts = typeof window !== 'undefined' && 'speechSynthesis' in window

function hablar(): void {
  if (!props.texto || !soportaTts) return
  speechSynthesis.cancel()
  const utterance = new SpeechSynthesisUtterance(props.texto)
  utterance.lang = 'en-US'
  utterance.rate = 0.85
  speechSynthesis.speak(utterance)
}
</script>

<template>
  <div class="soft-panel flex flex-wrap items-center gap-3 border-l-4 border-l-[#b8912e] bg-[#f4f7fb]">
    <span class="icon-box h-9 w-9 shrink-0 bg-blue-600">
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" aria-hidden="true">
        <path d="M4 10v4m4-7v10m4-14v18m4-14v10m4-7v4" stroke="currentColor" stroke-width="2" stroke-linecap="round" />
      </svg>
    </span>
    <div class="min-w-0 flex-1">
      <p v-if="titulo" class="text-xs font-bold uppercase tracking-wide text-blue-700">
        {{ titulo }}
      </p>
      <audio v-if="url" :src="url" controls class="mt-2 w-full" />
      <div v-else class="text-sm text-slate-600">
        <p class="mb-2">Audio no disponible en el sitio oficial. Podés practicar con síntesis de voz:</p>
        <button class="btn-alt" type="button" :disabled="!texto || !soportaTts" @click="hablar">
          Escuchar consigna (TTS)
        </button>
      </div>
    </div>
  </div>
</template>
