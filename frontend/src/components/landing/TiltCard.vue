<template>
  <div class="tilt-root" :style="{ perspective: `${perspective}px` }" @mousemove="onMove" @mouseleave="onLeave">
    <motion.div class="relative h-full w-full" :style="{ rotateX, rotateY, transformStyle: 'preserve-3d' }">
      <slot />
    </motion.div>
  </div>
</template>

<script setup lang="ts">
import { motion, useMotionValue, useSpring, useTransform } from 'motion-v'

const props = withDefaults(defineProps<{ max?: number; perspective?: number }>(), { max: 12, perspective: 1200 })

const px = useMotionValue(0)
const py = useMotionValue(0)
const spx = useSpring(px, { stiffness: 150, damping: 18 })
const spy = useSpring(py, { stiffness: 150, damping: 18 })
const rotateY = useTransform(spx, [-0.5, 0.5], [-props.max, props.max])
const rotateX = useTransform(spy, [-0.5, 0.5], [props.max, -props.max])

function onMove(e: MouseEvent) {
  const r = (e.currentTarget as HTMLElement).getBoundingClientRect()
  px.set((e.clientX - r.left) / r.width - 0.5)
  py.set((e.clientY - r.top) / r.height - 0.5)
}

function onLeave() {
  px.set(0)
  py.set(0)
}
</script>
