import { setStorage, useStorage } from './storage'
import type { Catalogo, Exam, ExamItem, Program, SourceFile, Topic } from './types'

const STATIC = import.meta.env.VITE_STATIC === '1'
const BASE = (import.meta.env.BASE_URL || '/').replace(/\/?$/, '/')

type StaticItem = ExamItem & { key: string; track: string; parte: number; tarea: string }

interface AttemptRecord {
  id: number
  profile_id: string
  track: string
  parte: number
  started_at: string
  finished_at: string
  respuestas: Record<string, string>
  puntaje: number
  correctas: number
  total: number
  detalle: ResultadoDetalle[]
}

interface SubmissionRecord {
  id: number
  profile_id: string
  track: string
  parte: number
  task_id: string
  tipo: string
  contenido: string
  autoevaluacion: number
  created_at: string
}

interface ReviewRecord {
  id: number
  profile_id: string
  topic_id: string
  repeticiones: number
  intervalo: number
  facilidad: number
  proximo: string
}

interface ResultadoDetalle {
  key: string
  n: number
  dado: string
  correcto: string
  ok: boolean
}

interface Resultado {
  puntaje: number
  correctas: number
  total: number
  detalle: ResultadoDetalle[]
}

const jsonCache = new Map<string, Promise<unknown>>()

function fetchJson<T>(rel: string): Promise<T> {
  if (!jsonCache.has(rel)) {
    jsonCache.set(
      rel,
      fetch(`${BASE}data/${rel}`).then((response) => {
        if (!response.ok) {
          return response.text().then((text) => {
            throw new Error(`${response.status}: ${text}`)
          })
        }
        return response.json()
      }),
    )
  }
  return jsonCache.get(rel) as Promise<T>
}

async function allItems(): Promise<StaticItem[]> {
  return fetchJson<StaticItem[]>('items.json')
}

function keyOf(track: string, parte: number, tarea: number, n: number): string {
  return `${track}-p${parte}-t${tarea}-n${n}`
}

function normalize(value: unknown): string {
  return String(value ?? '').trim().toLowerCase()
}

function grade(exam: Exam, answers: Record<string, string>): Resultado {
  const detalle: ResultadoDetalle[] = []
  let total = 0
  let correctas = 0
  for (const tarea of exam.tareas) {
    for (const item of tarea.items) {
      if (item.answer === undefined) continue
      const key = keyOf(exam.track, exam.parte, tarea.numero, item.n)
      const dado = answers[key] ?? ''
      const expected = new Set([normalize(item.answer), ...(item.alternatives ?? []).map(normalize)])
      const ok = expected.has(normalize(dado))
      total += 1
      correctas += Number(ok)
      detalle.push({ key, n: item.n, dado: String(dado), correcto: item.answer, ok })
    }
  }
  const puntaje = total ? Math.round((correctas * exam.puntaje * 100) / total) / 100 : 0
  return { puntaje, correctas, total, detalle }
}

function readRecords<T>(key: string): T[] {
  return useStorage<T[]>(key, [])
}

function writeRecords<T>(key: string, records: T[]): void {
  setStorage(key, records)
}

function nextId(records: { id: number }[]): number {
  return records.reduce((max, record) => Math.max(max, record.id), 0) + 1
}

function attemptsKey(profile: string): string {
  return `iese-static-attempts-${profile}`
}

function submissionsKey(profile: string): string {
  return `iese-static-submissions-${profile}`
}

function reviewsKey(profile: string): string {
  return `iese-static-reviews-${profile}`
}

function asString(value: unknown, fallback = ''): string {
  return typeof value === 'string' ? value : fallback
}

function asNumber(value: unknown, fallback = 0): number {
  const parsed = Number(value)
  return Number.isFinite(parsed) ? parsed : fallback
}

function asAnswers(value: unknown): Record<string, string> {
  if (!value || typeof value !== 'object') return {}
  return Object.fromEntries(Object.entries(value).map(([key, item]) => [key, String(item)]))
}

function parseBody(options: RequestInit): Record<string, unknown> {
  if (!options.body) return {}
  return JSON.parse(String(options.body)) as Record<string, unknown>
}

