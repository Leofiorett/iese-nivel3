<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { api, assetUrl, mediaUrl } from '../api'
import type { Catalogo } from '../types'

const catalogo = ref<Catalogo | null>(null)

onMounted(() => {
  void api<Catalogo>('/catalogo').then((data) => (catalogo.value = data))
})

const pasos = [
  { n: '01', titulo: 'Elegí la variante', texto: 'General A2+ o Técnico Militar B1+/B2.', color: 'bg-blue-700' },
  { n: '02', titulo: 'Estudiá con el programa', texto: 'Contenidos, objetivos y evaluación oficiales.', color: 'bg-teal-700' },
  { n: '03', titulo: 'Practicá con KEY', texto: '125 ítems de modelos reales con corrección.', color: 'bg-[#8c6a1d]' },
  { n: '04', titulo: 'Rendí el simulacro', texto: 'Tiempo, puntaje y devolución inmediata.', color: 'bg-[#0b1f3a]' },
]

const muestras = [
  { src: 'content/images/campus-31367511.jpg', texto: 'Aula universitaria · estudio compartido' },
  { src: 'content/images/campus-6684506.jpg', texto: 'Biblioteca · trabajo en equipo' },
  { src: 'content/images/campus-8197498.jpg', texto: 'Clase de idiomas · conversación' },
  { src: 'content/images/campus-6238043.jpg', texto: 'Compañeros · práctica de inglés' },
  { src: 'content/images/campus-5537553.jpg', texto: 'Estudiantes · cuadernos y tablets' },
  { src: 'content/images/campus-6238021.jpg', texto: 'Campus · intercambio académico' },
]
</script>

