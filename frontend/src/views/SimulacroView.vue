<script setup lang="ts">
import ExamRunner from '../components/ExamRunner.vue'

const props = defineProps<{ track: string; parte: string }>()
</script>

<template>
  <ExamRunner :track="props.track" :parte="Number(props.parte)" />
</template>
