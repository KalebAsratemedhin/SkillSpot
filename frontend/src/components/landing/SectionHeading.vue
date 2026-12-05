<template>
  <div :class="['flex flex-col gap-4', center ? 'items-center text-center' : '']">
    <h2 class="font-display text-4xl font-bold leading-[1.05] tracking-tight text-white md:text-5xl lg:text-6xl">
      <motion.span
        v-for="(word, i) in words"
        :key="i"
        class="mr-[0.25em] inline-block"
        :initial="{ opacity: 0, y: 40, filter: 'blur(10px)' }"
        :while-in-view="{ opacity: 1, y: 0, filter: 'blur(0px)' }"
        :in-view-options="{ once: true }"
        :transition="{ duration: 0.7, delay: 0.1 + i * 0.06, ease: [0.16, 1, 0.3, 1] }"
      >
        <span :class="accentWords.includes(word) ? 'text-gradient-amber font-serif-accent italic font-normal' : ''">{{ word }}</span>
      </motion.span>
    </h2>
    <motion.p
      v-if="subtitle"
      :class="['max-w-2xl text-lg leading-relaxed text-slate-400', center ? 'mx-auto' : '']"
      :initial="{ opacity: 0, y: 16 }"
      :while-in-view="{ opacity: 1, y: 0 }"
      :in-view-options="{ once: true }"
      :transition="{ duration: 0.7, delay: 0.3 }"
    >
      {{ subtitle }}
    </motion.p>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { motion } from 'motion-v'

const props = withDefaults(
  defineProps<{ title: string; accent?: string[]; subtitle?: string; center?: boolean }>(),
  { accent: () => [], subtitle: '', center: false },
)
const words = computed(() => props.title.split(' '))
const accentWords = computed(() => props.accent)
</script>
