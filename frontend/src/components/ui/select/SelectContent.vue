<template>
  <SelectPortal>
    <SelectContent
      :class="resolvedClass"
      :position="position"
      :side-offset="position === 'popper' ? 6 : undefined"
      :collision-padding="12"
    >
      <SelectViewport class="p-1">
        <slot />
      </SelectViewport>
    </SelectContent>
  </SelectPortal>
</template>

<script setup lang="ts">
import { computed, useAttrs } from 'vue'
import type { ClassValue } from 'clsx'
import { SelectPortal, SelectContent, SelectViewport } from 'radix-vue'
import { cn } from '@/lib/utils'

/** Opens below the trigger (popper), at least as wide as it, like every other dropdown. */
withDefaults(defineProps<{ position?: 'item-aligned' | 'popper' }>(), { position: 'popper' })
defineOptions({ inheritAttrs: false })
const attrs = useAttrs()
const baseClass =
  'popover-pop relative z-[60] max-h-80 min-w-[var(--radix-select-trigger-width)] overflow-hidden rounded-xl border border-slate-200 bg-white text-midnight shadow-[0_16px_40px_-16px_rgba(10,17,40,0.25)]'
const resolvedClass = computed(() => cn(baseClass, (attrs.class ?? '') as ClassValue))
</script>
