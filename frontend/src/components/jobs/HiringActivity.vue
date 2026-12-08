<template>
  <div>
    <!-- Toolbar -->
    <div class="flex flex-wrap items-center gap-2 border-b border-slate-100 px-4 py-3 md:px-5">
      <div class="flex flex-wrap gap-1.5">
        <button
          v-for="f in filters"
          :key="f.id"
          type="button"
          class="inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-medium transition-colors"
          :class="filter === f.id ? 'border-midnight bg-midnight text-white' : 'border-slate-200 bg-white text-slate-600 hover:border-slate-300'"
          @click="filter = f.id"
        >
          {{ f.label }}
          <span class="tabular-nums" :class="filter === f.id ? 'text-white/60' : 'text-slate-400'">{{ f.count }}</span>
        </button>
      </div>
      <div class="ml-auto flex items-center gap-2">
        <Select :model-value="sort" @update:model-value="(v: string) => (sort = v as 'recent' | 'price')">
          <SelectTrigger class="h-8 w-36 px-2.5 text-xs" aria-label="Sort">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="recent">Most recent</SelectItem>
            <SelectItem value="price">Lowest price</SelectItem>
          </SelectContent>
        </Select>
        <slot name="actions" />
      </div>
    </div>

    <SkeletonList v-if="loading && !candidates.length" :rows="4" row-class="px-4 py-3.5 md:px-5" />

    <div v-else-if="!visible.length" class="px-5 py-14 text-center">
      <span class="material-symbols-outlined text-3xl text-slate-300">group</span>
      <p class="mt-1 font-semibold text-midnight">{{ candidates.length ? 'Nobody here' : 'No activity yet' }}</p>
      <p class="mt-1 text-sm text-slate-500">
        <slot name="empty">{{ candidates.length ? 'No one matches this filter.' : 'Proposals and invited providers will show up here.' }}</slot>
      </p>
    </div>

    <div v-else class="grid md:grid-cols-[18rem_minmax(0,1fr)] lg:grid-cols-[20rem_minmax(0,1fr)]">
      <!-- List -->
      <ul
        class="max-h-[42rem] overflow-y-auto border-slate-100 md:border-r"
        :class="selected && mobileDetail ? 'hidden md:block' : ''"
      >
        <li v-for="c in visible" :key="c.key">
          <button
            type="button"
            class="flex w-full items-start gap-3 border-b border-slate-100 px-4 py-3.5 text-left transition-colors md:px-5"
            :class="selected?.key === c.key ? 'bg-slate-50' : 'hover:bg-slate-50/60'"
            @click="select(c)"
          >
            <div class="relative shrink-0">
              <UserAvatar
                :src="c.avatar"
                :name="c.name"
                size-class="size-10"
                rounded-class="rounded-full"
                fallback-class="bg-slate-100 text-midnight"
                text-class="text-xs font-bold"
              />
              <span
                v-if="c.stage === 'new'"
                class="absolute -right-0.5 -top-0.5 size-2.5 rounded-full bg-sky-500 ring-2 ring-white"
                title="New"
              />
            </div>
            <div class="min-w-0 flex-1">
              <div class="flex items-baseline justify-between gap-2">
                <p class="flex min-w-0 items-center gap-1.5">
                  <span class="truncate text-sm font-semibold text-midnight">{{ c.name }}</span>
                  <ProviderBadge :badge="c.badge" compact />
                </p>
                <span v-if="c.price != null" class="shrink-0 text-sm font-semibold tabular-nums text-midnight">
                  {{ money(c.price) }}<span v-if="hourly" class="text-xs font-normal text-slate-400">/hr</span>
                </span>
              </div>
              <p class="mt-1 flex items-center gap-2 text-xs text-slate-500">
                <span class="inline-flex items-center gap-1">
                  <span class="size-1.5 rounded-full" :class="STAGES[c.stage].dot" />
                  {{ STAGES[c.stage].label }}
                </span>
                <span class="text-slate-300">·</span>
                <span>{{ c.kind === 'invite' ? 'Invited' : 'Applied' }} {{ timeAgo(c.date) }}</span>
              </p>
            </div>
          </button>
        </li>
      </ul>

      <!-- Detail -->
      <div v-if="selected" class="min-w-0" :class="mobileDetail ? '' : 'hidden md:block'">
        <button
          type="button"
          class="flex items-center gap-1 px-4 pt-4 text-sm font-medium text-slate-500 hover:text-midnight md:hidden"
          @click="mobileDetail = false"
        >
          <span class="material-symbols-outlined text-[18px]">arrow_back</span>
          Back
        </button>

        <div class="p-5 md:p-7">
          <!-- Who -->
          <div class="flex flex-wrap items-start gap-4">
            <UserAvatar
              :src="selected.avatar"
              :name="selected.name"
              size-class="size-14"
              rounded-class="rounded-full"
              fallback-class="bg-slate-100 text-midnight"
              text-class="text-base font-bold"
            />
            <div class="min-w-0 flex-1">
              <p class="flex items-center gap-1 text-lg font-semibold text-midnight">
                <span class="truncate">{{ selected.name }}</span>
                <span v-if="profile.verified" class="material-symbols-outlined icon-fill text-[18px] text-sky-500" title="Verified">verified</span>
                <ProviderBadge :badge="selected.badge" class="ml-1" />
              </p>
              <p class="mt-0.5 flex flex-wrap items-center gap-x-3 gap-y-1 text-sm text-slate-500">
                <span v-if="profile.location">{{ profile.location }}</span>
                <span v-if="profile.ratingCount" class="inline-flex items-center gap-0.5">
                  <span class="material-symbols-outlined icon-fill text-[14px] text-amber">star</span>
                  <span class="font-medium text-midnight">{{ profile.rating.toFixed(1) }}</span>
                  ({{ profile.ratingCount }})
                </span>
                <span v-else-if="profile.loaded">No reviews yet</span>
              </p>
            </div>
            <router-link
              :to="`/providers/${selected.providerId}`"
              class="inline-flex h-9 items-center gap-1 rounded-lg border border-slate-200 px-3 text-sm font-semibold text-midnight no-underline hover:border-slate-300 hover:bg-slate-50"
            >
              Profile
              <span class="material-symbols-outlined text-[16px]">arrow_outward</span>
            </router-link>
          </div>

          <!-- Journey -->
          <ol class="mt-6 flex items-center">
            <li v-for="(step, i) in journey" :key="step.label" class="flex flex-1 items-center last:flex-none">
              <div class="flex items-center gap-2">
                <span
                  class="grid size-6 place-items-center rounded-full text-[11px] font-semibold"
                  :class="step.state === 'done' ? 'bg-midnight text-white' : step.state === 'stop' ? 'bg-slate-200 text-slate-500' : 'border border-slate-300 bg-white text-slate-400'"
                >
                  <span v-if="step.state === 'done'" class="material-symbols-outlined text-[14px]">check</span>
                  <span v-else-if="step.state === 'stop'" class="material-symbols-outlined text-[14px]">close</span>
                  <template v-else>{{ i + 1 }}</template>
                </span>
                <span class="whitespace-nowrap text-xs font-medium" :class="step.state === 'todo' ? 'text-slate-400' : 'text-midnight'">{{ step.label }}</span>
              </div>
              <span v-if="i < journey.length - 1" class="mx-3 h-px flex-1" :class="journey[i + 1].state === 'todo' ? 'bg-slate-200' : 'bg-midnight'" />
            </li>
          </ol>

          <!-- Numbers -->
          <dl class="mt-6 grid grid-cols-2 divide-x divide-slate-100 rounded-xl border border-slate-200 sm:grid-cols-3">
            <div class="px-4 py-3">
              <dt class="text-xs text-slate-500">{{ selected.kind === 'proposal' ? 'Their price' : 'Proposed price' }}</dt>
              <dd class="mt-0.5 font-semibold tabular-nums text-midnight">
                {{ selected.price != null ? `${money(selected.price)}${hourly ? '/hr' : ''}` : '—' }}
              </dd>
            </div>
            <div class="px-4 py-3">
              <dt class="text-xs text-slate-500">Usual rate</dt>
              <dd class="mt-0.5 font-semibold tabular-nums text-midnight">{{ profile.usualRate ? `${money(profile.usualRate)}/hr` : '—' }}</dd>
            </div>
            <div class="col-span-2 border-t border-slate-100 px-4 py-3 sm:col-span-1 sm:border-t-0">
              <dt class="text-xs text-slate-500">{{ selected.kind === 'invite' ? 'Invited' : 'Applied' }}</dt>
              <dd class="mt-0.5 font-semibold text-midnight">{{ formatDate(selected.date) }}</dd>
            </div>
          </dl>

          <!-- Message -->
          <div class="mt-6">
            <h3 class="text-xs font-semibold text-slate-500">{{ selected.kind === 'proposal' ? 'Their proposal' : 'Your invitation note' }}</h3>
            <p v-if="selected.letter" class="mt-2 whitespace-pre-line break-words text-[15px] leading-7 text-slate-700">{{ selected.letter }}</p>
            <p v-else class="mt-2 text-sm italic text-slate-400">
              {{ selected.kind === 'proposal' ? 'No message included.' : 'You sent the invite without a note.' }}
            </p>
          </div>

          <!-- Actions -->
          <div class="mt-6 flex flex-wrap items-center gap-2 border-t border-slate-100 pt-5">
            <template v-if="selected.stage === 'new'">
              <Button :loading="busy === 'accept'" :disabled="!!busy" @click="setStatus(selected, 'ACCEPTED')">Move to interview</Button>
              <Button variant="outline" :disabled="!!busy" @click="message(selected)">Message</Button>
              <Button
                variant="ghost"
                class="ml-auto text-slate-500 hover:bg-rose-50 hover:text-rose-600"
                :loading="busy === 'reject'"
                :disabled="!!busy"
                @click="setStatus(selected, 'REJECTED')"
              >
                Decline
              </Button>
            </template>
            <template v-else-if="selected.stage === 'interview'">
              <Button @click="hire(selected)">
                <span class="material-symbols-outlined text-[18px]">contract_edit</span>
                Hire with a contract
              </Button>
              <Button variant="outline" :disabled="!!busy" @click="message(selected)">Message</Button>
              <p class="w-full text-xs text-slate-500 sm:ml-auto sm:w-auto">
                {{ selected.kind === 'invite' ? 'They accepted your invite.' : 'You moved them to interview.' }} Hiring starts the job.
              </p>
            </template>
            <template v-else-if="selected.stage === 'invited'">
              <p class="flex-1 text-sm text-slate-500">Waiting for {{ firstName(selected.name) }} to accept your invite.</p>
              <Button variant="outline" :disabled="!!busy" @click="message(selected)">Message</Button>
            </template>
            <template v-else>
              <p class="flex-1 text-sm text-slate-500">{{ closedReason(selected) }}</p>
              <Button variant="outline" :disabled="!!busy" @click="message(selected)">Message</Button>
            </template>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, reactive, ref, watch } from 'vue'