<template>
  <div class="space-y-12">
    <section class="hero">
      <div class="hero-content">
        <p class="eyebrow">Escuela de Idiomas del Ejército Argentino</p>
        <div class="gold-rule my-4"></div>
        <h1 class="hero-title mt-3">
          Formación idiomática
          <span>con rigor institucional.</span>
        </h1>
        <p class="mt-5 max-w-xl text-sm leading-relaxed text-blue-100/90 sm:text-base">
          Programa oficial, banco de ítems con KEY, simulacros cronometrados, escritura y oral con
          rúbricas, y repaso espaciado. Comprensión auditiva con voces humanas femenina y masculina.
        </p>
        <div class="mt-7 flex flex-wrap gap-3">
          <RouterLink class="btn btn-amber" to="/programa/general">Ver programas oficiales</RouterLink>
          <RouterLink class="border-white/40 bg-white/90 btn-alt" to="/simulacro/general/1">Rendir un simulacro</RouterLink>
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
      <div class="relative hero-art">
        <div class="hero-collage">
          <img :src="mediaUrl('content/images/campus-31367511.jpg')" alt="Estudiantes universitarios estudiando juntos" />
          <img :src="mediaUrl('content/images/campus-6684506.jpg')" alt="Grupo estudiando en la biblioteca" />
          <img :src="mediaUrl('content/images/campus-8197498.jpg')" alt="Estudiantes conversando en clase" />
        </div>
        <img class="crest-seal" :src="assetUrl('crest.svg')" alt="Escudo IESE" />
      </div>
    </section>

    <section>
      <div class="mb-5 flex flex-wrap items-end justify-between gap-4">
        <div>
          <p class="eyebrow text-blue-700">Itinerario de estudio</p>
          <h2 class="page-title mt-1">Dos variantes, una misma plataforma</h2>
          <div class="gold-rule mt-3"></div>
        </div>
        <p class="text-sm text-slate-500">Cada variante incluye sus 5 partes oficiales y producciones con rúbrica.</p>
      </div>

      <div class="grid gap-5 lg:grid-cols-2">
        <article v-for="track in catalogo?.tracks ?? []" :key="track.id" class="card card-hover overflow-hidden">
          <div class="relative -mx-5 -mt-5 mb-5 grid h-36 grid-cols-2 gap-1 overflow-hidden border-b-4 border-[#b8912e] bg-slate-100 p-1">
            <img
              :src="mediaUrl(track.id === 'general' ? 'content/images/campus-5537553.jpg' : 'content/images/campus-6238043.jpg')"
              class="h-full w-full object-cover"
              :alt="`Estudiantes de ${track.nombre} estudiando juntos`"
            />
            <img
              :src="mediaUrl(track.id === 'general' ? 'content/images/campus-6238021.jpg' : 'content/images/campus-30441569.jpg')"
              class="h-full w-full object-cover"
              :alt="`Vida universitaria de ${track.nombre}`"
            />
            <span class="chip-soft chip absolute left-4 top-4">{{ track.equiv }}</span>
          </div>
          <h3 class="section-heading text-xl">{{ track.nombre }}</h3>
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
              class="group flex items-center gap-3 rounded-lg border border-slate-200 bg-white px-3 py-2.5 text-sm transition hover:border-[#b8912e] hover:bg-[#f6f0df]"
              :to="`/simulacro/${track.id}/${parte.parte}`"
            >
              <span
                class="grid h-8 w-8 shrink-0 place-items-center rounded text-xs font-extrabold text-white"
                :class="track.id === 'general' ? 'bg-blue-700' : 'bg-[#0f766e]'"
              >{{ parte.parte }}</span>
              <span class="min-w-0 flex-1 truncate font-semibold text-slate-700">{{ parte.titulo }}</span>
              <span class="shrink-0 text-xs text-slate-500">{{ parte.duracion_min }}' · {{ parte.items || 'producción' }}</span>
              <span class="text-slate-300 transition group-hover:translate-x-1 group-hover:text-[#b8912e]">→</span>
            </RouterLink>
          </div>
        </article>
      </div>
    </section>

    <section class="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      <div v-for="paso in pasos" :key="paso.n" class="card card-hover border-t-4 border-t-[#b8912e]">
        <div class="flex items-center gap-3">
          <span class="icon-box" :class="paso.color">{{ paso.n }}</span>
          <h3 class="section-heading">{{ paso.titulo }}</h3>
        </div>
        <p class="mt-3 text-sm text-slate-600">{{ paso.texto }}</p>
      </div>
    </section>

    <section class="card card-hover overflow-hidden border-l-4 border-l-[#b8912e]">
      <div class="grid items-center gap-6 lg:grid-cols-[1.05fr_0.95fr]">
        <div class="relative overflow-hidden rounded-lg border border-slate-200 shadow-sm">
          <img
            :src="mediaUrl('content/images/ludmila-fioretto.jpg')"
            class="h-[26rem] w-full object-cover object-top"
            alt="Foto de stock de una joven sonriente con pelo largo y rulos castaño claro"
          />
          <span class="absolute bottom-3 left-3 rounded-full bg-[#0b1f3a]/90 px-3 py-1 text-[10px] font-bold uppercase tracking-wide text-white">
            Imagen ilustrativa · stock
          </span>
        </div>
        <div>
          <p class="eyebrow text-blue-700">Tu guía de estudio</p>
          <h2 class="section-heading mt-2 text-2xl">Ludmila Fioretto</h2>
          <div class="gold-rule my-4"></div>
          <p class="text-sm font-bold text-[#0b1f3a]">Docente certificada</p>
          <p class="mt-2 text-sm leading-relaxed text-slate-600">
            Te acompaña durante el recorrido del Nivel 3: programas oficiales, práctica con KEY,
            escritura, oral y simulacros cronometrados.
          </p>
          <p class="mt-3 text-xs text-slate-400">
            Foto de stock usada como referencia visual; no corresponde a una persona real identificable.
          </p>
          <RouterLink class="btn mt-5" to="/simulacro/general/1">Empezar a estudiar</RouterLink>
        </div>
      </div>
    </section>

    <section class="card">
      <div class="mb-5 flex flex-wrap items-center gap-3">
        <span class="icon-box bg-[#0b1f3a]">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" aria-hidden="true">
            <rect x="3" y="5" width="18" height="14" rx="2" stroke="currentColor" stroke-width="2" />
            <circle cx="9" cy="11" r="2" fill="currentColor" />
            <path d="m4 18 5-4 4 3 3-2 4 3" stroke="currentColor" stroke-width="2" stroke-linecap="round" />
          </svg>
        </span>
        <div>
          <p class="eyebrow text-blue-700">Vida universitaria</p>
          <h2 class="section-heading">Aprendiendo inglés en comunidad</h2>
        </div>
      </div>
      <div class="photo-grid">
        <figure v-for="muestra in muestras" :key="muestra.src" class="gallery-item">
          <img :src="mediaUrl(muestra.src)" :alt="muestra.texto" />
          <figcaption>{{ muestra.texto }}</figcaption>
        </figure>
      </div>
    </section>
  </div>
</template>
