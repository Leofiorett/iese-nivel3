<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { api, assetUrl, mediaUrl, profileId } from '../api'
import type { Exam, ExamTask, SourceFile } from '../types'
import AudioPlayer from './AudioPlayer.vue'

const props = defineProps<{ track: string; parte: number }>()

const exam = ref<Exam | null>(null)
const fuentes = ref<Record<string, SourceFile>>({})
const pdf = computed(() => fuentes.value[`${props.track}_p${props.parte}`])
const answers = ref<Record<string, string>>({})
const textos = ref<Record<string, string>>({})
const resultado = ref<{ puntaje: number; correctas: number; total: number; detalle: { key: string; n: number; ok: boolean; dado: string; correcto: string }[] } | null>(null)
const error = ref('')
const segundos = ref(0)
let temporizador: number | undefined

const restante = computed(() => {
  const total = (exam.value?.duracion_min ?? 0) * 60
  const valor = Math.max(0, total - segundos.value)
  return `${String(Math.floor(valor / 60)).padStart(2, '0')}:${String(valor % 60).padStart(2, '0')}`
})

const tieneObjetivas = computed(() =>
  (exam.value?.tareas ?? []).some((tarea) => tarea.items.some((item) => item.answer !== undefined)),
)

const itemsPorClave = computed(() => {
  const mapa: Record<string, { prompt: string; explicacion_es?: string; answer: string }> = {}
  for (const tarea of exam.value?.tareas ?? []) {
    for (const item of tarea.items) {
      if (item.answer === undefined) continue
      mapa[`${props.track}-p${props.parte}-t${tarea.numero}-n${item.n}`] = {
        prompt: item.prompt,
        explicacion_es: item.explicacion_es,
        answer: item.answer,
      }
    }
  }
  return mapa
})

function imagen(tarea: ExamTask, n?: number): string {
  if (typeof tarea.imagen === 'string') return mediaUrl(tarea.imagen)
  if (tarea.imagenes && n !== undefined && tarea.imagenes[String(n)]) {
    return mediaUrl(tarea.imagenes[String(n)])
  }
  if (tarea.imagen && typeof tarea.imagen === 'object' && n !== undefined) {
    const valor = (tarea.imagen as Record<string, string>)[String(n)]
    return valor ? mediaUrl(valor) : ''
  }
  return ''
}

async function cargar(): Promise<void> {
  error.value = ''
  resultado.value = null
  answers.value = {}
  textos.value = {}
  segundos.value = 0
  try {
    const [examData, fuentesData] = await Promise.all([
      api<Exam>(`/examenes/${props.track}/${props.parte}`),
      api<Record<string, SourceFile>>('/fuentes'),
    ])
    exam.value = examData
    fuentes.value = fuentesData
  } catch (e) {
    error.value = String(e)
  }
}

async function enviar(): Promise<void> {
  if (!exam.value) return
  if (temporizador) clearInterval(temporizador)
  try {
    if (tieneObjetivas.value) {
      resultado.value = await api(`/intentos`, {
        method: 'POST',
        body: JSON.stringify({
          profile_id: profileId(),
          track: props.track,
          parte: props.parte,
          respuestas: answers.value,
        }),
      })
    } else {
      await api('/submissions', {
        method: 'POST',
        body: JSON.stringify({
          profile_id: profileId(),
          track: props.track,
          parte: props.parte,
          task_id: exam.value.tareas[0]?.id ?? 'produccion',
          tipo: props.parte === 4 ? 'writing' : 'speaking',
          contenido: Object.values(textos.value).join('\n\n'),
        }),
      })
      resultado.value = { puntaje: 0, correctas: 0, total: 0, detalle: [] }
    }
  } catch (e) {
    error.value = String(e)
  }
}