import ProviderBadge from '@/components/ProviderBadge.vue'
import type { ProviderBadgeCode } from '@/services/profiles'
import SkeletonList from '@/components/skeleton/SkeletonList.vue'
import { useRouter } from 'vue-router'
import { toast } from 'vue-sonner'
import { useJobsStore } from '@/stores/jobs'
import { useMessagingStore } from '@/stores/messaging'
import type { JobApplication, JobInvitation } from '@/services/jobs'
import { profilesService } from '@/services/profiles'
import UserAvatar from '@/components/UserAvatar.vue'
import Button from '@/components/ui/Button.vue'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'

export type ActivityFilter = 'all' | 'new' | 'invited' | 'interview' | 'closed'
type Stage = 'new' | 'invited' | 'interview' | 'closed'

interface Candidate {
  key: string
  kind: 'proposal' | 'invite'
  providerId: string
  name: string
  avatar: string | null
  badge: ProviderBadgeCode | null
  price: number | null
  letter: string
  date: string
  stage: Stage
  rawStatus: string
  app?: JobApplication
  inv?: JobInvitation
}

const props = withDefaults(
  defineProps<{
    jobId: string
    applications: JobApplication[]
    invitations: JobInvitation[]
    hourly?: boolean
    loading?: boolean
  }>(),
  { hourly: false, loading: false },
)
const emit = defineEmits<{ changed: [] }>()
const filter = defineModel<ActivityFilter>('filter', { default: 'all' })

