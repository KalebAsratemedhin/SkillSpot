<template>
  <SelectTrigger :class="resolvedClass">
    <slot />
    <SelectIcon as-child>
      <span class="material-symbols-outlined pointer-events-none -mr-1 shrink-0 text-[18px] text-slate-400 transition-transform duration-200 group-data-[state=open]:rotate-180">expand_more</span>
    </SelectIcon>
  </SelectTrigger>
</template>

<script setup lang="ts">
import { computed, useAttrs } from 'vue'
import type { ClassValue } from 'clsx'
import { SelectIcon, SelectTrigger } from 'radix-vue'
import { cn } from '@/lib/utils'

/**
 * The app's one dropdown trigger: same height, border and focus ring as inputs and
 * DatePicker. Size it with classes (h-9, w-44, …); pass `dark` styles only on dark surfaces.
 */
defineOptions({ inheritAttrs: false })
const attrs = useAttrs()
const baseClass =
  'group flex h-10 w-full items-center justify-between gap-2 rounded-lg border border-slate-200 bg-white px-3 text-left text-sm font-medium text-midnight transition-colors ' +
  'hover:border-slate-300 focus:outline-none focus-visible:ring-4 focus-visible:ring-amber/20 data-[state=open]:border-midnight ' +
  'data-[placeholder]:font-normal data-[placeholder]:text-slate-400 disabled:cursor-not-allowed disabled:opacity-50 [&>span:first-child]:truncate'
const resolvedClass = computed(() => cn(baseClass, (attrs.class ?? '') as ClassValue))
</script>
