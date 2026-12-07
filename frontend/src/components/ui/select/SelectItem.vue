<template>
  <SelectItem
    :value="props.value"
    :class="resolvedClass"
    v-bind="restAttrs"
  >
    <span class="absolute right-2 flex h-3.5 w-3.5 items-center justify-center">
      <SelectItemIndicator>
        <span class="material-symbols-outlined text-midnight text-sm">check</span>
      </SelectItemIndicator>
    </span>
    <SelectItemText>
      <slot />
    </SelectItemText>
  </SelectItem>
</template>

<script setup lang="ts">
import { computed, useAttrs } from 'vue'
import type { ClassValue } from 'clsx'
import { SelectItem, SelectItemIndicator, SelectItemText } from 'radix-vue'
import { cn } from '@/lib/utils'

defineOptions({ inheritAttrs: false })
const props = defineProps<{ value: string }>()
const attrs = useAttrs()
const restAttrs = computed(() => {
  const { class: _c, ...rest } = attrs as Record<string, unknown>
  return rest
})
const baseClass = 'relative flex w-full cursor-default select-none items-center rounded-lg py-2 pl-3 pr-8 text-sm outline-none text-slate-700 focus:bg-slate-100 focus:text-midnight data-[highlighted]:bg-slate-100 data-[highlighted]:text-midnight data-[state=checked]:font-semibold data-[state=checked]:text-midnight data-[disabled]:pointer-events-none data-[disabled]:opacity-50'
const resolvedClass = computed(() => cn(baseClass, (attrs.class ?? '') as ClassValue))
</script>