const router = useRouter()
const jobsStore = useJobsStore()
const messagingStore = useMessagingStore()

const sort = ref<'recent' | 'price'>('recent')
const selectedKey = ref<string | null>(null)
const mobileDetail = ref(false)
const busy = ref<string | null>(null)

const STAGES: Record<Stage, { label: string; dot: string }> = {
  new: { label: 'New proposal', dot: 'bg-sky-500' },
  invited: { label: 'Invited', dot: 'bg-slate-400' },
  interview: { label: 'Interview', dot: 'bg-emerald-500' },
  closed: { label: 'Closed', dot: 'bg-slate-300' },
}

function idOf(v: unknown): string {
  if (typeof v === 'string') return v
  return (v as { id?: string } | null)?.id ?? ''
}

/** Proposals and invites as one list of people. An accepted invite is an interview, same as an accepted proposal. */
const candidates = computed((): Candidate[] => {
  const out: Candidate[] = []
  const seen = new Set<string>()
  for (const a of props.applications) {
    const pid = idOf(a.provider)
    seen.add(pid)
    out.push({
      key: `app-${a.id}`,
      kind: 'proposal',
      providerId: pid,
      name: a.provider_summary?.full_name || a.provider_name || a.provider_email || 'Provider',
      avatar: a.provider_summary?.avatar ?? null,
      badge: a.provider_summary?.badge ?? null,
      price: a.proposed_rate != null ? Number(a.proposed_rate) : null,
      letter: a.cover_letter || '',
      date: a.applied_at || a.created_at,
      stage: a.status === 'PENDING' ? 'new' : a.status === 'ACCEPTED' ? 'interview' : 'closed',
      rawStatus: a.status,
      app: a,
    })
  }
  for (const i of props.invitations) {
    const pid = idOf(i.provider)
    if (seen.has(pid)) continue // they applied too: the proposal says more
    out.push({
      key: `inv-${i.id}`,
      kind: 'invite',
      providerId: pid,
      name: i.provider_name || i.provider_email || 'Provider',
      avatar: i.provider_avatar ?? null,
      badge: i.provider_badge ?? null,
      price: null,
      letter: i.message || '',
      date: i.invited_at || i.created_at || '',
      stage: i.status === 'PENDING' ? 'invited' : i.status === 'ACCEPTED' ? 'interview' : 'closed',
      rawStatus: i.status,
      inv: i,
    })
  }
  return out
})

