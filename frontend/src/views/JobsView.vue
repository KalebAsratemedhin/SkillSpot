<template>
  <AppLayout>
    <div class="w-full max-w-[1400px] mx-auto px-4 md:px-6 lg:px-10 py-6 md:py-10">
      <!-- Page header -->
      <div class="flex flex-col sm:flex-row sm:items-end justify-between gap-4 mb-6">
        <div>
          <h1 class="text-3xl md:text-4xl font-bold text-midnight tracking-tight">Jobs</h1>
          <p class="text-slate-500 text-sm md:text-base mt-1.5">{{ subtitle }}</p>
        </div>
        <router-link v-if="authStore.isClient" to="/jobs/create" class="shrink-0">
          <Button variant="default" class="h-11 px-5 rounded-lg gap-1.5">
            <span class="material-symbols-outlined text-lg">add</span>
            Post a job
          </Button>
        </router-link>
      </div>

      <!-- Tabs -->
      <div class="flex gap-1 border-b border-slate-200 mb-5 overflow-x-auto">
        <button
          v-for="t in visibleTabs"
          :key="t.id"
          type="button"
          class="relative -mb-px flex items-center gap-2 whitespace-nowrap border-b-2 px-3 pb-3 pt-1 text-sm font-semibold transition-colors"
          :class="tab === t.id ? 'border-amber text-midnight' : 'border-transparent text-slate-500 hover:text-midnight'"
          @click="setTab(t.id)"
        >
          {{ t.label }}
          <span
            v-if="t.id === 'mine' && myJobsCount != null"
            class="rounded-full px-1.5 py-0.5 text-[11px] font-bold leading-none"
            :class="tab === 'mine' ? 'bg-amber/15 text-amber-dark' : 'bg-slate-100 text-slate-500'"
          >{{ myJobsCount }}</span>
        </button>
      </div>

      <!-- Search -->
      <form
        class="flex flex-col md:flex-row md:items-center rounded-xl border border-slate-200 bg-white shadow-sm mb-6 focus-within:border-slate-300"
        @submit.prevent="runSearch"
      >
        <AutocompleteInput
          v-model="query"
          class="flex-1 h-12"
          input-wrapper-class="px-4"
          icon="search"
          clearable
          :placeholder="searchPlaceholder"
          :suggestions="keywordSuggestions"
          :loading="keywordLoading"
          @update:model-value="onKeywordInput"
          @select="onKeywordSelect"
          @clear="runSearch"
        />
        <div class="hidden md:block h-6 w-px bg-slate-200" />
        <AutocompleteInput
          v-model="location"
          class="h-12 border-t md:border-t-0 border-slate-100 md:w-72"
          input-wrapper-class="px-4"
          icon="location_on"
          clearable
          placeholder="Location"
          :suggestions="locationSuggestions"
          :loading="locationLoading"
          @update:model-value="onLocationInput"
          @select="onLocationSelect"
          @clear="runSearch"
        />
        <div class="p-1.5 border-t md:border-t-0 border-slate-100">
          <Button type="submit" class="w-full md:w-auto h-9 px-5 rounded-lg bg-midnight text-white hover:bg-midnight-light">
            Search
          </Button>
        </div>
      </form>

      <div class="flex flex-col lg:flex-row gap-6 lg:gap-8">
        <!-- Filters -->
        <aside class="w-full lg:w-64 shrink-0">
          <button
            type="button"
            class="lg:hidden flex w-full items-center justify-between rounded-xl border border-slate-200 bg-white px-4 h-11 text-sm font-semibold text-midnight"
            @click="filtersOpen = !filtersOpen"
          >
            <span class="flex items-center gap-2">
              <span class="material-symbols-outlined text-lg">tune</span>
              Filters
              <span v-if="activeFilterCount" class="rounded-full bg-amber px-1.5 text-[11px] font-bold text-midnight">{{ activeFilterCount }}</span>
            </span>
            <span class="material-symbols-outlined text-lg">{{ filtersOpen ? 'expand_less' : 'expand_more' }}</span>
          </button>

          <div
            class="mt-3 lg:mt-0 lg:sticky lg:top-24 rounded-xl border border-slate-200 bg-white p-5 space-y-6"
            :class="filtersOpen ? 'block' : 'hidden lg:block'"
          >
            <div class="flex items-center justify-between">
              <h2 class="text-sm font-bold text-midnight">Filters</h2>
              <button
                type="button"
                class="text-xs font-semibold text-slate-500 hover:text-midnight disabled:opacity-40"
                :disabled="!activeFilterCount"
                @click="clearFilters"
              >
                Reset
              </button>
            </div>

            <div>
              <h3 :class="filterLabelClass">Skill</h3>
              <AutocompleteInput
                v-model="skillText"
                class="h-10"
                input-wrapper-class="rounded-lg border border-slate-200 px-3 text-sm focus-within:border-slate-400"
                placeholder="All skills"
                open-on-focus
                clearable
                :suggestions="skillSuggestions"
                @select="(s) => setSkill(s.id)"
                @clear="setSkill('__all__')"
                @close="syncSkillText"
              />
            </div>

            <template v-if="isJobTab">
              <div>
                <h3 :class="filterLabelClass">Budget ($)</h3>
                <div class="grid grid-cols-2 gap-2">
                  <input
                    v-model.number="budgetMin"
                    type="number"
                    min="0"
                    placeholder="Min"
                    :class="numberInputClass"
                    @change="applyFilters"
                  />
                  <input
                    v-model.number="budgetMax"
                    type="number"
                    min="0"
                    placeholder="Max"
                    :class="numberInputClass"
                    @change="applyFilters"
                  />
                </div>
              </div>
              <div>
                <h3 :class="filterLabelClass">Payment</h3>
                <div class="grid grid-cols-3 rounded-lg bg-slate-100 p-1 text-xs font-semibold">
                  <button
                    v-for="opt in paymentOptions"
                    :key="opt.value"
                    type="button"
                    class="rounded-md py-1.5 transition-colors"
                    :class="paymentSchedule === opt.value ? 'bg-white text-midnight shadow-sm' : 'text-slate-500 hover:text-midnight'"
                    @click="paymentSchedule = opt.value"
                  >
                    {{ opt.label }}
                  </button>
                </div>
              </div>
            </template>

            <template v-else>
              <div>
                <h3 :class="filterLabelClass">Hourly rate ($)</h3>
                <div class="grid grid-cols-2 gap-2">
                  <input
                    v-model.number="rateMin"
                    type="number"
                    min="0"
                    placeholder="Min"
                    :class="numberInputClass"
                    @change="applyFilters"
                  />
                  <input
                    v-model.number="rateMax"
                    type="number"
                    min="0"
                    placeholder="Max"
                    :class="numberInputClass"
                    @change="applyFilters"
                  />
                </div>
              </div>
              <label class="flex items-center gap-2.5 text-sm font-medium text-slate-700 cursor-pointer">
                <input v-model="verifiedOnly" type="checkbox" class="size-4 rounded border-slate-300 text-amber focus:ring-amber" />
                Verified providers only
              </label>
            </template>
          </div>
        </aside>

        <!-- Results -->
        <section class="flex-1 min-w-0">
          <!-- Toolbar -->
          <div class="flex flex-col-reverse sm:flex-row sm:items-center justify-between gap-3 mb-4">
            <div v-if="isJobTab" class="flex flex-wrap gap-1.5">
              <button
                v-for="s in statusOptions"
                :key="s.value"
                type="button"
                class="rounded-full border px-3 py-1 text-xs font-semibold transition-colors"
                :class="jobStatus === s.value
                  ? 'border-midnight bg-midnight text-white'
                  : 'border-slate-200 bg-white text-slate-600 hover:border-slate-300 hover:text-midnight'"
                @click="jobStatus = s.value"
              >
                {{ s.label }}
              </button>
            </div>
            <p v-else class="text-sm text-slate-500">
              {{ resultsLabel }}
            </p>

            <div class="flex items-center gap-3 sm:ml-auto">
              <p v-if="isJobTab" class="text-sm text-slate-500 whitespace-nowrap">{{ resultsLabel }}</p>
              <Select v-model="ordering">
                <SelectTrigger :class="[selectTriggerClass, 'h-9 w-44']">
                  <SelectValue placeholder="Best match" />
                </SelectTrigger>
                <SelectContent :class="selectContentClass">
                  <SelectItem value="relevance" :class="selectItemClass">Best match</SelectItem>
                  <template v-if="isJobTab">
                    <SelectItem value="-created_at" :class="selectItemClass">Newest</SelectItem>
                    <SelectItem value="-budget_max" :class="selectItemClass">Highest budget</SelectItem>
                  </template>
                  <template v-else>
                    <SelectItem value="-rating" :class="selectItemClass">Top rated</SelectItem>
                    <SelectItem value="hourly_rate" :class="selectItemClass">Rate: low to high</SelectItem>
                    <SelectItem value="-hourly_rate" :class="selectItemClass">Rate: high to low</SelectItem>
                  </template>
                </SelectContent>
              </Select>
            </div>
          </div>

          <!-- First load: skeletons -->
          <div v-if="loading && !hasResults">
            <div v-if="isJobTab" class="space-y-3">
              <div v-for="i in 4" :key="i" class="rounded-xl border border-slate-200 bg-white p-5 md:p-6 animate-pulse">
                <div class="h-5 w-2/3 bg-slate-200 rounded-lg mb-3" />
                <div class="flex gap-3 mb-3">
                  <div class="h-3 w-24 bg-slate-200 rounded" />
                  <div class="h-3 w-32 bg-slate-200 rounded" />
                </div>
                <SectionLoader :lines="2" compact />
              </div>
            </div>
            <div v-else class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div v-for="i in 4" :key="i" class="rounded-xl border border-slate-200 bg-white p-5 animate-pulse">
                <div class="flex gap-4">
                  <div class="size-14 rounded-xl bg-slate-200 shrink-0" />
                  <div class="flex-1 space-y-2">
                    <div class="h-4 w-2/3 bg-slate-200 rounded" />
                    <div class="h-3 w-1/3 bg-slate-200 rounded" />
                    <div class="h-3 w-1/2 bg-slate-200 rounded mt-2" />
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Empty -->
          <div
            v-else-if="!hasResults && !loading"
            class="flex flex-col items-center text-center py-16 px-6 rounded-xl border border-dashed border-slate-300 bg-white"
          >
            <span class="material-symbols-outlined text-4xl text-slate-300 mb-3">{{ tab === 'mine' ? 'work_outline' : 'search_off' }}</span>
            <template v-if="tab === 'mine' && !activeFilterCount && !query.trim() && !location.trim()">
              <p class="font-semibold text-midnight">You haven't posted any jobs yet</p>
              <p class="text-sm text-slate-500 mt-1 mb-5">Describe what you need and get applications from local pros.</p>
              <router-link to="/jobs/create">
                <Button variant="default" class="rounded-lg">Post your first job</Button>
              </router-link>
            </template>
            <template v-else>
              <p class="font-semibold text-midnight">No results</p>
              <p class="text-sm text-slate-500 mt-1">Try a different search or adjust your filters.</p>
              <button
                v-if="activeFilterCount"
                type="button"
                class="mt-4 text-sm font-semibold text-amber hover:underline"
                @click="clearFilters"
              >
                Reset filters
              </button>
            </template>
          </div>

          <!-- Results list -->
          <div
            v-else
            class="transition-opacity duration-150"
            :class="loading ? 'opacity-60 pointer-events-none' : 'opacity-100'"
          >
            <div v-if="isJobTab" class="space-y-3">
              <JobCard
                v-for="job in currentJobs"
                :key="job.id"
                :job="job"
                :badge="statusBadge(job)"
                :show-apply="tab === 'jobs' && authStore.isProvider && job.status === 'OPEN'"
                :mine="tab === 'mine'"
              />
            </div>

            <div v-else class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <ProviderCard v-for="p in providers" :key="p.user_id" :provider="p" />
            </div>

            <PaginationBar
              v-if="totalCount > 0"
              class="mt-6"
              :current-page="page"
              :total-pages="totalPages"
              :total-count="totalCount"
              :page-size="pageSize"
              :loading="loading"
              @go-to-page="goToPage"
              @update-page-size="onPageSizeChange"
            />
          </div>
        </section>
      </div>
    </div>
  </AppLayout>
