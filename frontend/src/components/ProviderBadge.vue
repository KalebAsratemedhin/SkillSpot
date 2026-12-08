<template>
  <span
    v-if="meta"
    class="inline-flex shrink-0 items-center whitespace-nowrap font-semibold leading-none"
    :class="[meta.tone, compact ? 'size-5 justify-center rounded-full' : sizes[size]]"
    :title="meta.hint"
    role="img"
    :aria-label="`${meta.label}: ${meta.hint}`"
  >
    <span class="material-symbols-outlined icon-fill" :class="compact ? 'text-[13px]' : iconSizes[size]" aria-hidden="true">{{ meta.icon }}</span>
    <span v-if="!compact">{{ meta.label }}</span>
  </span>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { ProviderBadgeCode } from '@/services/profiles'

/**
 * A service provider's earned badge. Renders nothing when there is no badge,
 * so it can be dropped next to any provider name unconditionally.
 * Thresholds mirror backend profiles/badges.py (the source of truth).
 */
const props = withDefaults(
  defineProps<{
    badge?: ProviderBadgeCode | '' | null
    size?: 'sm' | 'md'
    /** Icon-only chip for tight rows (conversation list, pickers). */
    compact?: boolean
  }>(),
  { size: 'sm', compact: false },
)

const BADGES: Record<ProviderBadgeCode, { label: string; icon: string; tone: string; hint: string }> = {
  TOP_RATED_PLUS: {
    label: 'Top Rated Plus',
    icon: 'workspace_premium',
    tone: 'bg-midnight text-amber ring-1 ring-amber/40',
    hint: '15+ client reviews averaging 4.8★ or higher',
  },
  TOP_RATED: {
    label: 'Top Rated',
    icon: 'workspace_premium',
    tone: 'bg-amber/15 text-amber-dark ring-1 ring-amber/30',
    hint: '5+ client reviews averaging 4.5★ or higher',
  },
  RISING_TALENT: {
    label: 'Rising Talent',
    icon: 'trending_up',
    tone: 'bg-emerald-50 text-emerald-700 ring-1 ring-emerald-200',
    hint: 'Client reviews averaging 4.0★ or higher',
  },
}

const sizes = {
  sm: 'gap-1 rounded-md px-1.5 py-1 text-[11px]',
  md: 'gap-1.5 rounded-lg px-2.5 py-1.5 text-xs',
} as const

const iconSizes = { sm: 'text-[13px]', md: 'text-[16px]' } as const

const meta = computed(() => (props.badge ? BADGES[props.badge] ?? null : null))
</script>
