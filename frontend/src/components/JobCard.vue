<template>
  <article
    class="group relative rounded-2xl border border-slate-200 bg-white transition-[border-color,box-shadow] hover:border-slate-300 hover:shadow-[0_6px_24px_-12px_rgba(10,17,40,0.18)]"
  >
    <div class="p-5 sm:p-6">
      <!-- Who + when -->
      <div class="mb-3 flex items-center gap-2.5 text-xs text-slate-500">
        <template v-if="!mine && posterName">
          <UserAvatar
            :src="job.client_profile?.avatar"
            :name="posterName"
            size-class="size-6"
            rounded-class="rounded-full"
            fallback-class="bg-slate-200 text-midnight"
            text-class="text-[9px] font-bold"
          />
          <span class="truncate font-medium text-slate-700">{{ posterName }}</span>
          <span v-if="posterRating" class="flex shrink-0 items-center gap-0.5">
            <span class="material-symbols-outlined icon-fill text-[13px] text-amber">star</span>
            {{ posterRating }}
          </span>
          <span class="text-slate-300">·</span>
        </template>
        <span class="shrink-0">{{ mine ? 'Posted ' : '' }}{{ postedAgo }}</span>

        <span class="ml-auto flex shrink-0 items-center gap-1.5">
          <span
            v-if="job.my_application"
            class="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-2 py-0.5 text-[11px] font-semibold text-emerald-700"
          >
            <span class="material-symbols-outlined text-[13px]">check</span>
            Applied
          </span>
          <span v-if="badge" class="inline-flex items-center gap-1.5 rounded-full px-2 py-0.5 text-[11px] font-semibold" :class="badgeTone.chip">
            <span class="size-1.5 rounded-full" :class="badgeTone.dot" />
            {{ badge }}
          </span>
        </span>
      </div>

      <!-- Title (stretched link makes the whole card clickable) -->
      <h3 class="text-[17px] font-semibold leading-snug text-midnight">
        <router-link
          :to="`/jobs/${job.id}`"
          class="no-underline text-inherit after:absolute after:inset-0 after:rounded-2xl after:content-[''] focus-visible:outline-none group-hover:underline decoration-slate-300 underline-offset-4"
        >
          {{ job.title }}
        </router-link>
      </h3>
      <p v-if="description" class="mt-1.5 line-clamp-2 text-sm leading-relaxed text-slate-600">
        {{ description }}
      </p>

      <div v-if="skills.length" class="mt-3.5 flex flex-wrap gap-1.5">
        <span
          v-for="s in skills.slice(0, 4)"
          :key="s"
          class="rounded-md border border-slate-200 px-2 py-0.5 text-xs text-slate-600"
        >
          {{ s }}
        </span>
        <span v-if="skills.length > 4" class="px-1 py-0.5 text-xs text-slate-400">+{{ skills.length - 4 }}</span>
      </div>
    </div>

    <!-- Facts -->
    <div class="flex flex-wrap items-center gap-x-6 gap-y-3 border-t border-slate-100 px-5 py-3.5 sm:px-6">
      <div>
        <p class="text-[15px] font-semibold tabular-nums text-midnight">{{ budget }}</p>
        <p class="text-[11px] text-slate-500">{{ isHourly ? 'Hourly rate' : 'Fixed price' }}</p>
      </div>
      <div v-if="address" class="min-w-0 max-w-[14rem]">
        <p class="truncate text-sm font-medium text-midnight">{{ address }}</p>
        <p class="text-[11px] text-slate-500">Location</p>
      </div>
      <div v-if="job.applications_count != null">
        <p class="text-sm font-medium tabular-nums text-midnight">{{ job.applications_count }}</p>
        <p class="text-[11px] text-slate-500">{{ job.applications_count === 1 ? 'Applicant' : 'Applicants' }}</p>
      </div>

      <div class="relative z-10 ml-auto flex items-center gap-2">
        <router-link
          v-if="showApply && !job.my_application"
          :to="`/jobs/${job.id}`"
          class="inline-flex h-9 items-center rounded-lg bg-midnight px-4 text-sm font-semibold text-white no-underline transition-colors hover:bg-midnight-light"
        >
          Apply
        </router-link>
        <router-link
          v-else-if="mine"
          :to="`/jobs/${job.id}`"
          class="inline-flex h-9 items-center rounded-lg border border-slate-200 px-3.5 text-sm font-semibold text-midnight no-underline transition-colors hover:border-slate-300 hover:bg-slate-50"
        >
          Manage
        </router-link>
        <span
          v-else
          class="material-symbols-outlined text-[20px] text-slate-300 transition-transform group-hover:translate-x-0.5 group-hover:text-midnight"
          aria-hidden="true"
        >arrow_forward</span>
      </div>
    </div>
  </article>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { type Job, jobAddressText } from '@/services/jobs'