</template>

<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { jobAddressText, jobsService, type Job } from '@/services/jobs'
import { profilesService, type PublicProvider, type Tag } from '@/services/profiles'
import AppLayout from '@/components/AppLayout.vue'
import SectionLoader from '@/components/SectionLoader.vue'
import JobCard from '@/components/JobCard.vue'
import ProviderCard from '@/components/ProviderCard.vue'
import PaginationBar from '@/components/PaginationBar.vue'
import Button from '@/components/ui/Button.vue'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import AutocompleteInput, { type Suggestion } from '@/components/AutocompleteInput.vue'
import { searchPlaces } from '@/lib/geocode'

type JobsTab = 'jobs' | 'mine' | 'providers'
type JobListTab = Exclude<JobsTab, 'providers'>

/** Light overrides — Select defaults are dark (`text-white`), invisible on white triggers. */
const selectTriggerClass =
  'w-full h-10 rounded-lg border-slate-200 bg-white text-slate-900 hover:bg-slate-50 focus:ring-amber/20'
const selectContentClass = 'rounded-lg border border-slate-200 bg-white text-slate-900'
const selectItemClass =
  'focus:bg-slate-100 focus:text-slate-900 data-[highlighted]:bg-slate-100 data-[highlighted]:text-slate-900'
const filterLabelClass = 'text-xs font-semibold text-slate-500 mb-2'
const numberInputClass =
  'w-full h-10 px-3 rounded-lg border border-slate-200 text-sm text-midnight outline-none focus:border-slate-400'

