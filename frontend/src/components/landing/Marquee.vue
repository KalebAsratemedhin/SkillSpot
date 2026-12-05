<template>
  <div class="marquee-mask relative flex overflow-hidden">
    <motion.div
      class="flex shrink-0 gap-4 pr-4"
      :animate="{ x: reverse ? ['-50%', '0%'] : ['0%', '-50%'] }"
      :transition="{ duration, ease: 'linear', repeat: Infinity }"
    >
      <template v-for="pass in 2" :key="pass">
        <div
          v-for="item in items"
          :key="`${pass}-${item.label}`"
          class="flex shrink-0 items-center gap-3 rounded-full border border-white/10 bg-white/[0.04] px-6 py-3 text-white/80 backdrop-blur transition-colors hover:border-amber/40 hover:text-amber"
          :aria-hidden="pass === 2"
        >
          <span class="material-symbols-outlined text-xl text-amber">{{ item.icon }}</span>
          <span class="whitespace-nowrap font-display text-lg font-medium">{{ item.label }}</span>
        </div>
      </template>
    </motion.div>
  </div>
</template>

<script setup lang="ts">
import { motion } from 'motion-v'

withDefaults(defineProps<{ items: { label: string; icon: string }[]; reverse?: boolean; duration?: number }>(), {
  reverse: false,
  duration: 40,
})
</script>

<style scoped>
.marquee-mask {
  -webkit-mask-image: linear-gradient(to right, transparent, #000 12%, #000 88%, transparent);
  mask-image: linear-gradient(to right, transparent, #000 12%, #000 88%, transparent);
}
</style>
