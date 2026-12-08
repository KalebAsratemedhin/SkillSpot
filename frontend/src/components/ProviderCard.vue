<template>
  <article
    class="group relative flex h-full flex-col rounded-2xl border border-slate-200 bg-white transition-[border-color,box-shadow] hover:border-slate-300 hover:shadow-[0_6px_24px_-12px_rgba(10,17,40,0.18)]"
  >
    <div class="flex-1 p-5">
      <div class="flex items-start gap-4">
        <div class="relative shrink-0">
          <UserAvatar
            :src="provider.avatar"
            :name="provider.full_name"
            size-class="size-14"
            rounded-class="rounded-full"
            fallback-class="bg-slate-100 text-midnight"
            text-class="text-base font-bold"
          />
          <span
            v-if="availability"
            class="absolute bottom-0 right-0 size-3.5 rounded-full ring-2 ring-white"
            :class="availability.dot"
            :title="availability.label"
          />
        </div>

        <div class="min-w-0 flex-1">
          <h3 class="flex items-center gap-1 text-base font-semibold text-midnight">
            <router-link
              :to="`/providers/${provider.user_id}`"
              class="truncate no-underline text-inherit after:absolute after:inset-0 after:rounded-2xl after:content-[''] focus-visible:outline-none group-hover:underline decoration-slate-300 underline-offset-4"
            >
              {{ provider.full_name || 'Service provider' }}
            </router-link>
            <span
              v-if="provider.is_verified"
              class="material-symbols-outlined icon-fill shrink-0 text-[17px] text-sky-500"
              title="Verified"
            >verified</span>
          </h3>
          <ProviderBadge v-if="provider.badge" :badge="provider.badge" class="mt-1.5" />
          <p class="mt-0.5 truncate text-sm text-slate-500">
            {{ provider.location || 'Location not set' }}
          </p>
          <p class="mt-1.5 flex items-center gap-1 text-xs text-slate-500">
            <template v-if="ratingCount > 0">
              <span class="flex" aria-hidden="true">
                <span
                  v-for="i in 5"
                  :key="i"
                  class="material-symbols-outlined text-[14px]"
                  :class="i <= Math.round(ratingAverage) ? 'icon-fill text-amber' : 'text-slate-300'"
                >star</span>
              </span>
              <span class="font-semibold text-midnight">{{ ratingAverage.toFixed(1) }}</span>
              <span>({{ ratingCount }} {{ ratingCount === 1 ? 'review' : 'reviews' }})</span>
            </template>
            <span v-else>New on SkillSpot{{ memberSince ? ` · since ${memberSince}` : '' }}</span>
          </p>
        </div>
      </div>

      <div v-if="skills.length" class="mt-4 flex flex-wrap gap-1.5">
        <span
          v-for="s in skills.slice(0, 4)"
          :key="s.id"
          class="rounded-md border border-slate-200 px-2 py-0.5 text-xs text-slate-600"
        >
          {{ s.name }}
        </span>
        <span v-if="skills.length > 4" class="px-1 py-0.5 text-xs text-slate-400">+{{ skills.length - 4 }}</span>
      </div>
    </div>

    <div class="flex items-center justify-between gap-3 border-t border-slate-100 px-5 py-3.5">
      <div>
        <p v-if="rate" class="text-[15px] font-semibold tabular-nums text-midnight">
          {{ rate }}<span class="text-xs font-normal text-slate-500">/hr</span>
        </p>
        <p v-else class="text-sm font-medium text-slate-500">Rate on request</p>
        <p v-if="availability" class="text-[11px] text-slate-500">{{ availability.label }}</p>
      </div>
      <span
        class="flex items-center gap-1 text-sm font-semibold text-slate-400 transition-colors group-hover:text-midnight"
        aria-hidden="true"
      >
        View profile
        <span class="material-symbols-outlined text-[18px] transition-transform group-hover:translate-x-0.5">arrow_forward</span>
      </span>
    </div>
  </article>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import ProviderBadge from '@/components/ProviderBadge.vue'
import type { PublicProvider } from '@/services/profiles'
import UserAvatar from '@/components/UserAvatar.vue'

const props = defineProps<{ provider: PublicProvider }>()

const skills = computed(() => props.provider.headline_skills ?? [])
const ratingCount = computed(() => props.provider.rating?.count ?? 0)
const ratingAverage = computed(() => Number(props.provider.rating?.average ?? 0))

const rate = computed(() => {
  const n = Number(props.provider.hourly_rate)
  return props.provider.hourly_rate && !Number.isNaN(n) ? `$${n.toLocaleString()}` : ''
})

const memberSince = computed(() => {
  const d = new Date(props.provider.member_since)
  return Number.isNaN(d.getTime()) ? '' : d.toLocaleDateString(undefined, { month: 'short', year: 'numeric' })
})

const AVAILABILITY: Record<string, { label: string; dot: string }> = {
  AVAILABLE: { label: 'Available now', dot: 'bg-emerald-500' },
  BUSY: { label: 'Limited availability', dot: 'bg-amber' },
  UNAVAILABLE: { label: 'Not taking work', dot: 'bg-slate-300' },
}
const availability = computed(() => AVAILABILITY[String(props.provider.availability || '').toUpperCase()] ?? null)
</script>