function review(profile: string, topicId: string, calidad: number): ReviewRecord {
  const key = reviewsKey(profile)
  const records = readRecords<ReviewRecord>(key)
  let state = records.find((record) => record.topic_id === topicId)
  if (!state) {
    state = {
      id: nextId(records),
      profile_id: profile,
      topic_id: topicId,
      repeticiones: 0,
      intervalo: 0,
      facilidad: 2.5,
      proximo: new Date().toISOString(),
    }
    records.push(state)
  }
  const quality = Math.max(0, Math.min(5, calidad))
  if (quality < 3) {
    state.repeticiones = 0
    state.intervalo = 1
  } else {
    state.repeticiones += 1
    state.intervalo = state.repeticiones === 1 ? 1 : Math.max(2, Math.round(state.intervalo * state.facilidad))
  }
  state.facilidad = Math.max(
    1.3,
    state.facilidad + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02)),
  )
  state.proximo = new Date(Date.now() + state.intervalo * 86400000).toISOString()
  writeRecords(key, records)
  return state
}

function progress(profile: string) {
  const intentos = readRecords<AttemptRecord>(attemptsKey(profile)).filter((record) => record.profile_id === profile)
  const submissions = readRecords<SubmissionRecord>(submissionsKey(profile)).filter((record) => record.profile_id === profile)
  const reviews = readRecords<ReviewRecord>(reviewsKey(profile)).filter((record) => record.profile_id === profile)
  const porTrack: Record<string, { intentos: number; puntaje: number; total: number }> = {}
  for (const intento of intentos) {
    const bucket = porTrack[intento.track] ?? { intentos: 0, puntaje: 0, total: 0 }
    bucket.intentos += 1
    bucket.puntaje += intento.puntaje
    bucket.total += intento.total
    porTrack[intento.track] = bucket
  }
  const promedio = intentos.length
    ? Math.round((intentos.reduce((sum, item) => sum + item.puntaje, 0) / intentos.length) * 100) / 100
    : 0
  return {
    intentos: intentos.length,
    promedio,
    por_track: Object.fromEntries(
      Object.entries(porTrack).map(([track, bucket]) => [
        track,
        {
          ...bucket,
          promedio: bucket.intentos
            ? Math.round((bucket.puntaje / bucket.intentos) * 100) / 100
            : 0,
        },
      ]),
    ),
    ultimos: intentos.slice(-10),
    submissions: submissions.length,
    flashcards_pendientes: reviews.filter((record) => new Date(record.proximo) <= new Date()).length,
  }
}

