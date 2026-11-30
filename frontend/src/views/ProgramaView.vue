<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { api, mediaUrl } from '../api'
import AcademicBanner from '../components/AcademicBanner.vue'
import type { Program, SourceFile } from '../types'

const props = defineProps<{ track: string }>()
const programa = ref<Program | null>(null)
const fuentes = ref<Record<string, SourceFile>>({})
const pdf = computed(() => fuentes.value[`programa_${props.track}`])
const bannerImage = computed(() =>
  props.track === 'general'
    ? 'content/images/campus-6684506.jpg'
    : 'content/images/campus-8197498.jpg',
)

onMounted(() => {
  void Promise.all([
    api<Program>(`/programas/${props.track}`),
    api<Record<string, SourceFile>>('/fuentes'),
  ]).then(([programaData, fuentesData]) => {
    programa.value = programaData
    fuentes.value = fuentesData
  })
})
</script>

<template>
  <div v-if="programa" class="space-y-6">
    <RouterLink to="/" class="back-link">← Inicio</RouterLink>
    <AcademicBanner
      eyebrow="Plan de estudios oficial"
      :title="programa.titulo"
      subtitle="Contenidos, objetivos, evaluación y materiales de la Escuela de Idiomas del Ejército Argentino."
      :image="bannerImage"
      tone="blue"
    >
      <div class="mt-4 flex flex-wrap gap-2">
        <span class="chip chip-soft">{{ programa.equivalencia }}</span>
        <span class="chip chip-soft">{{ programa.carga_horaria }}</span>
        <span v-if="programa.carga_acumulada" class="chip chip-soft">{{ programa.carga_acumulada }}</span>
      </div>
    </AcademicBanner>

    <section class="card card-hover border-l-4 border-l-[#b8912e]">
      <div class="mb-3 flex items-center gap-3">
        <span class="icon-box bg-blue-600">★</span>
        <h2 class="section-heading">Objetivo general</h2>
      </div>
      <p class="text-sm leading-relaxed text-slate-700">{{ programa.objetivo_general }}</p>
      <p v-if="programa.notas" class="mt-3 soft-panel text-xs italic text-slate-500">{{ programa.notas }}</p>
    </section>

    <div class="mt-6 grid gap-5 lg:grid-cols-2">
      <section v-if="programa.expectativas?.length" class="card border-t-4 border-t-[#1d4ed8]">
        <h2 class="section-heading mb-2 text-lg">Expectativas de logro</h2>
        <ul class="list-disc space-y-1 pl-5 text-sm">
          <li v-for="(texto, i) in programa.expectativas" :key="i">{{ texto }}</li>
        </ul>
      </section>
      <section class="card border-t-4 border-t-[#0f766e]">
        <h2 class="section-heading mb-2 text-lg">Competencias temáticas</h2>
        <ul class="list-disc space-y-1 pl-5 text-sm">
          <li v-for="(texto, i) in programa.competencias_tematicas ?? []" :key="i">{{ texto }}</li>
        </ul>
      </section>
      <section v-if="programa.reflexion_intercultural?.length" class="card">
        <h2 class="mb-2 text-lg font-bold">Reflexión intercultural</h2>
        <ul class="list-disc space-y-1 pl-5 text-sm">
          <li v-for="(texto, i) in programa.reflexion_intercultural" :key="i">{{ texto }}</li>
        </ul>
      </section>
      <section class="card border-t-4 border-t-[#b8912e]">
        <h2 class="section-heading mb-2 text-lg">Gramática</h2>
        <ul class="space-y-2 text-sm">
          <li v-for="(item, i) in programa.gramatica" :key="i" class="border-b border-slate-100 pb-2">
            <strong>{{ item.tema }}</strong>
            <span v-if="item.evaluable === false" class="ml-2 text-xs text-amber-600">solo reconocimiento</span>
            <p class="text-slate-600">{{ item.detalle }}</p>
          </li>
        </ul>
      </section>
      <section class="card">
        <h2 class="mb-2 text-lg font-bold">Vocabulario</h2>
        <ul class="list-disc space-y-1 pl-5 text-sm">
          <li v-for="(texto, i) in programa.vocabulario" :key="i">{{ texto }}</li>
        </ul>
      </section>
      <section class="card">
        <h2 class="mb-2 text-lg font-bold">Actos de habla</h2>
        <ul class="list-disc space-y-1 pl-5 text-sm">
          <li v-for="(texto, i) in programa.actos_de_habla" :key="i">{{ texto }}</li>
        </ul>
      </section>
    </div>

    <section class="card mt-6">
      <h2 class="mb-3 text-lg font-bold">Evaluación por habilidad</h2>
      <div class="grid gap-4 md:grid-cols-2">
        <div v-for="(lista, habilidad) in programa.evaluacion" :key="habilidad">
          <h3 class="text-sm font-semibold capitalize text-slate-700">{{ habilidad }}</h3>
          <ul class="mt-1 list-disc space-y-1 pl-5 text-sm text-slate-600">
            <li v-for="(texto, i) in lista" :key="i">{{ texto }}</li>
          </ul>
        </div>
      </div>
    </section>

    <section class="card mt-6 text-sm">
      <h2 class="mb-2 text-lg font-bold">Material y fuente</h2>
      <p v-for="(lista, clave) in programa.material" :key="clave" class="mb-1">
        <strong class="capitalize">{{ clave }}:</strong> {{ lista.join(' · ') }}
      </p>
      <p class="mt-2 text-xs text-slate-500">{{ programa.fuente }}</p>
      <a v-if="pdf" :href="mediaUrl(pdf.file)" target="_blank" rel="noopener" class="mt-2 inline-block text-sm font-semibold text-blue-700 underline hover:text-blue-900">
        Abrir PDF oficial ↗
      </a>
    </section>
  </div>
  <p v-else class="text-slate-500">Cargando programa…</p>
</template>
