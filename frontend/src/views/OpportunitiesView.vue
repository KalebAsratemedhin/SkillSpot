<template>
  <AppLayout>
    <div class="mx-auto w-full max-w-[1200px] px-4 md:px-6 lg:px-10 py-6 md:py-10">
      <!-- Header -->
      <div class="flex flex-col gap-4 md:flex-row md:items-end md:justify-between">
        <div>
          <h1 class="text-2xl md:text-3xl font-bold tracking-tight text-midnight">Opportunities</h1>
          <p class="mt-1 text-sm text-slate-500">Jobs you were invited to and proposals you've sent.</p>
        </div>
        <router-link :to="{ name: 'jobs' }">
          <Button variant="outline">Find jobs</Button>
        </router-link>
      </div>

      <!-- Summary -->
      <div class="mt-6 grid grid-cols-2 gap-3 md:grid-cols-4">
        <button
          v-for="stat in summary"
          :key="stat.label"
          type="button"
          class="rounded-2xl border bg-white px-4 py-3.5 text-left transition-colors"
          :class="stat.highlight ? 'border-midnight' : 'border-slate-200 hover:border-slate-300'"
          @click="stat.go()"
        >
          <p class="text-2xl font-bold tabular-nums text-midnight">{{ stat.value }}</p>
          <p class="mt-0.5 flex items-center gap-1.5 text-xs text-slate-500">
            <span class="size-1.5 rounded-full" :class="stat.dot" />
            {{ stat.label }}
          </p>
        </button>
      </div>

      <!-- Tabs -->
      <div class="mt-8 flex gap-6 border-b border-slate-200" role="tablist">
        <button
          v-for="t in tabs"
          :key="t.id"
          type="button"
          role="tab"
          :aria-selected="activeTab === t.id"
          class="-mb-px flex items-center gap-2 border-b-2 pb-3 text-sm font-semibold transition-colors"
          :class="activeTab === t.id ? 'border-midnight text-midnight' : 'border-transparent text-slate-500 hover:text-midnight'"
          @click="setTab(t.id)"
        >
          {{ t.label }}
          <span
            v-if="t.count"
            class="rounded-full px-1.5 text-[11px] font-semibold tabular-nums"
            :class="t.alert ? 'bg-sky-500 text-white' : 'bg-slate-100 text-slate-600'"
          >{{ t.count }}</span>
        </button>
      </div>

      <div class="mt-6">
        <!-- ============ My proposals ============ -->
        <template v-if="activeTab === 'applications'">
          <div class="mb-4 flex flex-wrap gap-1.5">
            <button
              v-for="f in providerFilters"
              :key="f.id"
              type="button"
              class="inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-medium transition-colors"
              :class="appFilter === f.id ? 'border-midnight bg-midnight text-white' : 'border-slate-200 bg-white text-slate-600 hover:border-slate-300'"
              @click="appFilter = f.id"
            >
              {{ f.label }}
              <span class="tabular-nums" :class="appFilter === f.id ? 'text-white/60' : 'text-slate-400'">{{ f.count }}</span>
            </button>
          </div>

          <div v-if="appsLoading && !validApplications.length" class="overflow-hidden rounded-2xl border border-slate-200 bg-white"><SkeletonList :rows="4" avatar="none" :lines="3" trailing row-class="px-5 py-5" /></div>
          <div v-else-if="!filteredProviderApps.length" class="rounded-2xl border border-slate-200 bg-white px-5 py-16 text-center">
            <span class="material-symbols-outlined text-3xl text-slate-300">description</span>
            <p class="mt-1 font-semibold text-midnight">{{ validApplications.length ? 'Nothing here' : 'No proposals yet' }}</p>
            <p class="mt-1 text-sm text-slate-500">
              <template v-if="validApplications.length">No proposals match this filter.</template>
              <template v-else>
                Find a job that fits your skills and send your first proposal.
                <router-link to="/jobs" class="ml-1 font-semibold text-midnight underline-offset-4 hover:underline">Browse jobs</router-link>
              </template>
            </p>
          </div>
          <ul v-else class="divide-y divide-slate-100 overflow-hidden rounded-2xl border border-slate-200 bg-white">
            <li v-for="app in filteredProviderApps" :key="app.id" class="px-5 py-5">
              <div class="flex flex-col gap-4 md:flex-row md:items-start">
                <div class="min-w-0 flex-1">
                  <div class="flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-slate-500">
                    <span>Sent {{ formatDate(app.applied_at || app.created_at) }}</span>
                    <span v-if="app.proposed_rate != null">You offered <span class="font-semibold tabular-nums text-midnight">{{ formatRate(app.proposed_rate) }}</span></span>
                  </div>
                  <router-link
                    v-if="getAppJobId(app)"
                    :to="`/jobs/${getAppJobId(app)}`"
                    class="mt-1 block truncate text-[17px] font-semibold text-midnight no-underline hover:underline underline-offset-4"
                  >{{ app.job_title || 'Job' }}</router-link>
                  <p v-if="app.cover_letter" class="mt-1.5 line-clamp-2 text-sm text-slate-600">{{ app.cover_letter }}</p>
                </div>

                <!-- Progress -->
                <div class="shrink-0 md:w-56">
                  <ol class="flex items-center">
                    <li v-for="(step, i) in progressFor(app)" :key="step.label" class="flex flex-1 items-center last:flex-none">
                      <span
                        class="grid size-5 place-items-center rounded-full"
                        :class="step.state === 'done' ? 'bg-midnight text-white' : step.state === 'stop' ? 'bg-slate-200 text-slate-500' : 'border border-slate-300 bg-white'"
                        :title="step.label"
                      >
                        <span v-if="step.state !== 'todo'" class="material-symbols-outlined text-[12px]">{{ step.state === 'stop' ? 'close' : 'check' }}</span>
                      </span>
                      <span v-if="i < progressFor(app).length - 1" class="mx-1 h-px flex-1" :class="progressFor(app)[i + 1].state === 'todo' ? 'bg-slate-200' : 'bg-midnight'" />
                    </li>
                  </ol>
                  <p class="mt-2 text-xs font-medium" :class="appStatus(app.status).text">{{ appStatus(app.status).caption }}</p>
                </div>

                <div class="flex shrink-0 items-center gap-1.5 md:flex-col md:items-stretch">
                  <Button
                    v-if="app.status === 'ACCEPTED'"
                    size="sm"
                    :disabled="messageLoading === app.id"
                    @click="openChat(app.job_client, app.id)"
                  >
                    Message client
                  </Button>
                  <Button
                    v-if="app.status === 'PENDING'"
                    size="sm"
                    variant="ghost"
                    class="text-slate-500 hover:bg-rose-50 hover:text-rose-600"
                    :loading="withdrawingId === app.id"
                    @click="withdraw(app)"
                  >
                    Withdraw
                  </Button>
                </div>
              </div>
            </li>
          </ul>
        </template>

        <!-- ============ Invitations ============ -->
        <template v-else>
          <div v-if="invitesLoading && !validInvitations.length" class="overflow-hidden rounded-2xl border border-slate-200 bg-white"><SkeletonList :rows="4" avatar="none" :lines="3" trailing row-class="px-5 py-5" /></div>
          <div v-else-if="!validInvitations.length" class="rounded-2xl border border-slate-200 bg-white px-5 py-16 text-center">
            <span class="material-symbols-outlined text-3xl text-slate-300">mail</span>
            <p class="mt-1 font-semibold text-midnight">No invitations yet</p>
            <p class="mt-1 text-sm text-slate-500">Clients can invite you straight from their jobs. A complete profile helps them find you.</p>
            <router-link to="/profile" class="mt-4 inline-block">
              <Button variant="outline" size="sm">Improve my profile</Button>
            </router-link>
          </div>
          <div v-else class="grid gap-4 lg:grid-cols-2">
            <article
              v-for="inv in sortedProviderInvites"
              :key="inv.id"
              class="flex flex-col rounded-2xl border bg-white"
              :class="inv.status === 'PENDING' ? 'border-slate-300' : 'border-slate-200'"
            >
              <div class="flex items-center gap-3 px-5 pt-5">
                <UserAvatar
                  :src="inv.client_avatar"
                  :name="inv.client_name || inv.client_email || 'Client'"
                  size-class="size-9"
                  rounded-class="rounded-full"
                  fallback-class="bg-slate-100 text-midnight"
                  text-class="text-[11px] font-bold"
                />
                <p class="min-w-0 flex-1 text-sm text-slate-600">
                  <span class="font-semibold text-midnight">{{ inv.client_name || inv.client_email || 'A client' }}</span>
                  invited you
                  <span class="block text-xs text-slate-400">{{ formatDate(inv.invited_at ?? inv.created_at ?? '') }}</span>
                </p>
                <span class="inline-flex shrink-0 items-center gap-1.5 rounded-full px-2.5 py-0.5 text-xs font-semibold" :class="inviteStatus(inv.status).chip">
                  <span class="size-1.5 rounded-full" :class="inviteStatus(inv.status).dot" />
                  {{ inviteStatus(inv.status).label }}
                </span>
              </div>

              <div class="flex-1 px-5 pt-4">
                <router-link
                  v-if="getJobId(inv.job)"
                  :to="`/jobs/${getJobId(inv.job)}`"
                  class="text-lg font-semibold leading-snug text-midnight no-underline hover:underline underline-offset-4"
                >{{ invitationJobTitle(inv) }}</router-link>
                <p class="mt-1.5 flex flex-wrap gap-x-4 gap-y-1 text-sm text-slate-500">
                  <span v-if="invitationBudget(inv)" class="font-semibold tabular-nums text-midnight">{{ invitationBudget(inv) }}</span>
                  <span v-if="invitationAddress(inv)" class="truncate">{{ invitationAddress(inv) }}</span>
                </p>
                <div v-if="invitationSkills(inv).length" class="mt-3 flex flex-wrap gap-1.5">
                  <span
                    v-for="skill in invitationSkills(inv).slice(0, 5)"
                    :key="skill"
                    class="rounded-md border border-slate-200 px-2 py-0.5 text-xs text-slate-600"
                  >{{ skill }}</span>
                  <span v-if="invitationSkills(inv).length > 5" class="px-1 py-0.5 text-xs text-slate-400">+{{ invitationSkills(inv).length - 5 }}</span>
                </div>
                <blockquote v-if="inv.message" class="mt-4 rounded-xl bg-slate-50 px-4 py-3 text-sm leading-relaxed text-slate-700">
                  {{ inv.message }}
                </blockquote>
              </div>

              <div class="mt-5 flex items-center gap-2 border-t border-slate-100 px-5 py-3.5">
                <template v-if="inv.status === 'PENDING'">
                  <Button size="sm" :loading="respondingId === `${inv.id}-ACCEPTED`" :disabled="!!respondingId" @click="respond(inv, 'ACCEPTED')">
                    Accept
                  </Button>
                  <Button size="sm" variant="outline" :loading="respondingId === `${inv.id}-DECLINED`" :disabled="!!respondingId" @click="respond(inv, 'DECLINED')">
                    Decline
                  </Button>
                </template>
                <Button
                  v-else-if="inv.status === 'ACCEPTED'"
                  size="sm"
                  :disabled="messageLoading === inv.id"
                  @click="openChat(inv.client, inv.id)"
                >
                  Message client
                </Button>
                <router-link
                  v-if="getJobId(inv.job)"
                  :to="`/jobs/${getJobId(inv.job)}`"
                  class="ml-auto text-sm font-semibold text-slate-500 no-underline hover:text-midnight"
                >
                  View job →
                </router-link>
              </div>
            </article>
          </div>
        </template>
      </div>
    </div>
  </AppLayout>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { toast } from 'vue-sonner'
