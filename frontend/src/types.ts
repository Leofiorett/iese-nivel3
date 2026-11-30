export type Track = 'general' | 'itm'

export interface RubricaCriterio {
  criterio: string
  descripcion: string
  puntos: number
}

export interface ExamItem {
  n: number
  prompt: string
  options: Record<string, string>
  answer?: string
  alternatives?: string[]
  explicacion_es?: string
  temas: string[]
  requisitos?: string[]
  modelo?: string
  rubrica?: RubricaCriterio[]
}

export interface ExamTask {
  id: string
  numero: number
  tipo: string
  instruccion_en: string
  instruccion_es: string
  estimulo: string
  audio?: string
  transcripcion?: string
  transcripcion_nota?: string
  imagen?: string | Record<string, string>
  imagen_adicional?: string
  imagenes?: Record<string, string>
  items: ExamItem[]
  notas?: string
}

export interface Exam {
  track: Track
  parte: number
  titulo: string
  duracion_min: number
  puntaje: number
  fuente: string
  tareas: ExamTask[]
}

export interface Topic {
  id: string
  area: string
  track: Track[]
  titulo_es: string
  titulo_en: string
  descripcion_es: string
  ejemplos: string[]
}

export interface Program {
  track: Track
  titulo: string
  nivel: string
  equivalencia: string
  carga_horaria: string
  carga_acumulada?: string
  objetivo_general: string
  notas?: string
  expectativas?: string[]
  competencias_tematicas?: string[]
  reflexion_intercultural?: string[]
  gramatica: { tema: string; detalle: string; evaluable: boolean }[]
  vocabulario: string[]
  actos_de_habla: string[]
  evaluacion: Record<string, string[]>
  material: Record<string, string[]>
  fuente: string
}

export interface SourceFile {
  url: string
  file: string
  bytes: number
  sha256: string
}

export interface Catalogo {
  tracks: { id: Track; nombre: string; equiv: string }[]
  partes: { track: Track; parte: number; titulo: string; duracion_min: number; items: number }[]
  total_items: number
  total_temas: number
}
