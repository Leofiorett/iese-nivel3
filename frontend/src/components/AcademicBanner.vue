<script setup lang="ts">
import { mediaUrl } from '../api'

defineProps<{
  eyebrow: string
  title: string
  subtitle?: string
  image?: string
  tone?: 'blue' | 'teal' | 'gold'
}>()
</script>

<template>
  <section class="academic-banner" :class="`tone-${tone ?? 'blue'}`">
    <div class="banner-copy">
      <p class="banner-eyebrow">{{ eyebrow }}</p>
      <div class="gold-rule my-3"></div>
      <h1 class="banner-title">{{ title }}</h1>
      <p v-if="subtitle" class="banner-subtitle">{{ subtitle }}</p>
      <slot />
    </div>
    <div v-if="image" class="banner-photo">
      <img :src="mediaUrl(image)" alt="Material visual del programa oficial" />
    </div>
  </section>
</template>