import { useJobsStore } from '@/stores/jobs'
import { useMessagingStore } from '@/stores/messaging'
import { jobsService, type Job, type JobApplication, type JobInvitation } from '@/services/jobs'
import AppLayout from '@/components/AppLayout.vue'
import SkeletonList from '@/components/skeleton/SkeletonList.vue'
import UserAvatar from '@/components/UserAvatar.vue'
import Button from '@/components/ui/Button.vue'

type Tab = 'applications' | 'invitations'

const route = useRoute()
const router = useRouter()
const jobsStore = useJobsStore()
const messagingStore = useMessagingStore()

const appsLoading = ref(false)
const invitesLoading = ref(false)
const messageLoading = ref<string | null>(null)
const respondingId = ref<string | null>(null)
const withdrawingId = ref<string | null>(null)

/** Invitations first: they need an answer. `?tab=proposals` (or the old `applications`) opens the other tab. */
const activeTab = computed<Tab>(() =>
  route.query.tab === 'proposals' || route.query.tab === 'applications' ? 'applications' : 'invitations',
)
function setTab(tab: Tab) {
  router.replace({ name: 'opportunities', query: tab === 'applications' ? { tab: 'proposals' } : {} })
}

// ---------------- Data ----------------
const validApplications = computed(() =>
  (Array.isArray(jobsStore.applications) ? jobsStore.applications : []).filter(
    (a): a is JobApplication => a != null && a.id != null,
  ),
)
const validInvitations = computed(() =>
  (Array.isArray(jobsStore.invitations) ? jobsStore.invitations : []).filter(
    (i): i is JobInvitation => i != null && i.id != null,
  ),
)

