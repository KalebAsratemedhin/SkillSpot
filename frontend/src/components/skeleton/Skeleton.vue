<template>
  <div :class="cn('skeleton', shapes[shape], $attrs.class as string)" :style="$attrs.style as any" aria-hidden="true" />
</template>

<script setup lang="ts">
import { cn } from '@/lib/utils'

/**
 * The single skeleton building block. Size it with classes (h-*, w-*, size-*);
 * `shape` only picks the default height/corner radius so every skeleton reads the same.
 * Classes passed in win over the defaults (merged with tailwind-merge).
 */
defineOptions({ inheritAttrs: false })
withDefaults(defineProps<{ shape?: 'line' | 'circle' | 'block' }>(), { shape: 'line' })

const shapes = {
  line: 'h-3 rounded-md',
  circle: 'rounded-full',
  block: 'rounded-xl',
} as const
</script>
