<template>
  <div role="status" aria-label="Loading" :class="compact ? 'space-y-2.5 py-3' : 'space-y-3 py-6'">
    <Skeleton v-for="(w, i) in widths" :key="i" :style="{ width: w }" />
    <span class="sr-only">Loading…</span>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import Skeleton from './Skeleton.vue'

/** Paragraph-shaped placeholder for a section of text. */
const props = withDefaults(defineProps<{ lines?: number; compact?: boolean }>(), {
  lines: 4,
  compact: false,
})

const pattern = ['92%', '78%', '86%', '64%', '72%', '88%']
const widths = computed(() =>
  Array.from({ length: Math.max(1, props.lines) }, (_, i) =>
    // The last line of a paragraph is always short.
    i === props.lines - 1 && props.lines > 1 ? '45%' : pattern[i % pattern.length],
  ),
)
</script>