const paymentOptions = [
  { value: '__all__', label: 'Any' },
  { value: 'HOURLY', label: 'Hourly' },
  { value: 'FIXED', label: 'Fixed' },
]

const STATUS_LABELS: Record<string, string> = {
  DRAFT: 'Draft',
  OPEN: 'Open',
  IN_PROGRESS: 'In progress',
  COMPLETED: 'Completed',
  CANCELLED: 'Cancelled',
}

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

function initialTab(): JobsTab {
  const t = route.query.tab
  if (t === 'providers') return 'providers'
  if (t === 'mine' && authStore.isClient) return 'mine'
  return 'jobs'
}

const tab = ref<JobsTab>(initialTab())
const query = ref(String(route.query.q || ''))
const location = ref(String(route.query.location || ''))
const skill = ref(String(route.query.skill || '__all__'))
const budgetMin = ref<number | undefined>(route.query.budget_min ? Number(route.query.budget_min) : undefined)
const budgetMax = ref<number | undefined>(route.query.budget_max ? Number(route.query.budget_max) : undefined)
const paymentSchedule = ref(String(route.query.payment_schedule || '__all__'))
const jobStatus = ref(String(route.query.status || '__all__'))
const rateMin = ref<number | undefined>(route.query.hourly_rate_min ? Number(route.query.hourly_rate_min) : undefined)
const rateMax = ref<number | undefined>(route.query.hourly_rate_max ? Number(route.query.hourly_rate_max) : undefined)
const verifiedOnly = ref(route.query.is_verified === 'true')
const ordering = ref(String(route.query.ordering || 'relevance'))
const page = ref(Number(route.query.page) || 1)
const pageSize = ref(Number(route.query.page_size) || 10)

