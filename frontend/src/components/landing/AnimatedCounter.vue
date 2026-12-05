<template>
  <span ref="el" class="tabular-nums">{{ prefix }}{{ display }}{{ suffix }}</span>
</template>

<script setup lang="ts">
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { animate, inView } from 'motion-v'

const props = withDefaults(
  defineProps<{ value: number; prefix?: string; suffix?: string; decimals?: number; duration?: number }>(),
  { prefix: '', suffix: '', decimals: 0, duration: 2.2 },
)

const el = ref<HTMLElement | null>(null)
const format = (n: number) =>
  n.toLocaleString('en-US', { minimumFractionDigits: props.decimals, maximumFractionDigits: props.decimals })
const display = ref(format(0))

let controls: { stop: () => void } | undefined
let stopObserving: (() => void) | undefined
onMounted(() => {
  if (!el.value) return
  stopObserving = inView(
    el.value,
    () => {
      controls = animate(0, props.value, {
        duration: props.duration,
        ease: [0.16, 1, 0.3, 1],
        onUpdate: (latest: number) => {
          display.value = format(latest)
        },
      })
      stopObserving?.() // run once
    },
    { margin: '0px 0px -10% 0px' },
  )
})
onBeforeUnmount(() => {
  stopObserving?.()
  controls?.stop()
})
</script>
