<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, RouterLink } from 'vue-router'
import { api, profileId } from '../api'
import type { ExamItem } from '../types'

type PracticaItem = ExamItem & { key: string; track: string; parte: number; tarea: string }

const route = useRoute()
const items = ref<PracticaItem[]>([])
const indice = ref(0)
const elegida = ref('')
const mostrada = ref(false)
const track = ref('')
const tema = ref(String(route.query.tema ?? ''))
const cargando = ref(false)

const actual = computed(() => items.value[indice.value] ?? null)
const esMultiple = computed(() => Boolean(actual.value && Object.keys(actual.value.options).length))

async function cargar(): Promise<void> {
  cargando.value = true
  const params = new URLSearchParams({ limite: '60' })
  if (track.value) params.set('track', track.value)
  if (tema.value) params.set('tema', tema.value)
  items.value = await api<PracticaItem[]>(`/items?${params}`)
  indice.value = 0
  elegida.value = ''
  mostrada.value = false
  cargando.value = false
}

function verificar(): void {
  mostrada.value = true
}

function siguiente(): void {
  indice.value = (indice.value + 1) % Math.max(items.value.length, 1)
  elegida.value = ''
  mostrada.value = false
}

async function registrar(calidad: number): Promise<void> {
  if (!actual.value) return
  const id = `practica-${actual.value.key}`
  await api('/flashcards/review', {
    method: 'POST',
    body: JSON.stringify({ profile_id: profileId(), topic_id: id, calidad }),
  })
  siguiente()
}

watch([track, tema], () => void cargar())
onMounted(() => void cargar())
</script>

<template>
  <div class="space-y-6">
    <RouterLink to="/" class="back-link">← Inicio</RouterLink>
    <header class="flex flex-wrap items-center gap-4">
      <span class="icon-box bg-sky-600">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" aria-hidden="true">
          <path d="M5 12.5 10 17l9-10" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" />
        </svg>
      </span>
      <div>
        <h1 class="page-title">Práctica por tópico</h1>
        <p class="page-subtitle">Ítems oficiales con corrección inmediata y repaso espaciado.</p>
      </div>
    </header>
    <div class="card flex flex-wrap gap-3">
      <select v-model="track" class="input max-w-56">
        <option value="">Ambas variantes</option>
        <option value="general">General</option>
        <option value="itm">Técnico Militar</option>
      </select>
      <input v-model="tema" class="input max-w-72" placeholder="ID del tema (ej. present-perfect-simple)" />
    </div>

    <div v-if="cargando" class="card text-slate-500">Cargando…</div>
    <div v-else-if="actual" class="card card-hover">
      <div class="flex flex-wrap items-center gap-2">
        <span class="chip">{{ actual.track === 'itm' ? 'ITM' : 'General' }}</span>
        <span class="chip">Parte {{ actual.parte }}</span>
        <span class="chip">Ítem {{ actual.n }}</span>
        <span v-if="items.length" class="ml-auto text-xs font-semibold text-slate-500">{{ indice + 1 }} / {{ items.length }}</span>
      </div>
      <div class="progress-track mt-3">
        <div class="progress-fill" :style="{ width: `${((indice + 1) / Math.max(items.length, 1)) * 100}%` }"></div>
      </div>
      <p class="mt-5 text-lg font-semibold text-slate-800">{{ actual.prompt }}</p>

      <div v-if="esMultiple" class="mt-4 grid gap-2 sm:grid-cols-2">
        <label
          v-for="(texto, clave) in actual.options"
          :key="clave"
          class="answer-option flex items-start gap-3"
          :class="mostrada && clave === actual.answer ? 'is-correct' : mostrada && clave === elegida ? 'is-wrong' : ''"
        >
          <input v-model="elegida" type="radio" :name="actual.key" :value="clave" class="mt-1" :disabled="mostrada" />
          <span><strong>{{ clave }}.</strong> {{ texto }}</span>
        </label>
      </div>
      <input v-else v-model="elegida" class="input mt-4" :disabled="mostrada" placeholder="Tu respuesta…" />

      <div v-if="mostrada" class="mt-5 text-sm" :class="String(elegida).toLowerCase() === String(actual.answer).toLowerCase() ? 'feedback-ok' : 'feedback-bad'">
        <strong>Respuesta correcta:</strong> {{ actual.answer }}
        <span v-if="actual.alternatives?.length"> (también: {{ actual.alternatives.join(', ') }})</span>
        <p v-if="actual.explicacion_es" class="mt-1 text-xs">{{ actual.explicacion_es }}</p>
        <div class="mt-3 flex flex-wrap gap-2">
          <button class="btn-alt" type="button" @click="registrar(2)">Difícil</button>
          <button class="btn-alt" type="button" @click="registrar(4)">Bien</button>
          <button class="btn" type="button" @click="registrar(5)">Fácil</button>
        </div>
      </div>
      <button v-else class="btn mt-5" type="button" :disabled="!elegida" @click="verificar">Corregir</button>
      <button class="btn-alt ml-2 mt-5" type="button" @click="siguiente">Saltar</button>
    </div>
    <div v-else class="card text-slate-500">No hay ítems con esos filtros.</div>
  </div>
</template>