const filtersOpen = ref(false)
const loading = ref(false)
const jobsByTab = ref<Record<JobListTab, Job[]>>({ jobs: [], mine: [] })
const jobTotals = ref<Record<JobListTab, number>>({ jobs: 0, mine: 0 })
const providers = ref<PublicProvider[]>([])
const providersTotal = ref(0)
const skillTags = ref<Tag[]>([])
const myJobsCount = ref<number | null>(null)

/** Ignore stale responses when filters/tabs change quickly. */
let fetchSeq = 0

const isJobTab = computed(() => tab.value !== 'providers')

const visibleTabs = computed(() => {
  const tabs: { id: JobsTab; label: string }[] = [{ id: 'jobs', label: 'All jobs' }]
  if (authStore.isClient) tabs.push({ id: 'mine', label: 'My jobs' })
  tabs.push({ id: 'providers', label: 'Providers' })
  return tabs
})

const subtitle = computed(() => {
  if (tab.value === 'mine') return 'Track and manage the jobs you have posted.'
  if (tab.value === 'providers') return 'Find verified local professionals for your project.'
  return 'Browse open work from clients near you.'
})

const searchPlaceholder = computed(() => {
  if (tab.value === 'providers') return 'Search providers by name or skill…'
  if (tab.value === 'mine') return 'Search your jobs…'
  return 'Search jobs by title, skill or description…'
})

