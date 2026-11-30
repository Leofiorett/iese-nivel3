<script setup lang="ts">
import { RouterLink, RouterView } from 'vue-router'
import { assetUrl } from './api'
</script>

<template>
  <div class="min-h-screen">
    <header class="site-header sticky top-0 z-30">
      <div class="mx-auto flex max-w-7xl items-center gap-4 px-4 py-3">
        <RouterLink to="/" class="flex shrink-0 items-center gap-3">
          <img class="crest" :src="assetUrl('crest.svg')" alt="Escudo IESE" />
          <span class="leading-tight">
            <strong class="brand-title block">Escuela de Idiomas</strong>
            <small class="brand-subtitle block">Inglés Nivel 3 · IESE</small>
          </span>
        </RouterLink>

        <nav class="site-nav ml-auto flex flex-1 items-center justify-end gap-1 overflow-x-auto">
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

    <footer class="site-footer py-6">
      <div class="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3 px-4 text-xs">
        <div class="flex items-center gap-3">
          <img class="h-9 w-9" :src="assetUrl('crest.svg')" alt="Escudo IESE" />
          <span>Escuela de Idiomas del Ejército Argentino · Plataforma de estudio Nivel 3</span>
        </div>
        <span class="text-[11px] font-semibold uppercase tracking-widest text-[#d9b85c]">Contenido oficial · Uso educativo</span>
      </div>
    </footer>
  </div>
</template>