const pendingApps = computed(() => validApplications.value.filter((a) => a.status === 'PENDING').length)
const interviewApps = computed(() => validApplications.value.filter((a) => a.status === 'ACCEPTED').length)
const pendingInvites = computed(() => validInvitations.value.filter((i) => i.status === 'PENDING').length)
const acceptedInvites = computed(() => validInvitations.value.filter((i) => i.status === 'ACCEPTED').length)

const tabs = computed(() => [
  { id: 'invitations' as Tab, label: 'Invitations', count: pendingInvites.value || validInvitations.value.length, alert: pendingInvites.value > 0 },
  { id: 'applications' as Tab, label: 'My proposals', count: validApplications.value.length, alert: false },
])

const summary = computed(() => [
  { label: 'New invitations', value: pendingInvites.value, dot: 'bg-sky-500', highlight: pendingInvites.value > 0, go: () => setTab('invitations') },
  { label: 'Awaiting reply', value: pendingApps.value, dot: 'bg-slate-400', highlight: false, go: () => { setTab('applications'); appFilter.value = 'active' } },
  { label: 'In interview', value: interviewApps.value + acceptedInvites.value, dot: 'bg-emerald-500', highlight: false, go: () => { setTab('applications'); appFilter.value = 'interview' } },
  { label: 'Proposals sent', value: validApplications.value.length, dot: 'bg-midnight', highlight: false, go: () => { setTab('applications'); appFilter.value = 'all' } },
])