const statusOptions = computed(() => {
  const opts = [{ value: '__all__', label: 'All' }]
  if (tab.value === 'mine') opts.push({ value: 'DRAFT', label: 'Draft' })
  for (const s of ['OPEN', 'IN_PROGRESS', 'COMPLETED', 'CANCELLED']) opts.push({ value: s, label: STATUS_LABELS[s] })
  return opts
})

const currentJobs = computed(() => (tab.value === 'providers' ? [] : jobsByTab.value[tab.value]))
const totalCount = computed(() => (tab.value === 'providers' ? providersTotal.value : jobTotals.value[tab.value]))
const totalPages = computed(() => Math.max(1, Math.ceil(totalCount.value / pageSize.value)))
const hasResults = computed(() => (tab.value === 'providers' ? providers.value.length > 0 : currentJobs.value.length > 0))

const resultsLabel = computed(() => {
  if (loading.value && !hasResults.value) return 'Loading…'
  if (loading.value) return 'Updating…'
  return `${totalCount.value.toLocaleString()} result${totalCount.value === 1 ? '' : 's'}`
})

const activeFilterCount = computed(() => {
  let n = 0
  if (skill.value !== '__all__') n++
  if (isJobTab.value) {
    if (budgetMin.value != null || budgetMax.value != null) n++
    if (paymentSchedule.value !== '__all__') n++
    if (jobStatus.value !== '__all__') n++
  } else {
    if (rateMin.value != null || rateMax.value != null) n++
    if (verifiedOnly.value) n++
  }
  return n
})

function statusBadge(job: Job): string | undefined {
  // On "My jobs" every status matters; on the public list only flag non-open jobs.
  if (tab.value === 'mine' || job.status !== 'OPEN') return STATUS_LABELS[job.status] ?? job.status
  return undefined
}

function validNum(n: number | undefined): n is number {
  return n != null && !Number.isNaN(n)
}

function syncUrl() {
  const q: Record<string, string> = {}
  if (tab.value !== 'jobs') q.tab = tab.value
  if (query.value.trim()) q.q = query.value.trim()
  if (location.value.trim()) q.location = location.value.trim()
  if (skill.value !== '__all__') q.skill = skill.value
  if (ordering.value !== 'relevance') q.ordering = ordering.value
  if (page.value > 1) q.page = String(page.value)
  if (pageSize.value !== 10) q.page_size = String(pageSize.value)
  if (isJobTab.value) {
    if (validNum(budgetMin.value)) q.budget_min = String(budgetMin.value)
    if (validNum(budgetMax.value)) q.budget_max = String(budgetMax.value)
    if (paymentSchedule.value !== '__all__') q.payment_schedule = paymentSchedule.value
    if (jobStatus.value !== '__all__') q.status = jobStatus.value
  } else {
    if (validNum(rateMin.value)) q.hourly_rate_min = String(rateMin.value)
    if (validNum(rateMax.value)) q.hourly_rate_max = String(rateMax.value)
    if (verifiedOnly.value) q.is_verified = 'true'
  }
  router.replace({ query: q })
}

