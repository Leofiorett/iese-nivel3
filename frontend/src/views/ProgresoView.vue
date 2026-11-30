<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { api, profileId } from '../api'

interface Progreso {
  intentos: number
  promedio: number
  por_track: Record<string, { intentos: number; promedio: number }>
  ultimos: { id: number; track: string; parte: number; puntaje: number; correctas: number; total: number; finished_at: string }[]
  submissions: number
  flashcards_pendientes: number
}

const datos = ref<Progreso | null>(null)
onMounted(() => {
  void api<Progreso>(`/progreso/${encodeURIComponent(profileId())}`).then((data) => (datos.value = data))
})
</script>

<template>
  <div class="space-y-6">
    <RouterLink to="/" class="back-link">← Inicio</RouterLink>
    <header class="flex flex-wrap items-center gap-4">
      <span class="icon-box bg-emerald-600">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" aria-hidden="true">
          <path d="M5 19V9m7 10V5m7 14v-7" stroke="currentColor" stroke-width="3" stroke-linecap="round" />
        </svg>
      </span>
      <div>
        <h1 class="page-title">Tu progreso</h1>
        <p class="page-subtitle">Un vistazo rápido a tu práctica y tus resultados.</p>
      </div>
    </header>

    <div v-if="datos" class="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      <div class="card card-hover border-t-4 border-t-blue-500">
        <p class="text-xs font-bold uppercase tracking-wide text-slate-500">Simulacros</p>
        <p class="mt-2 text-3xl font-extrabold text-blue-700">{{ datos.intentos }}</p>
      </div>
      <div class="card card-hover border-t-4 border-t-teal-500">
        <p class="text-xs font-bold uppercase tracking-wide text-slate-500">Promedio</p>
        <p class="mt-2 text-3xl font-extrabold text-teal-700">{{ datos.promedio }}</p>
      </div>
      <div class="card card-hover border-t-4 border-t-amber-500">
        <p class="text-xs font-bold uppercase tracking-wide text-slate-500">Producciones</p>
        <p class="mt-2 text-3xl font-extrabold text-amber-600">{{ datos.submissions }}</p>
      </div>
      <div class="card card-hover border-t-4 border-t-rose-500">
        <p class="text-xs font-bold uppercase tracking-wide text-slate-500">Flashcards pendientes</p>
        <p class="mt-2 text-3xl font-extrabold text-rose-600">{{ datos.flashcards_pendientes }}</p>
      </div>
    </div>

    <section v-if="datos && Object.keys(datos.por_track).length" class="card">
      <h2 class="section-heading mb-4">Por variante</h2>
      <div v-for="(valor, track) in datos.por_track" :key="track" class="mb-4 last:mb-0">
        <div class="mb-1 flex justify-between text-sm">
          <strong class="capitalize">{{ track }}</strong>
          <span class="text-slate-500">{{ valor.intentos }} intentos · {{ valor.promedio }}/20</span>
        </div>
        <div class="progress-track">
          <div class="progress-fill" :style="{ width: `${Math.min(100, valor.promedio * 5)}%` }"></div>
        </div>
      </div>
    </section>

    <section class="card">
      <h2 class="mb-3 text-lg font-bold">Últimos intentos</h2>
      <p v-if="!datos?.ultimos.length" class="text-sm text-slate-500">Todavía no hiciste simulacros.</p>
      <table v-else class="w-full text-left text-sm">
        <thead><tr class="border-b"><th>Fecha</th><th>Variante</th><th>Parte</th><th>Puntaje</th></tr></thead>
        <tbody>
          <tr v-for="intento in datos.ultimos" :key="intento.id" class="border-b border-slate-100">
            <td>{{ new Date(intento.finished_at).toLocaleString() }}</td>
            <td class="capitalize">{{ intento.track }}</td>
            <td>{{ intento.parte }}</td>
            <td><strong>{{ intento.puntaje }}</strong> / {{ intento.correctas }}-{{ intento.total }}</td>
          </tr>
        </tbody>
      </table>
    </section>
  </div>
</template>
