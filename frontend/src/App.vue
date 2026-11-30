<script setup lang="ts">
import { RouterLink, RouterView } from 'vue-router'
</script>

<template>
  <div class="min-h-screen">
    <header class="sticky top-0 z-30 border-b border-white/70 bg-white/80 backdrop-blur-xl">
      <div class="mx-auto flex max-w-7xl items-center gap-4 px-4 py-3">
        <RouterLink to="/" class="flex shrink-0 items-center gap-3">
          <span class="brand-mark">
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" aria-hidden="true">
              <path d="M4 6.5 12 3l8 3.5-8 3.5-8-3.5Z" fill="currentColor" opacity=".95" />
              <path d="M6.5 10.2v5.1c0 1.6 2.5 2.9 5.5 2.9s5.5-1.3 5.5-2.9v-5.1L12 12.7 6.5 10.2Z" fill="currentColor" opacity=".75" />
            </svg>
          </span>
          <span class="leading-tight">
            <strong class="block text-sm font-extrabold tracking-tight text-slate-900">IESE</strong>
            <small class="block text-[11px] font-semibold text-slate-500">Inglés Nivel 3</small>
          </span>
        </RouterLink>

        <nav class="ml-auto flex flex-1 items-center justify-end gap-1 overflow-x-auto">
          <RouterLink class="nav-link whitespace-nowrap" to="/temas">Temas</RouterLink>
          <RouterLink class="nav-link whitespace-nowrap" to="/practica">Práctica</RouterLink>
          <RouterLink class="nav-link whitespace-nowrap" to="/productiva/general/writing">Escritura</RouterLink>
          <RouterLink class="nav-link whitespace-nowrap" to="/productiva/general/speaking">Oral</RouterLink>
          <RouterLink class="nav-link whitespace-nowrap" to="/progreso">Progreso</RouterLink>
        </nav>
      </div>
    </header>

    <main class="mx-auto max-w-7xl px-4 pb-16 pt-8">
      <RouterView />
    </main>

    <footer class="border-t border-slate-200/70 bg-white/50 py-5">
      <div class="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-2 px-4 text-xs text-slate-500">
        <span>Escuela de Idiomas del Ejército · Plataforma de estudio Nivel 3</span>
        <span>Contenido institucional con KEY oficial · Uso educativo</span>
      </div>
    </footer>
  </div>
</template>