async function fetchResults() {
  const seq = ++fetchSeq
  const requestedTab = tab.value
  loading.value = true
  syncUrl()
  try {
    if (requestedTab !== 'providers') {
      const res = await jobsService.list({
        my_jobs: requestedTab === 'mine' || undefined,
        q: query.value.trim() || undefined,
        location: location.value.trim() || undefined,
        skill: skill.value !== '__all__' ? skill.value : undefined,
        budget_min: validNum(budgetMin.value) ? budgetMin.value : undefined,
        budget_max: validNum(budgetMax.value) ? budgetMax.value : undefined,
        payment_schedule: paymentSchedule.value !== '__all__' ? paymentSchedule.value : undefined,
        status: jobStatus.value !== '__all__' ? jobStatus.value : undefined,
        ordering: ordering.value === 'relevance' && !query.value.trim() ? '-created_at' : ordering.value,
        page: page.value,
        page_size: pageSize.value,
      })
      if (seq !== fetchSeq) return
      const results = res.data.results || []
      jobsByTab.value[requestedTab] = results
      jobTotals.value[requestedTab] = res.data.count ?? results.length
    } else {
      const res = await profilesService.listPublicProviders({
        q: query.value.trim() || undefined,
        location: location.value.trim() || undefined,
        skill: skill.value !== '__all__' ? skill.value : undefined,
        hourly_rate_min: validNum(rateMin.value) ? rateMin.value : undefined,
        hourly_rate_max: validNum(rateMax.value) ? rateMax.value : undefined,
        is_verified: verifiedOnly.value || undefined,
        ordering: ordering.value === 'relevance' && !query.value.trim() ? '-rating' : ordering.value,
        page: page.value,
        page_size: pageSize.value,
      })
      if (seq !== fetchSeq) return
      const data = res.data
      if (Array.isArray(data)) {
        providers.value = data
        providersTotal.value = data.length
      } else {
        providers.value = data.results || []
        providersTotal.value = data.count ?? providers.value.length
      }
    }
  } catch (err) {
    if (seq !== fetchSeq) return
    console.error('Jobs search failed', err)
    if (requestedTab === 'providers') {
      providers.value = []
      providersTotal.value = 0
    } else {
      jobsByTab.value[requestedTab] = []
      jobTotals.value[requestedTab] = 0
    }
  } finally {
    if (seq === fetchSeq) loading.value = false
  }
}

/** Total number of jobs the client has posted, for the "My jobs" tab badge. */
async function fetchMyJobsCount() {
  if (!authStore.isClient) return
  try {
    const res = await jobsService.list({ my_jobs: true, page: 1, page_size: 1 })
    myJobsCount.value = res.data.count ?? null
  } catch {
    myJobsCount.value = null
  }
}

/* ---------- Skill filter (searchable) ---------- */
const skillText = ref('')

function skillName(id: string) {
  return skillTags.value.find((t) => t.id === id)?.name ?? ''
}

/** Show the selected skill's name in the box (also reverts half-typed text). */
function syncSkillText() {
  skillText.value = skill.value === '__all__' ? '' : skillName(skill.value)
}

function setSkill(id: string) {
  skill.value = id
  syncSkillText()
}