function matches(c: Candidate, f: ActivityFilter) {
  return f === 'all' || c.stage === f
}

const filters = computed(() =>
  ([
    { id: 'all', label: 'All' },
    { id: 'new', label: 'New' },
    { id: 'invited', label: 'Invited' },
    { id: 'interview', label: 'Interview' },
    { id: 'closed', label: 'Closed' },
  ] as const).map((f) => ({ ...f, count: candidates.value.filter((c) => matches(c, f.id)).length })),
)

const visible = computed(() => {
  const list = candidates.value.filter((c) => matches(c, filter.value))
  const time = (c: Candidate) => new Date(c.date).getTime() || 0
  // Things needing you first: new proposals, then interviews, then the rest.
  const rank: Record<Stage, number> = { new: 0, interview: 1, invited: 2, closed: 3 }
  return [...list].sort((a, b) => {
    if (sort.value === 'price') return (a.price ?? Infinity) - (b.price ?? Infinity)
    return rank[a.stage] - rank[b.stage] || time(b) - time(a)
  })
})

const selected = computed(() => visible.value.find((c) => c.key === selectedKey.value) ?? visible.value[0] ?? null)

watch(filter, () => {
  mobileDetail.value = false
})

function select(c: Candidate) {
  selectedKey.value = c.key
  mobileDetail.value = true
}

// ---- Provider details (proposals carry them; invites are fetched once, on view) ----
const providerCache = reactive<Record<string, { location: string; rating: number; ratingCount: number; usualRate: string | null; verified: boolean }>>({})