// ---------------- Provider: proposals ----------------
type AppFilter = 'all' | 'active' | 'interview' | 'closed'
const appFilter = ref<AppFilter>('all')
function appMatches(a: JobApplication, f: AppFilter) {
  if (f === 'all') return true
  if (f === 'active') return a.status === 'PENDING'
  if (f === 'interview') return a.status === 'ACCEPTED'
  return a.status === 'REJECTED' || a.status === 'WITHDRAWN'
}
const providerFilters = computed(() =>
  ([
    { id: 'all', label: 'All' },
    { id: 'active', label: 'Awaiting reply' },
    { id: 'interview', label: 'Interview' },
    { id: 'closed', label: 'Closed' },
  ] as const).map((f) => ({ ...f, count: validApplications.value.filter((a) => appMatches(a, f.id)).length })),
)
const filteredProviderApps = computed(() => validApplications.value.filter((a) => appMatches(a, appFilter.value)))

const APP_STATUS: Record<string, { caption: string; text: string }> = {
  PENDING: { caption: 'Waiting for the client', text: 'text-slate-500' },
  ACCEPTED: { caption: 'Interview: message the client', text: 'text-emerald-700' },
  REJECTED: { caption: 'Not selected', text: 'text-slate-400' },
  WITHDRAWN: { caption: 'You withdrew', text: 'text-slate-400' },
}
function appStatus(status: string) {
  return APP_STATUS[status] ?? { caption: status, text: 'text-slate-500' }
}

type StepState = 'done' | 'todo' | 'stop'
function progressFor(app: JobApplication): { label: string; state: StepState }[] {
  const closed = app.status === 'REJECTED' || app.status === 'WITHDRAWN'
  return [
    { label: 'Sent', state: 'done' },
    { label: 'Interview', state: app.status === 'ACCEPTED' ? 'done' : closed ? 'stop' : 'todo' },
    { label: 'Hired', state: 'todo' },
  ]
}

async function withdraw(app: JobApplication) {
  withdrawingId.value = app.id
  try {
    await jobsStore.updateApplication(app.id, { status: 'WITHDRAWN' })
    toast.success('Proposal withdrawn.')
  } catch (err: any) {
    toast.error(err.response?.data?.error ?? 'Could not withdraw the proposal.')
  } finally {
    withdrawingId.value = null
  }
}

// ---------------- Invitations ----------------
const INVITE_STATUS: Record<string, { label: string; chip: string; dot: string }> = {
  PENDING: { label: 'New', chip: 'bg-sky-50 text-sky-700', dot: 'bg-sky-500' },
  ACCEPTED: { label: 'Interview', chip: 'bg-emerald-50 text-emerald-700', dot: 'bg-emerald-500' },
  DECLINED: { label: 'Declined', chip: 'bg-slate-100 text-slate-500', dot: 'bg-slate-400' },
}
function inviteStatus(status: string) {
  return INVITE_STATUS[status] ?? { label: status, chip: 'bg-slate-100 text-slate-600', dot: 'bg-slate-400' }
}

const sortedProviderInvites = computed(() => {
  const rank = (s: string) => (s === 'PENDING' ? 0 : s === 'ACCEPTED' ? 1 : 2)
  return [...validInvitations.value].sort((a, b) => rank(a.status) - rank(b.status))
})