import UserAvatar from '@/components/UserAvatar.vue'

const props = withDefaults(
  defineProps<{
    job: Job
    /** Status label (e.g. "Draft", "Closed"); omitted for ordinary open jobs. */
    badge?: string
    /** Show the Apply button (providers browsing open jobs). */
    showApply?: boolean
    /** The viewer owns this job ("My jobs" tab). */
    mine?: boolean
  }>(),
  { showApply: false, mine: false },
)

const description = computed(() => props.job.description?.trim().replace(/\s+/g, ' ') || '')
const address = computed(() => jobAddressText(props.job))
const posterName = computed(() => props.job.client_profile?.full_name || props.job.client_name || '')
const posterRating = computed(() => {
  const r = props.job.client_rating
  return r && r.count > 0 && r.average != null ? Number(r.average).toFixed(1) : ''
})

const skills = computed(() => {
  if (props.job.required_skills?.length) return props.job.required_skills.map((s) => s.name)
  return props.job.tags ?? []
})

const isHourly = computed(() => props.job.payment_schedule === 'HOURLY' || props.job.budget_type === 'hourly')

function money(n?: number | null) {
  return `$${Number(n ?? 0).toLocaleString()}`
}

const budget = computed(() => {
  const min = props.job.budget_min
  const max = props.job.budget_max
  if (isHourly.value) {
    const lo = min ?? max ?? 0
    const hi = max ?? lo
    return lo === hi ? `${money(lo)}/hr` : `${money(lo)}–${Number(hi).toLocaleString()}/hr`
  }
  if (props.job.budget_type === 'fixed' || props.job.payment_schedule === 'FIXED' || min == null || min === max) {
    return money(max ?? min)
  }
  return `${money(min)}–${Number(max ?? 0).toLocaleString()}`
})

const postedAgo = computed(() => {
  const t = new Date(props.job.created_at).getTime()
  if (Number.isNaN(t)) return ''
  const mins = Math.max(0, Math.round((Date.now() - t) / 60000))
  if (mins < 1) return 'just now'
  if (mins < 60) return `${mins}m ago`
  const hrs = Math.round(mins / 60)
  if (hrs < 24) return `${hrs}h ago`
  const days = Math.round(hrs / 24)
  if (days < 7) return `${days}d ago`
  return new Date(t).toLocaleDateString(undefined, { month: 'short', day: 'numeric' })
})

const BADGE_TONES: Record<string, { chip: string; dot: string }> = {
  OPEN: { chip: 'bg-emerald-50 text-emerald-700', dot: 'bg-emerald-500' },
  DRAFT: { chip: 'bg-slate-100 text-slate-600', dot: 'bg-slate-400' },
  IN_PROGRESS: { chip: 'bg-sky-50 text-sky-700', dot: 'bg-sky-500' },
  COMPLETED: { chip: 'bg-slate-100 text-slate-700', dot: 'bg-midnight' },
  CLOSED: { chip: 'bg-slate-100 text-slate-600', dot: 'bg-slate-400' },
  CANCELLED: { chip: 'bg-rose-50 text-rose-700', dot: 'bg-rose-500' },
}
const badgeTone = computed(
  () => BADGE_TONES[props.job.status] ?? { chip: 'bg-slate-100 text-slate-600', dot: 'bg-slate-400' },
)
</script>