const skillSuggestions = computed((): Suggestion[] => {
  const typed = skillText.value.trim().toLowerCase()
  // Box still shows the current pick → list everything so the user can switch.
  const filtering = typed && typed !== skillName(skill.value).toLowerCase()
  const tags = filtering ? skillTags.value.filter((t) => t.name.toLowerCase().includes(typed)) : skillTags.value
  const list: Suggestion[] = tags.map((t) => ({ id: t.id, label: t.name, selected: t.id === skill.value }))
  if (!filtering) list.unshift({ id: '__all__', label: 'All skills', selected: skill.value === '__all__' })
  return list
})

watch(skill, syncSkillText)

/* ---------- Keyword autocomplete ---------- */
const keywordRemote = ref<Suggestion[]>([])
const keywordLoading = ref(false)
let keywordTimer: ReturnType<typeof setTimeout> | undefined
let keywordSeq = 0

const keywordSuggestions = computed((): Suggestion[] => {
  const q = query.value.trim()
  if (q.length < 2) return []
  const lower = q.toLowerCase()
  const skills: Suggestion[] = skillTags.value
    .filter((t) => t.name.toLowerCase().includes(lower))
    .slice(0, 4)
    .map((t) => ({ id: `skill:${t.id}`, label: t.name, sublabel: 'Filter by skill', icon: 'construction', group: 'Skills', data: t.id }))
  return [
    { id: 'search', label: `Search for "${q}"`, icon: 'search' },
    ...skills,
    ...keywordRemote.value,
  ]
})

function onKeywordInput() {
  clearTimeout(keywordTimer)
  const q = query.value.trim()
  if (q.length < 2) {
    keywordSeq++
    keywordRemote.value = []
    keywordLoading.value = false
    return
  }
  keywordTimer = setTimeout(() => void fetchKeywordSuggestions(q), 250)
}

async function fetchKeywordSuggestions(q: string) {
  const seq = ++keywordSeq
  const forTab = tab.value
  keywordLoading.value = true
  try {
    let items: Suggestion[]
    if (forTab === 'providers') {
      const res = await profilesService.listPublicProviders({ q, page_size: 5 })
      const list = Array.isArray(res.data) ? res.data : res.data.results || []
      items = list.slice(0, 5).map((p) => ({
        id: `provider:${p.user_id}`,
        label: p.full_name || 'Provider',
        sublabel: [p.headline_skills?.[0]?.name, p.location].filter(Boolean).join(' · ') || undefined,
        icon: 'person',
        group: 'Providers',
        data: p.user_id,
      }))
    } else {
      const res = await jobsService.list({ q, page_size: 5, my_jobs: forTab === 'mine' || undefined })
      items = (res.data.results || []).slice(0, 5).map((j) => ({
        id: `job:${j.id}`,
        label: j.title,
        sublabel: jobAddressText(j) || undefined,
        icon: 'work',
        group: forTab === 'mine' ? 'Your jobs' : 'Jobs',
        data: j.id,
      }))
    }
    if (seq === keywordSeq && forTab === tab.value) keywordRemote.value = items
  } catch {
    if (seq === keywordSeq) keywordRemote.value = []
  } finally {
    if (seq === keywordSeq) keywordLoading.value = false
  }
}

function onKeywordSelect(s: Suggestion) {
  if (s.id === 'search') {
    runSearch()
  } else if (s.id.startsWith('skill:')) {
    query.value = ''
    setSkill(String(s.data))
  } else if (s.id.startsWith('job:')) {
    void router.push(`/jobs/${s.data}`)
  } else if (s.id.startsWith('provider:')) {
    void router.push(`/providers/${s.data}`)
  }
}

/* ---------- Location autocomplete ---------- */
const locationSuggestions = ref<Suggestion[]>([])
const locationLoading = ref(false)
let locationTimer: ReturnType<typeof setTimeout> | undefined
let locationAbort: AbortController | null = null

function onLocationInput() {
  clearTimeout(locationTimer)
  locationAbort?.abort()
  const q = location.value.trim()
  if (q.length < 2) {
    locationSuggestions.value = []
    locationLoading.value = false
    return
  }
  locationTimer = setTimeout(() => void fetchLocationSuggestions(q), 300)
}