onMounted(() => {
  void cargar()
  temporizador = window.setInterval(() => {
    segundos.value += 1
    if (exam.value && segundos.value >= exam.value.duracion_min * 60 && !resultado.value) {
      void enviar()
    }
  }, 1000)
})
onUnmounted(() => {
  if (temporizador) clearInterval(temporizador)
})
</script>

<template>
  <div class="space-y-6">
    <div class="flex flex-wrap items-center justify-between gap-4 rounded-lg border-l-4 border-l-[#d9b85c] bg-gradient-to-r from-[#0b1f3a] to-[#123a63] px-5 py-4 text-white">
      <div class="flex items-center gap-4">
        <img class="h-12 w-12 shrink-0" :src="assetUrl('crest.svg')" alt="Escudo IESE" />
        <div>
          <RouterLink to="/" class="text-xs font-semibold text-blue-200 hover:text-white">← Inicio</RouterLink>
          <h1 class="mt-1 font-serif text-xl font-bold sm:text-2xl">{{ exam?.titulo ?? 'Cargando examen…' }}</h1>
          <p class="text-xs text-blue-100">{{ track === 'itm' ? 'Inglés Técnico Militar' : 'Inglés General' }} · Parte {{ parte }}</p>
          <a v-if="pdf" :href="mediaUrl(pdf.file)" target="_blank" rel="noopener" class="mt-1 inline-block text-xs font-semibold text-[#d9b85c] underline hover:text-white">
            Ver PDF oficial ↗
          </a>
        </div>
      </div>
      <div v-if="exam" class="rounded-xl bg-white/10 px-4 py-2 text-right backdrop-blur">
        <div class="font-mono text-3xl font-extrabold tabular-nums text-amber-200">{{ restante }}</div>
        <div class="text-[11px] text-blue-100">{{ exam.duracion_min }} min · {{ exam.puntaje }} pts</div>
      </div>
    </div>

    <p v-if="error" class="feedback-bad">{{ error }}</p>

    <template v-if="exam">
      <form @submit.prevent="enviar">
        <section v-for="tarea in exam.tareas" :key="tarea.id" class="card card-hover mb-5 border-t-4 border-t-blue-500">
          <div class="mb-3 flex items-center gap-3">
            <span class="icon-box bg-blue-600">{{ tarea.numero }}</span>
            <div>
              <h2 class="section-heading">Ejercicio {{ tarea.numero }}</h2>
              <p class="text-xs text-slate-500">{{ tarea.instruccion_es }}</p>
            </div>
          </div>
          <p class="mb-3 text-sm font-medium text-slate-800">{{ tarea.instruccion_en }}</p>
          <p v-if="tarea.estimulo" class="mb-3 whitespace-pre-line rounded-lg bg-slate-50 p-3 text-sm leading-relaxed">{{ tarea.estimulo }}</p>
          <AudioPlayer v-if="tarea.audio" :src="tarea.audio" :texto="tarea.estimulo" titulo="Audio oficial" />
          <AudioPlayer v-else-if="track === 'itm' && parte === 1" :texto="tarea.estimulo" titulo="Audio no publicado · práctica TTS" />
          <details v-if="tarea.transcripcion" class="mt-2 text-sm">
            <summary class="cursor-pointer text-xs font-semibold text-slate-500">Ver transcripción automática</summary>
            <p class="mt-2 rounded-lg bg-slate-50 p-3 text-slate-600">{{ tarea.transcripcion }}</p>
            <p class="text-xs text-slate-400">{{ tarea.transcripcion_nota }}</p>
          </details>
          <div v-if="tarea.imagen_adicional" class="image-frame my-3">
            <img :src="mediaUrl(tarea.imagen_adicional)" class="max-h-72" alt="Estímulo visual" />
          </div>

          <div v-for="item in tarea.items" :key="item.n" class="border-t border-slate-100 py-4 first:border-0">
            <div class="flex gap-3">
              <span class="chip shrink-0">{{ item.n }}</span>
              <div class="min-w-0 flex-1">
                <div v-if="imagen(tarea, item.n)" class="image-frame mb-3">
                  <img :src="imagen(tarea, item.n)" class="max-h-56" alt="Estímulo visual" />
                </div>
                <p class="mb-2 text-sm font-medium">{{ item.prompt }}</p>

                <div v-if="item.answer === undefined" class="space-y-2">
                  <textarea
                    v-if="tarea.tipo === 'writing' || exam.parte === 4"
                    v-model="textos[`${tarea.id}-${item.n}`]"
                    class="input min-h-40"
                    placeholder="Escribí tu respuesta en inglés…"
                  />
                  <textarea
                    v-else
                    v-model="textos[`${tarea.id}-${item.n}`]"
                    class="input min-h-24"
                    placeholder="Tu respuesta / apuntes para la entrevista…"
                  />
                  <p v-if="item.requisitos?.length" class="text-xs text-slate-500">
                    Requisitos: {{ item.requisitos.join(' · ') }}
                  </p>
                </div>

                <div v-else-if="Object.keys(item.options).length" class="grid gap-2 sm:grid-cols-2">
                  <label
                    v-for="(texto, clave) in item.options"
                    :key="clave"
                    class="answer-option flex items-start gap-3"
                  >
                    <input
                      type="radio"
                      class="mt-1"
                      :name="`${tarea.id}-${item.n}`"
                      :value="clave"
                      :checked="answers[`${props.track}-p${props.parte}-t${tarea.numero}-n${item.n}`] === clave"
                      @change="answers[`${props.track}-p${props.parte}-t${tarea.numero}-n${item.n}`] = String(clave)"
                    />
                    <span><strong>{{ clave }}.</strong> {{ texto }}</span>
                  </label>
                </div>

                <input
                  v-else
                  v-model="answers[`${props.track}-p${props.parte}-t${tarea.numero}-n${item.n}`]"
                  class="input"
                  placeholder="Escribí la palabra o frase…"
                />

                <p v-if="tarea.notas" class="mt-2 text-xs italic text-slate-400">{{ tarea.notas }}</p>
              </div>
            </div>
          </div>
        </section>

        <button v-if="!resultado" class="btn" type="submit">Finalizar y corregir</button>
      </form>

      <div v-if="resultado" class="card border-t-4 border-t-teal-500">
        <h2 class="section-heading">Resultado</h2>
        <template v-if="resultado.total">
          <p class="my-3 text-4xl font-extrabold text-blue-700">{{ resultado.puntaje }} <span class="text-base font-semibold text-slate-500">/ {{ exam.puntaje }}</span></p>
          <div class="progress-track mb-5">
            <div class="progress-fill" :style="{ width: `${(resultado.puntaje / exam.puntaje) * 100}%` }"></div>
          </div>
          <p class="mb-4 text-sm text-slate-600">{{ resultado.correctas }} de {{ resultado.total }} correctas</p>
          <ul class="space-y-2 text-sm">
            <li v-for="detalle in resultado.detalle" :key="detalle.key" class="rounded-xl border p-3" :class="detalle.ok ? 'border-emerald-200 bg-emerald-50' : 'border-rose-200 bg-rose-50'">
              <strong>#{{ detalle.n }}</strong> · Tu respuesta: {{ detalle.dado || '—' }} · Correcta: {{ detalle.correcto }}
              <span v-if="itemsPorClave[detalle.key]?.explicacion_es" class="block text-xs text-slate-500">{{ itemsPorClave[detalle.key].explicacion_es }}</span>
            </li>
          </ul>
        </template>
        <p v-else class="text-sm text-slate-600">Respuesta guardada. Las tareas de escritura y oral se corrigen con la rúbrica orientativa de la vista correspondiente.</p>
        <button class="btn-alt mt-4" type="button" @click="cargar">Repetir intento</button>
      </div>
    </template>
  </div>
</template>