async function respond(inv: JobInvitation, status: 'ACCEPTED' | 'DECLINED') {
  respondingId.value = `${inv.id}-${status}`
  try {
    await jobsStore.updateInvitation(inv.id, { status })
    toast.success(status === 'ACCEPTED' ? "Accepted. You're in the interview stage, so message the client." : 'Invitation declined.')
  } catch (err: any) {
    toast.error(err.response?.data?.error ?? 'Could not respond to the invitation.')
  } finally {
    respondingId.value = null
  }
}

/** Old API responses lack job_summary: fill gaps from the job itself. */
const invitationJobs = ref<Record<string, Job>>({})
async function hydrateInvitationJobs(list: JobInvitation[]) {
  const ids = [
    ...new Set(list.filter((i) => !i.job_summary).map((i) => getJobId(i.job)).filter(Boolean) as string[]),
  ].filter((id) => !invitationJobs.value[id])
  if (!ids.length) return
  const results = await Promise.allSettled(ids.map((id) => jobsService.get(id)))
  const next = { ...invitationJobs.value }
  results.forEach((r, i) => {
    if (r.status === 'fulfilled' && r.value.data?.id) next[ids[i]] = r.value.data
  })
  invitationJobs.value = next
}
function jobFor(inv: JobInvitation) {
  const id = getJobId(inv.job)
  return id ? invitationJobs.value[id] : undefined
}
function invitationJobTitle(inv: JobInvitation) {
  const nested = typeof inv.job === 'object' ? inv.job?.title : undefined
  return (inv.job_title || inv.job_summary?.title || jobFor(inv)?.title || nested || 'Job').trim()
}
function invitationSkills(inv: JobInvitation): string[] {
  const fromSummary = inv.job_summary?.required_skills?.map((s) => s.name).filter(Boolean) ?? []
  if (fromSummary.length) return fromSummary
  const job = jobFor(inv)
  return job?.required_skills?.map((s) => s.name).filter(Boolean) ?? job?.tags ?? []
}
function invitationAddress(inv: JobInvitation) {
  const a = inv.job_summary?.address || jobFor(inv)?.address || ''
  return a.split(',').slice(0, 2).join(',')
}
function invitationBudget(inv: JobInvitation): string {
  const job = jobFor(inv)
  const min = inv.job_summary?.budget_min ?? job?.budget_min
  const max = inv.job_summary?.budget_max ?? job?.budget_max
  if (min == null && max == null) return ''
  const schedule = inv.job_summary?.payment_schedule ?? job?.payment_schedule ?? job?.budget_type
  const lo = Number(min ?? max ?? 0)
  const hi = Number(max ?? min ?? 0)
  const money = (n: number) => `$${n.toLocaleString(undefined, { maximumFractionDigits: 0 })}`
  const range = lo === hi ? money(hi) : `${money(lo)}–${hi.toLocaleString()}`
  return schedule === 'HOURLY' || schedule === 'hourly' ? `${range}/hr` : `${range} fixed`
}

// ---------------- Shared ----------------
async function openChat(otherId: string | null | undefined, key: string) {
  if (!otherId) return
  messageLoading.value = key
  try {
    const conv = await messagingStore.createConversation({ participant2_id: otherId, initial_message: '' })
    if (conv?.id) router.push(`/messages/${conv.id}`)
  } catch (err: any) {
    toast.error(err.response?.data?.detail ?? 'Could not open the conversation.')
  } finally {
    messageLoading.value = null
  }
}

function getAppJobId(app: JobApplication): string | null {
  const j = app.job as unknown
  if (typeof j === 'string') return j || null
  return (j as { id?: string } | null)?.id ?? null
}
function getJobId(job: unknown): string | null {
  if (job == null) return null
  if (typeof job === 'string') return job
  return (job as { id?: string }).id ?? null
}
function formatDate(s?: string) {
  if (!s) return ''
  return new Date(s).toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' })
}
function formatRate(rate: number | string) {
  const n = Number(rate)
  return Number.isNaN(n) ? '—' : `$${n.toLocaleString(undefined, { maximumFractionDigits: 2 })}`
}

async function loadApplications() {
  appsLoading.value = true
  try {
    await jobsStore.fetchMyApplications()
  } catch {
    /* error state shown by empty list */
  } finally {
    appsLoading.value = false
  }
}

async function loadInvitations() {
  invitesLoading.value = true
  try {
    await jobsStore.fetchInvitations()
    await hydrateInvitationJobs(jobsStore.invitations)
  } catch {
    /* noop */
  } finally {
    invitesLoading.value = false
  }
}

onMounted(() => {
  // Both lists feed the summary and tab counts.
  void loadApplications()
  void loadInvitations()
})
</script>
