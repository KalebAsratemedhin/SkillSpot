<template>
  <div
    class="spotlight-card group relative overflow-hidden rounded-[2rem] border border-white/10 bg-white/[0.03] backdrop-blur-sm"
    @mousemove="onMove"
  >
    <!-- glow that follows the cursor -->
    <motion.div
      class="pointer-events-none absolute -inset-px z-0 rounded-[2rem] opacity-0 transition-opacity duration-500 group-hover:opacity-100"
      :style="{ background: glow }"
    />
    <!-- border highlight that follows the cursor -->
    <motion.div
      class="spotlight-border pointer-events-none absolute -inset-px z-0 rounded-[2rem] opacity-0 transition-opacity duration-500 group-hover:opacity-100"
      :style="{ background: ring }"
    />
    <div class="relative z-10 h-full">
      <slot />
    </div>
  </div>
</template>

<script setup lang="ts">
import { motion, useMotionValue, useMotionTemplate } from 'motion-v'

const mx = useMotionValue(-500)
const my = useMotionValue(-500)
const glow = useMotionTemplate`radial-gradient(420px circle at ${mx}px ${my}px, rgba(245, 158, 11, 0.12), transparent 70%)`
const ring = useMotionTemplate`radial-gradient(260px circle at ${mx}px ${my}px, rgba(251, 191, 36, 0.7), transparent 70%)`

function onMove(e: MouseEvent) {
  const r = (e.currentTarget as HTMLElement).getBoundingClientRect()
  mx.set(e.clientX - r.left)
  my.set(e.clientY - r.top)
}
</script>

<style scoped>
/* Only paint the 1px border area of the ring gradient. */
.spotlight-border {
  padding: 1px;
  -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
  -webkit-mask-composite: xor;
  mask-composite: exclude;
}
</style>
