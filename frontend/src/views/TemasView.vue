<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { api, profileId } from '../api'
import type { ExamItem, Topic } from '../types'

type TopicDetalle = Topic & {
  items: (ExamItem & { key: string; track: string; parte: number })[]
  total_items: number
}

const temas = ref<Topic[]>([])
const area = ref('')
const track = ref('')
const busqueda = ref('')
const seleccionado = ref<TopicDetalle | null>(null)
const mensaje = ref('')

const areas = computed(() => [...new Set(temas.value.map((t) => t.area))].sort())
const filtrados = computed(() =>
  temas.value.filter(
    (t) =>
      (!area.value || t.area === area.value) &&
      (!track.value || t.track.includes(track.value as 'general' | 'itm')) &&
      (!busqueda.value ||
        `${t.titulo_es} ${t.titulo_en} ${t.descripcion_es}`.toLowerCase().includes(busqueda.value.toLowerCase())),
  ),
)

onMounted(() => {
  void api<Topic[]>('/temas').then((data) => (temas.value = data))
})

async function abrir(tema: Topic): Promise<void> {
  seleccionado.value = await api<TopicDetalle>(`/temas/${encodeURIComponent(tema.id)}`)
}

async function revisar(calidad: number): Promise<void> {
  if (!seleccionado.value) return
  await api('/flashcards/review', {
    method: 'POST',
    body: JSON.stringify({ profile_id: profileId(), topic_id: seleccionado.value.id, calidad }),
  })
  mensaje.value = calidad >= 3 ? 'Registrado como dominado.' : 'Lo volveremos a mostrar pronto.'
}
</script>

<template>
  <div class="space-y-6">
    <RouterLink to="/" class="back-link">← Inicio</RouterLink>
    <header class="flex flex-wrap items-center gap-4">
      <span class="icon-box bg-teal-600">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" aria-hidden="true">
          <path d="M4 5.5 12 2l8 3.5-8 3.5-8-3.5Z" stroke="currentColor" stroke-width="2" stroke-linejoin="round" />
          <path d="M7 9v5c0 1.7 2.2 3 5 3s5-1.3 5-3V9" stroke="currentColor" stroke-width="2" stroke-linecap="round" />
        </svg>
      </span>
      <div>
        <h1 class="page-title">Temas del programa</h1>
        <p class="page-subtitle">Gramática, vocabulario, actos de habla y habilidades de ambas variantes.</p>
      </div>
    </header>

    <div class="card flex flex-wrap items-center gap-3">
      <input v-model="busqueda" class="input max-w-xs" placeholder="Buscar tema…" />
      <select v-model="area" class="input max-w-48">
        <option value="">Todas las áreas</option>
        <option v-for="a in areas" :key="a" :value="a">{{ a }}</option>
      </select>
      <select v-model="track" class="input max-w-56">
        <option value="">Ambas variantes</option>
        <option value="general">General</option>
        <option value="itm">Técnico Militar</option>
      </select>
      <span class="chip ml-auto self-center">{{ filtrados.length }} temas</span>
    </div>

    <div class="grid gap-5 lg:grid-cols-2">
      <div class="card max-h-[70vh] overflow-y-auto">
        <button
          v-for="tema in filtrados"
          :key="tema.id"
          class="mb-2 w-full rounded-xl border p-3 text-left transition hover:-translate-y-0.5 hover:border-blue-300 hover:bg-blue-50/60"
          :class="seleccionado?.id === tema.id ? 'border-blue-500 bg-blue-50 shadow-sm' : 'border-slate-200 bg-white/70'"
          type="button"
          @click="abrir(tema)"
        >
          <span class="flex items-center justify-between gap-2">
            <strong class="text-sm">{{ tema.titulo_es }}</strong>
            <span class="chip">{{ tema.area }}</span>
          </span>
          <span class="mt-1 block text-xs text-slate-500">{{ tema.titulo_en }}</span>
        </button>
      </div>

      <div class="card">
        <template v-if="seleccionado">
          <div class="mb-4 flex flex-wrap items-start justify-between gap-3">
            <div>
              <h2 class="text-2xl font-extrabold">{{ seleccionado.titulo_es }}</h2>
              <p class="mt-1 text-sm text-slate-500">{{ seleccionado.titulo_en }} · {{ seleccionado.area }}</p>
            </div>
            <span class="chip">{{ seleccionado.track.join(' + ') }}</span>
          </div>
          <p class="text-sm leading-relaxed text-slate-700">{{ seleccionado.descripcion_es }}</p>
          <div v-if="seleccionado.ejemplos.length" class="soft-panel mt-4">
            <p class="mb-1 text-xs font-semibold uppercase text-slate-500">Ejemplos</p>
            <p v-for="(ejemplo, i) in seleccionado.ejemplos" :key="i" class="text-sm italic">“{{ ejemplo }}”</p>
          </div>
          <div class="mt-5 rounded-xl bg-blue-50/70 p-4">
            <p class="text-sm text-blue-900">
              <strong>{{ seleccionado.total_items }}</strong> ítems de exámenes oficiales relacionados.
            </p>
            <div class="progress-track mt-3">
              <div class="progress-fill" :style="{ width: `${Math.min(100, seleccionado.total_items * 5)}%` }"></div>
            </div>
            <RouterLink class="btn mt-4 inline-block" :to="`/practica?tema=${seleccionado.id}`">Practicar este tema</RouterLink>
          </div>
          <div class="mt-5 border-t pt-4">
            <p class="mb-2 text-sm font-semibold">Repaso espaciado</p>
            <div class="flex flex-wrap gap-2">
              <button class="btn-alt" type="button" @click="revisar(2)">Difícil</button>
              <button class="btn-alt" type="button" @click="revisar(4)">Bien</button>
              <button class="btn" type="button" @click="revisar(5)">Fácil</button>
            </div>
            <p v-if="mensaje" class="mt-2 text-xs text-green-700">{{ mensaje }}</p>
          </div>
          <div v-if="seleccionado.items.length" class="mt-5 border-t pt-4">
            <p class="mb-2 text-sm font-semibold">Ítems vinculados</p>
            <p v-for="item in seleccionado.items.slice(0, 8)" :key="item.key" class="text-xs text-slate-600">
              {{ item.track }} · P{{ item.parte }} #{{ item.n }} — {{ item.prompt }}
            </p>
          </div>
        </template>
        <p v-else class="text-slate-500">Seleccioná un tema para ver el detalle.</p>
      </div>
    </div>
  </div>
</template>
