<template>
  <div v-if="total > 1" class="flex items-center justify-between mt-2">
    <button
      type="button"
      class="size-7 rounded-md flex items-center justify-center text-slate-500 hover:bg-slate-100 hover:text-midnight disabled:opacity-40 disabled:hover:bg-transparent"
      :disabled="page <= 1"
      aria-label="Previous page"
      @click="emit('update:page', page - 1)"
    >
      <span class="material-symbols-outlined text-[18px]">chevron_left</span>
    </button>
    <span class="text-[11px] text-slate-400">{{ page }} / {{ total }}</span>
    <button
      type="button"
      class="size-7 rounded-md flex items-center justify-center text-slate-500 hover:bg-slate-100 hover:text-midnight disabled:opacity-40 disabled:hover:bg-transparent"
      :disabled="page >= total"
      aria-label="Next page"
      @click="emit('update:page', page + 1)"
    >
      <span class="material-symbols-outlined text-[18px]">chevron_right</span>
    </button>
  </div>
</template>

<script setup lang="ts">
defineProps<{ page: number; total: number }>()
const emit = defineEmits<{ 'update:page': [value: number] }>()
</script>