async function fetchLocationSuggestions(q: string) {
  locationAbort = new AbortController()
  locationLoading.value = true
  try {
    const hits = await searchPlaces(q, undefined, locationAbort.signal)
    const seen = new Set<string>()
    locationSuggestions.value = hits
      .map((h, i) => {
        const [name, ...rest] = h.label.split(', ')
        return { id: `${i}:${h.label}`, label: name, sublabel: rest.join(', ') || undefined, icon: 'location_on', data: name }
      })
      .filter((s) => (seen.has(s.label + s.sublabel) ? false : (seen.add(s.label + s.sublabel), true)))
    locationLoading.value = false
  } catch (err) {
    if (err instanceof DOMException && err.name === 'AbortError') return
    locationSuggestions.value = []
    locationLoading.value = false
  }
}

function onLocationSelect(s: Suggestion) {
  // Jobs/providers are matched on address text, so search by the place name itself.
  location.value = String(s.data)
  locationSuggestions.value = []
  runSearch()
}

// Suggestions are tab-specific.
watch(tab, () => {
  keywordRemote.value = []
  if (query.value.trim().length >= 2) onKeywordInput()
})

onUnmounted(() => {
  clearTimeout(keywordTimer)
  clearTimeout(locationTimer)
  locationAbort?.abort()
})

function applyFilters() {
  page.value = 1
  scheduleFetch()
}

function runSearch() {
  page.value = 1
  void fetchResults()
}

/** Coalesce rapid filter updates (e.g. clearFilters touching several refs) into one request. */
let fetchScheduled = false
function scheduleFetch() {
  if (fetchScheduled) return
  fetchScheduled = true
  queueMicrotask(() => {
    fetchScheduled = false
    void fetchResults()
  })
}

const jobOrderings = new Set(['-created_at', '-budget_max'])
const providerOrderings = new Set(['-rating', 'hourly_rate', '-hourly_rate'])

let suppressWatch = false

function setTab(next: JobsTab) {
  if (tab.value === next) return
  const prev = tab.value
  tab.value = next
  page.value = 1
  suppressWatch = true
  if ((next === 'providers' && jobOrderings.has(ordering.value)) || (next !== 'providers' && providerOrderings.has(ordering.value))) {
    ordering.value = 'relevance'
  }
  // Drafts only exist under "My jobs"; status doesn't apply to providers.
  if (next !== 'mine' && jobStatus.value === 'DRAFT') jobStatus.value = '__all__'
  if (prev === 'mine' || next === 'mine') jobStatus.value = '__all__'
  suppressWatch = false
  scheduleFetch()
}

function clearFilters() {
  suppressWatch = true
  skill.value = '__all__'
  budgetMin.value = undefined
  budgetMax.value = undefined
  paymentSchedule.value = '__all__'
  jobStatus.value = '__all__'
  rateMin.value = undefined
  rateMax.value = undefined
  verifiedOnly.value = false
  suppressWatch = false
  applyFilters()
}

function goToPage(p: number) {
  page.value = p
  void fetchResults()
}

function onPageSizeChange(size: number) {
  pageSize.value = size
  page.value = 1
  void fetchResults()
}

watch([skill, paymentSchedule, jobStatus, ordering, verifiedOnly], () => {
  if (suppressWatch) return
  applyFilters()
})

// If the user logs out (or isn't a client), leave the "My jobs" tab.
watch(
  () => authStore.isClient,
  (isClient) => {
    if (!isClient && tab.value === 'mine') setTab('jobs')
    if (isClient && myJobsCount.value == null) void fetchMyJobsCount()
  },
)

onMounted(async () => {
  void fetchMyJobsCount()
  try {
    skillTags.value = await profilesService.listAllTags({ category: 'SKILL', page_size: 50 })
  } catch {
    skillTags.value = []
  }
  syncSkillText()
  await fetchResults()
})
</script>
