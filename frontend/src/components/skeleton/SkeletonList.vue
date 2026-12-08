<template>
  <div role="status" aria-label="Loading">
    <ul :class="divided ? 'divide-y divide-slate-100' : ''">
      <li v-for="i in rows" :key="i" class="flex items-center gap-3.5" :class="rowClass">
        <Skeleton
          v-if="avatar !== 'none'"
          :shape="avatar === 'circle' ? 'circle' : 'block'"
          :class="cn('shrink-0', avatarClass)"
        />
        <div class="min-w-0 flex-1 space-y-2">
          <Skeleton class="h-3.5" :style="{ width: titleWidth(i) }" />
          <Skeleton v-for="l in lines - 1" :key="l" :style="{ width: l === lines - 1 ? '35%' : '70%' }" />
        </div>
        <Skeleton v-if="trailing" class="h-7 w-20 shrink-0 rounded-lg" />
      </li>
    </ul>
    <span class="sr-only">Loading…</span>
  </div>
</template>

<script setup lang="ts">
import { cn } from '@/lib/utils'
import Skeleton from './Skeleton.vue'

/** Rows of avatar + text (+ optional trailing badge/button): conversations, contracts, people. */
withDefaults(
  defineProps<{
    rows?: number
    avatar?: 'circle' | 'square' | 'none'
    /** Avatar size classes, matching the real list (e.g. size-10). */
    avatarClass?: string
    lines?: number
    trailing?: boolean
    divided?: boolean
    /** Row padding, matching the real list. */
    rowClass?: string
  }>(),
  {
    rows: 5,
    avatar: 'circle',
    avatarClass: 'size-10',
    lines: 2,
    trailing: false,
    divided: true,
    rowClass: 'px-5 py-4',
  },
)

const titleWidths = ['55%', '42%', '62%', '48%']
const titleWidth = (i: number) => titleWidths[(i - 1) % titleWidths.length]
</script>
