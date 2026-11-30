<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { api, mediaUrl } from '../api'
import type { Catalogo } from '../types'

const catalogo = ref<Catalogo | null>(null)

onMounted(() => {
  void api<Catalogo>('/catalogo').then((data) => (catalogo.value = data))
})

const pasos = [
  { n: '1', titulo: 'Elegí tu variante', texto: 'General A2+ o Técnico Militar B1+/B2.', color: 'bg-blue-600' },
  { n: '2', titulo: 'Practicá con KEY', texto: '125 ítems oficiales con explicación.', color: 'bg-teal-600' },
  { n: '3', titulo: 'Rendí el simulacro', texto: 'Tiempo real, puntaje y corrección.', color: 'bg-amber-500' },
]

const muestras = [
  { src: 'content/images/general-p5-foto-a.jpg', texto: 'Expresión oral · General' },
  { src: 'content/images/general-p2-senal-6.jpg', texto: 'Señales viales · Reading' },
  { src: 'content/images/itm-p2-000.jpg', texto: 'Documentación técnica · ITM' },
]
</script>

<template>
  <div class="space-y-10">
    <section class="hero">
      <div class="hero-content">
        <p class="eyebrow">Escuela de Idiomas del Ejército · Argentina</p>
        <h1 class="hero-title mt-3">
          Inglés Nivel 3,
          <span>sin complicaciones.</span>
        </h1>
        <p class="mt-4 max-w-xl text-sm leading-relaxed text-blue-100/90 sm:text-base">
          Programa oficial, banco de ítems con KEY, simulacros cronometrados, escritura y oral con
          rúbricas, y repaso espaciado. Todo en un mismo lugar.
        </p>
        <div class="mt-7 flex flex-wrap gap-3">
          <RouterLink class="btn btn-amber" to="/simulacro/general/1">Empezar un simulacro</RouterLink>
          <RouterLink class="btn-alt border-white/40 bg-white/90" to="/temas">Explorar los temas</RouterLink>
        </div>
        <div class="mt-8 grid max-w-lg grid-cols-3 gap-3">
          <div class="stat-tile">
            <strong class="block text-xl font-extrabold text-white">{{ catalogo?.total_items ?? '—' }}</strong>
            <span class="text-[11px] text-blue-100">ítems con KEY</span>
          </div>
          <div class="stat-tile">
            <strong class="block text-xl font-extrabold text-white">{{ catalogo?.total_temas ?? '—' }}</strong>
            <span class="text-[11px] text-blue-100">tópicos</span>
          </div>
          <div class="stat-tile">
            <strong class="block text-xl font-extrabold text-white">10</strong>
            <span class="text-[11px] text-blue-100">modelos oficiales</span>
          </div>
        </div>
      </div>
      <img class="hero-art" src="/hero-illustration.svg" alt="Ilustración de estudio con audífonos, libros y una burbuja de conversación" />
    </section>

    <section>
      <div class="mb-4 flex items-end justify-between gap-4">
        <div>
          <p class="eyebrow text-blue-700">Elegí tu camino</p>
          <h2 class="page-title mt-1">Dos variantes, una misma plataforma</h2>
        </div>
        <p class="hidden text-sm text-slate-500 sm:block">Cada variante tiene sus 5 partes oficiales.</p>
      </div>

      <div class="grid gap-5 lg:grid-cols-2">
        <article v-for="track in catalogo?.tracks ?? []" :key="track.id" class="card card-hover overflow-hidden">
          <div class="relative -mx-5 -mt-5 mb-5 h-36 overflow-hidden">
            <img
              :src="track.id === 'general' ? '/track-general.svg' : '/track-itm.svg'"
              class="h-full w-full object-cover"
              :alt="`Ilustración de ${track.nombre}`"
            />
            <span class="chip chip-soft absolute left-4 top-4">{{ track.equiv }}</span>
          </div>
          <h3 class="text-xl font-extrabold">{{ track.nombre }}</h3>
          <p class="mt-1 text-sm text-slate-500">Programa completo, exámenes, práctica y producción.</p>
          <div class="mt-4 flex flex-wrap gap-2">
            <RouterLink class="btn" :to="`/programa/${track.id}`">Ver programa</RouterLink>
            <RouterLink class="btn-alt" :to="`/simulacro/${track.id}/1`">Hacer simulacro</RouterLink>
            <RouterLink class="btn-alt" :to="`/productiva/${track.id}/writing`">Escritura</RouterLink>
            <RouterLink class="btn-alt" :to="`/productiva/${track.id}/speaking`">Oral</RouterLink>
          </div>
          <div class="mt-5 space-y-2">
            <RouterLink
              v-for="parte in (catalogo?.partes ?? []).filter((p) => p.track === track.id)"
              :key="parte.parte"
              class="group flex items-center gap-3 rounded-xl border border-slate-200/80 bg-white/70 px-3 py-2.5 text-sm transition hover:border-blue-300 hover:bg-blue-50/60"
              :to="`/simulacro/${track.id}/${parte.parte}`"
            >
              <span
                class="grid h-8 w-8 shrink-0 place-items-center rounded-lg text-xs font-extrabold text-white"
                :class="track.id === 'general' ? 'bg-blue-600' : 'bg-indigo-600'"
              >{{ parte.parte }}</span>
              <span class="min-w-0 flex-1 truncate font-semibold text-slate-700">{{ parte.titulo }}</span>
              <span class="shrink-0 text-xs text-slate-500">{{ parte.duracion_min }}' · {{ parte.items || 'producción' }}</span>
              <span class="text-slate-300 transition group-hover:translate-x-1 group-hover:text-blue-600">→</span>
            </RouterLink>
          </div>
        </article>
      </div>
    </section>

    <section class="grid gap-5 lg:grid-cols-3">
      <div v-for="paso in pasos" :key="paso.n" class="card card-hover">
        <div class="flex items-center gap-3">
          <span class="icon-box" :class="paso.color">{{ paso.n }}</span>
          <h3 class="section-heading">{{ paso.titulo }}</h3>
        </div>
        <p class="mt-3 text-sm text-slate-600">{{ paso.texto }}</p>
      </div>
    </section>

    <section class="card">
      <div class="mb-4 flex items-center gap-3">
        <span class="icon-box bg-slate-900">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" aria-hidden="true">
            <rect x="3" y="5" width="18" height="14" rx="3" stroke="currentColor" stroke-width="2" />
            <circle cx="9" cy="11" r="2" fill="currentColor" />
            <path d="m4 18 5-4 4 3 3-2 4 3" stroke="currentColor" stroke-width="2" stroke-linecap="round" />
          </svg>
        </span>
        <div>
          <p class="eyebrow text-blue-700">Material auténtico</p>
          <h2 class="section-heading">Imágenes de los modelos oficiales</h2>
        </div>
      </div>
      <div class="grid gap-4 sm:grid-cols-3">
        <figure v-for="muestra in muestras" :key="muestra.src" class="overflow-hidden rounded-xl border border-slate-200 bg-white">
          <img :src="mediaUrl(muestra.src)" class="h-32 w-full bg-white object-contain p-2" :alt="muestra.texto" />
          <figcaption class="border-t border-slate-100 px-3 py-2 text-xs font-semibold text-slate-600">{{ muestra.texto }}</figcaption>
        </figure>
      </div>
    </section>
  </div>
</template>
