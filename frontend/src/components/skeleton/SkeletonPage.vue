<template>
  <div role="status" aria-label="Loading" class="space-y-6">
    <!-- Header -->
    <section v-if="header" class="rounded-2xl border border-slate-200 bg-white p-5 md:p-8">
      <div v-if="avatar" class="flex flex-col items-center gap-6 sm:flex-row sm:items-start">
        <Skeleton shape="circle" class="size-24 shrink-0 md:size-28" />
        <div class="w-full flex-1 space-y-3 pt-2">
          <Skeleton class="mx-auto h-7 w-1/2 rounded-lg sm:mx-0" />
          <Skeleton class="mx-auto h-4 w-1/3 sm:mx-0" />
          <Skeleton class="mx-auto w-1/4 sm:mx-0" />
        </div>
      </div>
      <div v-else class="space-y-4">
        <Skeleton class="w-32" />
        <Skeleton class="h-8 w-2/3 rounded-lg" />
        <div class="flex gap-3">
          <Skeleton class="h-6 w-20 rounded-lg" />
          <Skeleton class="h-6 w-28 rounded-lg" />
        </div>
      </div>
    </section>

    <!-- Body -->
    <div class="grid gap-6" :class="sidebar ? 'lg:grid-cols-[minmax(0,1fr)_340px]' : ''">
      <section class="space-y-4 rounded-2xl border border-slate-200 bg-white p-5 md:p-6">
        <Skeleton class="h-5 w-40 rounded-lg" />
        <div class="space-y-3">
          <Skeleton v-for="(w, i) in bodyWidths" :key="i" :style="{ width: w }" />
        </div>
      </section>
      <aside v-if="sidebar" class="hidden space-y-4 rounded-2xl border border-slate-200 bg-white p-5 md:p-6 lg:block">
        <Skeleton class="w-24" />
        <Skeleton class="h-8 w-36 rounded-lg" />
        <div class="space-y-3 border-t border-slate-100 pt-4">
          <div v-for="i in 4" :key="i" class="flex justify-between gap-6">
            <Skeleton class="w-20" />
            <Skeleton class="w-24" />
          </div>
        </div>
      </aside>
    </div>
    <span class="sr-only">Loading…</span>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import Skeleton from './Skeleton.vue'

/** Detail-page placeholder: header card, body card, optional sidebar. */
const props = withDefaults(
  defineProps<{ header?: boolean; avatar?: boolean; sidebar?: boolean; lines?: number }>(),
  { header: true, avatar: false, sidebar: true, lines: 7 },
)

const pattern = ['94%', '82%', '88%', '70%', '90%', '76%', '84%']
const bodyWidths = computed(() =>
  Array.from({ length: props.lines }, (_, i) => (i === props.lines - 1 ? '40%' : pattern[i % pattern.length])),
)
</script>
