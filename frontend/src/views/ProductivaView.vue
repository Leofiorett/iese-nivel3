<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'
import { RouterLink } from 'vue-router'
import { api, mediaUrl, profileId } from '../api'
import type { Exam, ExamTask } from '../types'

const props = defineProps<{ track: string; tipo: string }>()

const exam = ref<Exam | null>(null)
const textos = ref<Record<string, string>>({})
const guardado = ref('')
const grabando = ref(false)
const grabacion = ref('')
let recorder: MediaRecorder | null = null
let chunks: Blob[] = []

const parte = props.tipo === 'speaking' ? 5 : 4

async function cargar(): Promise<void> {
  exam.value = await api<Exam>(`/examenes/${props.track}/${parte}`)
  textos.value = {}
  guardado.value = ''
}

async function guardar(tarea: ExamTask, itemN: number): Promise<void> {
  await api('/submissions', {
    method: 'POST',
    body: JSON.stringify({
      profile_id: profileId(),
      track: props.track,
      parte,
      task_id: `${tarea.id}-${itemN}`,
      tipo: props.tipo,
      contenido: textos.value[`${tarea.id}-${itemN}`] ?? '',
      autoevaluacion: 0,
    }),
  })
  guardado.value = `Respuesta de la tarea ${tarea.numero} guardada.`
}

async function iniciarGrabacion(): Promise<void> {
  if (!navigator.mediaDevices?.getUserMedia) {
    guardado.value = 'Este navegador no permite grabar audio.'
    return
  }
  const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
  chunks = []
  recorder = new MediaRecorder(stream)
  recorder.ondataavailable = (event: BlobEvent) => chunks.push(event.data)
  recorder.onstop = () => {
    grabacion.value = URL.createObjectURL(new Blob(chunks, { type: 'audio/webm' }))
    stream.getTracks().forEach((track) => track.stop())
  }
  recorder.start()
  grabando.value = true
}

function detenerGrabacion(): void {
  recorder?.stop()
  grabando.value = false
}

function imagen(tarea: ExamTask): string {
  if (typeof tarea.imagen === 'string') return mediaUrl(tarea.imagen)
  return ''
}

watch(() => [props.track, props.tipo], () => void cargar())
onMounted(() => void cargar())
</script>

<template>
  <div class="space-y-6">
    <RouterLink to="/" class="back-link">← Inicio</RouterLink>
    <header class="flex flex-wrap items-center gap-4">
      <span class="icon-box" :class="tipo === 'writing' ? 'bg-indigo-600' : 'bg-rose-500'">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" aria-hidden="true">
          <path v-if="tipo === 'writing'" d="m4 20 4-1 11-11-3-3L5 16l-1 4Z" stroke="currentColor" stroke-width="2" stroke-linejoin="round" />
          <path v-else d="M12 3a5 5 0 0 0-5 5v5a5 5 0 0 0 10 0V8a5 5 0 0 0-5-5Z" stroke="currentColor" stroke-width="2" />
        </svg>
      </span>
      <div>
        <p class="eyebrow text-blue-700">Producción · {{ track === 'itm' ? 'ITM' : 'General' }}</p>
        <h1 class="page-title">{{ tipo === 'writing' ? 'Expresión escrita' : 'Producción oral' }}</h1>
        <p class="page-subtitle">Consignas oficiales con modelo y rúbrica orientativa.</p>
      </div>
    </header>

    <div v-if="exam" class="space-y-5">
      <article v-for="tarea in exam.tareas" :key="tarea.id" class="card card-hover">
        <div class="mb-4 flex items-center gap-3">
          <span class="icon-box bg-blue-600">{{ tarea.numero }}</span>
          <div>
            <h2 class="section-heading">Tarea {{ tarea.numero }}</h2>
            <p class="text-xs text-slate-500">{{ tarea.instruccion_es }}</p>
          </div>
        </div>
        <p class="text-sm font-medium text-slate-800">{{ tarea.instruccion_en }}</p>
        <p v-if="tarea.estimulo" class="soft-panel mt-3 whitespace-pre-line text-sm">{{ tarea.estimulo }}</p>
        <img v-if="imagen(tarea)" :src="imagen(tarea)" class="my-3 max-h-80 rounded-xl border border-slate-200 object-contain" alt="Estímulo visual" />

        <div v-for="item in tarea.items" :key="item.n" class="mt-5 border-t pt-4">
          <p class="mb-2 font-medium">{{ item.prompt }}</p>
          <p v-if="item.requisitos?.length" class="mb-2 text-xs text-slate-500">
            Incluí: {{ item.requisitos.join(' · ') }}
          </p>

          <template v-if="tipo === 'writing'">
            <textarea v-model="textos[`${tarea.id}-${item.n}`]" class="input min-h-48" placeholder="Escribí tu texto en inglés…" />
            <button class="btn mt-3" type="button" @click="guardar(tarea, item.n)">Guardar respuesta</button>
          </template>
          <template v-else>
            <div class="flex flex-wrap gap-2">
              <button v-if="!grabando" class="btn" type="button" @click="iniciarGrabacion">Grabar respuesta</button>
              <button v-else class="btn-alt" type="button" @click="detenerGrabacion">Detener</button>
              <button class="btn-alt" type="button" @click="guardar(tarea, item.n)">Guardar apuntes</button>
            </div>
            <audio v-if="grabacion" :src="grabacion" controls class="mt-3 w-full" />
          </template>

          <details class="mt-4 rounded-lg border border-slate-200 p-3 text-sm">
            <summary class="cursor-pointer font-semibold">Respuesta modelo y rúbrica orientativa</summary>
            <p class="mt-3 whitespace-pre-line italic">{{ item.modelo }}</p>
            <table class="mt-3 w-full text-left text-xs">
              <thead><tr class="border-b"><th>Criterio</th><th>Descripción</th><th>Pts</th></tr></thead>
              <tbody>
                <tr v-for="(criterio, i) in item.rubrica ?? []" :key="i" class="border-b border-slate-100">
                  <td class="pr-2 font-medium">{{ criterio.criterio }}</td>
                  <td class="pr-2">{{ criterio.descripcion }}</td>
                  <td>{{ criterio.puntos }}</td>
                </tr>
              </tbody>
            </table>
          </details>
        </div>
      </article>
      <p v-if="guardado" class="text-sm text-green-700">{{ guardado }}</p>
    </div>
    <p v-else class="mt-6 text-slate-500">Cargando…</p>
  </div>
</template>