const profile = computed(() => {
  const c = selected.value
  if (!c) return { loaded: false, location: '', rating: 0, ratingCount: 0, usualRate: null as string | null, verified: false }
  if (c.app?.provider_summary) {
    const s = c.app.provider_summary
    return {
      loaded: true,
      location: s.location,
      rating: Number(s.rating?.average ?? 0),
      ratingCount: s.rating?.count ?? 0,
      usualRate: s.hourly_rate,
      verified: s.is_verified,
    }
  }
  const cached = providerCache[c.providerId]
  return cached ? { loaded: true, ...cached } : { loaded: false, location: '', rating: 0, ratingCount: 0, usualRate: null, verified: false }
})

watch(
  selected,
  async (c) => {
    if (!c || c.app?.provider_summary || providerCache[c.providerId] || !c.providerId) return
    try {
      const { data } = await profilesService.getPublicProvider(c.providerId)
      providerCache[c.providerId] = {
        location: data.location || '',
        rating: Number(data.rating?.average ?? 0),
        ratingCount: data.rating?.count ?? 0,
        usualRate: data.hourly_rate,
        verified: !!data.is_verified,
      }
    } catch {
      /* show what we have */
    }
  },
  { immediate: true },
)

// ---- Journey ----
type StepState = 'done' | 'todo' | 'stop'
const journey = computed(() => {
  const c = selected.value
  if (!c) return []
  const first = { label: c.kind === 'invite' ? 'Invited' : 'Applied', state: 'done' as StepState }
  const closed = c.stage === 'closed'
  return [
    first,
    { label: 'Interview', state: (c.stage === 'interview' ? 'done' : closed ? 'stop' : 'todo') as StepState },
    { label: 'Hired', state: 'todo' as StepState },
  ]
})

function closedReason(c: Candidate) {
  if (c.kind === 'invite') return `${firstName(c.name)} declined your invite.`
  return c.rawStatus === 'WITHDRAWN' ? `${firstName(c.name)} withdrew their proposal.` : 'You declined this proposal.'
}

// ---- Actions ----
async function setStatus(c: Candidate, status: 'ACCEPTED' | 'REJECTED') {
  if (!c.app) return
  busy.value = status === 'ACCEPTED' ? 'accept' : 'reject'
  try {
    await jobsStore.updateApplication(c.app.id, { status })
    toast.success(status === 'ACCEPTED' ? `${firstName(c.name)} moved to interview.` : 'Proposal declined.')
    emit('changed')
  } catch (err: any) {
    toast.error(err.response?.data?.error ?? 'Could not update the proposal.')
  } finally {
    busy.value = null
  }
}

async function message(c: Candidate) {
  if (!c.providerId) return
  busy.value = 'msg'
  try {
    const conv = await messagingStore.createConversation({ participant2_id: c.providerId, initial_message: '' })
    if (conv?.id) router.push(`/messages/${conv.id}`)
  } catch (err: any) {
    toast.error(err.response?.data?.detail ?? 'Could not open the conversation.')
  } finally {
    busy.value = null
  }
}

function hire(c: Candidate) {
  router.push({
    path: '/contracts',
    query: { new: '1', job: props.jobId, provider: c.providerId, ...(c.app ? { application: c.app.id } : {}) },
  })
}

// ---- Formatting ----
function firstName(name: string) {
  return name.split(' ')[0] || name
}
function money(v: number | string) {
  const n = Number(v)
  return Number.isNaN(n) ? '—' : `$${n.toLocaleString(undefined, { maximumFractionDigits: 2 })}`
}
function formatDate(s?: string) {
  if (!s) return '—'
  return new Date(s).toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' })
}
function timeAgo(s?: string) {
  const t = new Date(s ?? '').getTime()
  if (Number.isNaN(t)) return ''
  const mins = Math.max(0, Math.round((Date.now() - t) / 60000))
  if (mins < 60) return mins < 1 ? 'just now' : `${mins}m ago`
  const hrs = Math.round(mins / 60)
  if (hrs < 24) return `${hrs}h ago`
  const days = Math.round(hrs / 24)
  return days < 7 ? `${days}d ago` : formatDate(s)
}
</script>
