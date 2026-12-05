<template>
  <motion.div
    class="inline-block"
    :style="{ x: sx, y: sy }"
    :while-tap="{ scale: 0.94 }"
    @mousemove="onMove"
    @mouseleave="onLeave"
  >
    <slot />
  </motion.div>
</template>

<script setup lang="ts">
import { motion, useMotionValue, useSpring } from 'motion-v'

const props = withDefaults(defineProps<{ strength?: number }>(), { strength: 0.3 })

const x = useMotionValue(0)
const y = useMotionValue(0)
const sx = useSpring(x, { stiffness: 220, damping: 14, mass: 0.5 })
const sy = useSpring(y, { stiffness: 220, damping: 14, mass: 0.5 })

function onMove(e: MouseEvent) {
  const el = e.currentTarget as HTMLElement
  const r = el.getBoundingClientRect()
  x.set((e.clientX - (r.left + r.width / 2)) * props.strength)
  y.set((e.clientY - (r.top + r.height / 2)) * props.strength)
}

function onLeave() {
  x.set(0)
  y.set(0)
}
</script>