async function staticApi<T>(path: string, options: RequestInit): Promise<T> {
  const [pathname, query = ''] = path.split('?')
  const params = new URLSearchParams(query)
  const method = (options.method ?? 'GET').toUpperCase()
  const body = parseBody(options)

  if (method === 'GET') {
    if (pathname === '/catalogo') return fetchJson<Catalogo>('catalogo.json') as T
    if (pathname === '/fuentes') return fetchJson<Record<string, SourceFile>>('fuentes.json') as T
    if (pathname.startsWith('/programas/')) {
      return fetchJson<Program>(`programas/${pathname.split('/')[2]}.json`) as T
    }
    if (pathname === '/temas') {
      const temas = await fetchJson<Topic[]>('temas.json')
      const area = params.get('area')
      const track = params.get('track')
      const q = params.get('q')?.toLowerCase()
      return temas.filter(
        (tema) =>
          (!area || tema.area === area) &&
          (!track || tema.track.includes(track as 'general' | 'itm')) &&
          (!q ||
            `${tema.titulo_es} ${tema.titulo_en} ${tema.descripcion_es}`.toLowerCase().includes(q)),
      ) as T
    }
    if (pathname.startsWith('/temas/')) {
      const id = decodeURIComponent(pathname.slice('/temas/'.length))
      const temas = await fetchJson<Topic[]>('temas.json')
      const tema = temas.find((item) => item.id === id)
      if (!tema) throw new Error(`404: tema desconocido (${id})`)
      const items = (await allItems()).filter((item) => item.temas?.includes(id))
      return { ...tema, items: items.slice(0, 60), total_items: items.length } as T
    }
    if (pathname.startsWith('/examenes/')) {
      const [, , track, parte] = pathname.split('/')
      return fetchJson<Exam>(`examenes/${track}/p${parte}.json`) as T
    }
    if (pathname === '/items') {
      const limite = Number(params.get('limite') ?? 40)
      const track = params.get('track')
      const tema = params.get('tema')
      let items = (await allItems()).filter((item) => item.answer !== undefined)
      if (track) items = items.filter((item) => item.track === track)
      if (tema) items = items.filter((item) => item.temas?.includes(tema))
      return items.slice(0, limite) as T
    }
    if (pathname === '/intentos') {
      const profile = params.get('profile_id') ?? ''
      return readRecords<AttemptRecord>(attemptsKey(profile)).filter((item) => item.profile_id === profile) as T
    }
    if (pathname === '/submissions') {
      const profile = params.get('profile_id') ?? ''
      return readRecords<SubmissionRecord>(submissionsKey(profile)).filter(
        (item) => item.profile_id === profile,
      ) as T
    }
    if (pathname === '/flashcards/due') {
      const profile = params.get('profile_id') ?? ''
      const now = new Date()
      return readRecords<ReviewRecord>(reviewsKey(profile)).filter(
        (item) => item.profile_id === profile && new Date(item.proximo) <= now,
      ) as T
    }
    if (pathname.startsWith('/progreso/')) {
      return progress(decodeURIComponent(pathname.slice('/progreso/'.length))) as T
    }
  }

  if (method === 'POST') {
    if (pathname === '/perfiles') {
      return { id: asString(body.id), nombre: asString(body.nombre, 'Alumno') } as T
    }
    if (pathname === '/intentos') {
      const profile = asString(body.profile_id)
      const track = asString(body.track)
      const parte = asNumber(body.parte)
      const exam = await fetchJson<Exam>(`examenes/${track}/p${parte}.json`)
      const resultado = grade(exam, asAnswers(body.respuestas))
      const key = attemptsKey(profile)
      const records = readRecords<AttemptRecord>(key)
      const now = new Date().toISOString()
      const record: AttemptRecord = {
        id: nextId(records),
        profile_id: profile,
        track,
        parte,
        started_at: now,
        finished_at: now,
        respuestas: asAnswers(body.respuestas),
        ...resultado,
      }
      records.push(record)
      writeRecords(key, records)
      return { ...resultado, id: record.id } as T
    }
    if (pathname === '/submissions') {
      const profile = asString(body.profile_id)
      const key = submissionsKey(profile)
      const records = readRecords<SubmissionRecord>(key)
      const record: SubmissionRecord = {
        id: nextId(records),
        profile_id: profile,
        track: asString(body.track),
        parte: asNumber(body.parte),
        task_id: asString(body.task_id),
        tipo: asString(body.tipo),
        contenido: asString(body.contenido),
        autoevaluacion: asNumber(body.autoevaluacion),
        created_at: new Date().toISOString(),
      }
      records.push(record)
      writeRecords(key, records)
      return record as T
    }
    if (pathname === '/flashcards/review') {
      return review(asString(body.profile_id), asString(body.topic_id), asNumber(body.calidad, 4)) as T
    }
  }

  throw new Error(`404: ruta estática desconocida (${method} ${pathname})`)
}

export async function api<T>(path: string, options: RequestInit = {}): Promise<T> {
  if (STATIC) return staticApi<T>(path, options)
  const response = await fetch(`/api${path}`, {
    ...options,
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
  })
  if (!response.ok) {
    const detail = await response.text()
    throw new Error(`${response.status}: ${detail}`)
  }
  return response.json() as Promise<T>
}

export function profileId(): string {
  return useStorage('iese-profile-id', crypto.randomUUID())
}

export function mediaUrl(path: string): string {
  if (!path) return ''
  const prefix = STATIC ? `${BASE}media/` : '/media/'
  return path.replace(/^content\//, prefix)
}

export function assetUrl(name: string): string {
  return `${BASE}${name.replace(/^\//, '')}`
}
