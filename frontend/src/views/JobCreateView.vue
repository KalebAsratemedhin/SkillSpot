<template>
  <AppLayout>
    <div class="mx-auto w-full max-w-[1200px] px-4 md:px-6 lg:px-10 py-6 md:py-10">
      <!-- Header -->
      <div class="mb-6 md:mb-8">
        <router-link
          :to="isEdit && editJobId ? `/jobs/${editJobId}` : { name: 'jobs', query: { tab: 'mine' } }"
          class="inline-flex items-center gap-1 text-sm font-medium text-slate-500 hover:text-midnight no-underline"
        >
          <span class="material-symbols-outlined text-[18px]">arrow_back</span>
          {{ isEdit ? 'Back to job' : 'My jobs' }}
        </router-link>
        <h1 class="mt-2 text-2xl md:text-3xl font-bold tracking-tight text-midnight">
          {{ isEdit ? 'Edit job' : 'Post a job' }}
        </h1>
        <p class="mt-1 text-sm text-slate-500">
          {{ isEdit ? 'Changes show up for providers right away.' : 'Tell local pros what you need. It takes about two minutes.' }}
        </p>
      </div>

      <div v-if="pageLoading" class="grid gap-6 lg:grid-cols-[minmax(0,1fr)_340px]">
        <div class="rounded-2xl border border-slate-200 bg-white px-6"><SectionLoader :lines="10" /></div>
        <div class="hidden lg:block rounded-2xl border border-slate-200 bg-white px-6"><SectionLoader :lines="5" /></div>
      </div>

      <form
        v-else
        class="grid items-start gap-6 lg:grid-cols-[minmax(0,1fr)_340px] lg:gap-8"
        novalidate
        @submit.prevent="handleSubmit"
      >
        <div class="min-w-0 space-y-5">
          <!-- 1. The job -->
          <section :class="sectionClass">
            <header :class="sectionHeaderClass">
              <span :class="stepClass">1</span>
              <div>
                <h2 class="font-semibold text-midnight">The job</h2>
                <p class="text-xs text-slate-500">A clear title and details get better applications.</p>
              </div>
            </header>
            <div class="space-y-5 p-5 md:p-6">
              <div>
                <label for="job-title" :class="labelClass">Title</label>
                <input
                  id="job-title"
                  v-model="form.title"
                  :class="[fieldClass, errors.title ? fieldErrorClass : '']"
                  maxlength="120"
                  placeholder="e.g. Rewire kitchen and add two outlets"
                />
                <p v-if="errors.title" :class="errorClass">{{ errors.title }}</p>
              </div>
              <div>
                <div class="flex items-baseline justify-between">
                  <label for="job-description" :class="labelClass">Description</label>
                  <span class="text-[11px] tabular-nums text-slate-400">{{ form.description.length }} / 5000</span>
                </div>
                <textarea
                  id="job-description"
                  v-model="form.description"
                  rows="7"
                  maxlength="5000"
                  :class="[fieldClass, 'h-auto min-h-[10rem] py-3 leading-relaxed resize-y', errors.description ? fieldErrorClass : '']"
                  placeholder="What needs doing, how big the job is, any materials or access details, and when you'd like it done."
                />
                <p v-if="errors.description" :class="errorClass">{{ errors.description }}</p>
              </div>
            </div>
          </section>

          <!-- 2. Skills -->
          <section :class="sectionClass">
            <header :class="sectionHeaderClass">
              <span :class="stepClass">2</span>
              <div>
                <h2 class="font-semibold text-midnight">Skills needed</h2>
                <p class="text-xs text-slate-500">Providers with these skills will see your job first.</p>
              </div>
            </header>
            <div class="p-5 md:p-6">
              <AutocompleteInput
                v-model="skillText"
                class="h-11"
                :input-wrapper-class="`${fieldWrapperClass} px-3.5`"
                icon="add"
                placeholder="Add a skill, e.g. Plumbing"
                open-on-focus
                :suggestions="skillSuggestions"
                :loading="skillsLoading"
                list-class="max-h-64"
                @select="onSkillSelect"
              />
              <p v-if="skillsLoadError" :class="errorClass">
                {{ skillsLoadError }}
                <button type="button" class="ml-1 font-semibold underline" @click="loadSkills">Retry</button>
              </p>
              <div v-if="selectedSkills.length" class="mt-3 flex flex-wrap gap-2">
                <span
                  v-for="tag in selectedSkills"
                  :key="tag.id"
                  class="inline-flex items-center gap-1 rounded-lg bg-midnight py-1 pl-3 pr-1 text-sm font-medium text-white"
                >
                  {{ tag.name }}
                  <button
                    type="button"
                    class="flex size-6 items-center justify-center rounded-md text-white/60 hover:bg-white/10 hover:text-white"
                    :aria-label="`Remove ${tag.name}`"
                    @click="toggleSkill(tag.id)"
                  >
                    <span class="material-symbols-outlined text-[16px]">close</span>
                  </button>
                </span>
              </div>
              <div v-else-if="popularSkills.length" class="mt-3 flex flex-wrap items-center gap-1.5">
                <span class="mr-1 text-xs text-slate-500">Suggested:</span>
                <button
                  v-for="tag in popularSkills"
                  :key="tag.id"
                  type="button"
                  class="rounded-lg border border-slate-200 px-2.5 py-1 text-xs font-medium text-slate-600 hover:border-slate-300 hover:bg-slate-50"
                  @click="toggleSkill(tag.id)"
                >
                  + {{ tag.name }}
                </button>
              </div>
            </div>
          </section>

          <!-- 3. Location -->
          <section :class="sectionClass">
            <header :class="sectionHeaderClass">
              <span :class="stepClass">3</span>
              <div>
                <h2 class="font-semibold text-midnight">Location</h2>
                <p class="text-xs text-slate-500">Only providers you hire see more than the area.</p>
              </div>
            </header>
            <div class="space-y-3 p-5 md:p-6">
              <div>
                <div class="flex items-baseline justify-between">
                  <label :class="labelClass">Address</label>
                  <button
                    type="button"
                    class="inline-flex items-center gap-1 text-xs font-semibold text-slate-600 hover:text-midnight disabled:opacity-50"
                    :disabled="locating"
                    @click="useMyLocation"
                  >
                    <span class="material-symbols-outlined text-[16px]" :class="locating ? 'animate-pulse' : ''">my_location</span>
                    {{ locating ? 'Locating…' : 'Use my location' }}
                  </button>
                </div>
                <AutocompleteInput
                  v-model="form.address"
                  class="h-11"
                  :input-wrapper-class="`${fieldWrapperClass} px-3.5 ${errors.address ? fieldErrorClass : ''}`"
                  icon="location_on"
                  placeholder="Street, neighborhood or landmark"
                  clearable
                  :suggestions="addressSuggestions"
                  :loading="addressLoading"
                  @update:model-value="onAddressInput"
                  @select="onAddressSelect"
                  @clear="onAddressClear"
                />
                <p v-if="errors.address" :class="errorClass">{{ errors.address }}</p>
                <p v-else-if="placeSearchError" :class="errorClass">{{ placeSearchError }}</p>
              </div>

              <div class="relative h-64 md:h-72 overflow-hidden rounded-xl border border-slate-200">
                <LocationMap
                  :lat="form.latitude"
                  :lng="form.longitude"
                  :pinned="hasPin"
                  :interactive="true"
                  :zoom="hasPin ? 16 : 11"
                  @pick="onMapPick"
                />
              </div>
              <p class="flex items-center gap-1.5 text-xs text-slate-500">
                <span class="material-symbols-outlined text-[16px]" :class="hasPin ? 'text-emerald-600' : 'text-slate-400'">
                  {{ hasPin ? 'check_circle' : 'touch_app' }}
                </span>
                <template v-if="resolvingAddress">Finding the address…</template>
                <template v-else-if="hasPin">
                  Pinned on the map. Click elsewhere to move it.
                  <button type="button" class="font-semibold text-slate-600 hover:text-midnight" @click="clearMapPin">Remove pin</button>
                </template>
                <template v-else>Pick a suggestion or click the map to pin the spot (optional).</template>
              </p>
            </div>
          </section>

          <!-- 4. Budget -->
          <section :class="sectionClass">
            <header :class="sectionHeaderClass">
              <span :class="stepClass">4</span>
              <div>
                <h2 class="font-semibold text-midnight">Budget</h2>
                <p class="text-xs text-slate-500">You can still agree on a different amount in the contract.</p>
              </div>
            </header>
            <div class="grid gap-5 p-5 md:p-6 sm:grid-cols-2">
              <div>
                <span :class="labelClass">How you'll pay</span>
                <div class="grid grid-cols-2 gap-2">
                  <button
                    v-for="opt in paymentOptions"
                    :key="opt.value"
                    type="button"
                    class="rounded-xl border px-3 py-2.5 text-left transition-colors"
                    :class="form.budget_type === opt.value
                      ? 'border-midnight bg-midnight text-white'
                      : 'border-slate-200 bg-white text-midnight hover:border-slate-300'"
                    :aria-pressed="form.budget_type === opt.value"
                    @click="form.budget_type = opt.value"
                  >
                    <span class="block text-sm font-semibold">{{ opt.label }}</span>
                    <span class="block text-[11px]" :class="form.budget_type === opt.value ? 'text-white/60' : 'text-slate-500'">{{ opt.hint }}</span>
                  </button>
                </div>
              </div>
              <div>
                <label for="job-amount" :class="labelClass">
                  {{ form.budget_type === 'hourly' ? 'Hourly rate' : 'Total price' }}
                </label>
                <div
                  :class="[fieldWrapperClass, 'flex h-[3.25rem] items-center px-3.5', amountError ? fieldErrorClass : '']"
                >
                  <span class="text-slate-400">$</span>
                  <input
                    id="job-amount"
                    :value="form.budget_type === 'hourly' ? form.rate_hourly : form.price_fixed"
                    type="number"
                    inputmode="decimal"
                    step="0.01"
                    min="0"
                    class="w-full min-w-0 bg-transparent px-1.5 text-lg font-semibold tabular-nums text-midnight outline-none placeholder:font-normal placeholder:text-slate-300 [appearance:textfield] [&::-webkit-inner-spin-button]:appearance-none [&::-webkit-outer-spin-button]:appearance-none"
                    :placeholder="form.budget_type === 'hourly' ? '45' : '500'"
                    @input="onAmountInput"
                  />
                  <span v-if="form.budget_type === 'hourly'" class="shrink-0 text-sm text-slate-400">/ hour</span>
                </div>
                <p v-if="amountError" :class="errorClass">{{ amountError }}</p>
              </div>
            </div>
          </section>

          <p v-if="formError" class="rounded-xl bg-rose-50 px-4 py-3 text-sm text-rose-700">{{ formError }}</p>

          <!-- Actions (mobile/tablet; desktop uses the sidebar) -->
          <div class="flex gap-3 lg:hidden">
            <Button type="button" variant="outline" size="lg" class="flex-1" @click="cancel">Cancel</Button>
            <Button type="submit" :loading="jobsStore.loading" size="lg" class="flex-[2]">
              {{ isEdit ? 'Save changes' : 'Post job' }}
            </Button>
          </div>
        </div>

        <!-- Sidebar: live preview + checklist -->
        <aside class="space-y-4 lg:sticky lg:top-24">
          <div>
            <p class="mb-2 text-xs font-semibold text-slate-500">Preview</p>
            <JobCard :job="previewJob" class="pointer-events-none" />
          </div>

          <div class="rounded-2xl border border-slate-200 bg-white p-5">
            <div class="mb-3 flex items-center justify-between">
              <p class="text-sm font-semibold text-midnight">Ready to post</p>
              <span class="text-xs tabular-nums text-slate-500">{{ doneCount }}/{{ checklist.length }}</span>
            </div>
            <ul class="space-y-2">
              <li v-for="item in checklist" :key="item.label" class="flex items-center gap-2 text-sm">
                <span
                  class="material-symbols-outlined text-[18px]"
                  :class="item.done ? 'icon-fill text-emerald-600' : 'text-slate-300'"
                >{{ item.done ? 'check_circle' : 'radio_button_unchecked' }}</span>
                <span :class="item.done ? 'text-slate-700' : 'text-slate-500'">{{ item.label }}</span>
                <span v-if="item.optional" class="text-[11px] text-slate-400">optional</span>
              </li>
            </ul>
            <div class="mt-5 hidden space-y-2 lg:block">
              <Button type="submit" :loading="jobsStore.loading" size="lg" class="w-full">
                {{ isEdit ? 'Save changes' : 'Post job' }}
              </Button>
              <Button type="button" variant="ghost" size="lg" class="w-full text-slate-600" @click="cancel">Cancel</Button>
            </div>
          </div>
        </aside>
      </form>
    </div>
  </AppLayout>
</template>

<script setup lang="ts">
import { reactive, ref, computed, onMounted, onBeforeUnmount, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useJobsStore } from '@/stores/jobs'
import { useProfilesStore } from '@/stores/profiles'
import { useAuthStore } from '@/stores/auth'
import { jobCreateSchema } from '@/lib/validations/job'
import { searchPlaces, reversePlace, type GeoHit } from '@/lib/geocode'
import { jobAddressText, jobCoordinates, jobsService, roundJobCoord, type Job } from '@/services/jobs'
import { toast } from 'vue-sonner'
import AppLayout from '@/components/AppLayout.vue'
import SectionLoader from '@/components/SectionLoader.vue'
import LocationMap from '@/components/LocationMap.vue'
import JobCard from '@/components/JobCard.vue'
import AutocompleteInput, { type Suggestion } from '@/components/AutocompleteInput.vue'
import Button from '@/components/ui/Button.vue'

const sectionClass = 'rounded-2xl border border-slate-200 bg-white'
const sectionHeaderClass = 'flex items-center gap-3 border-b border-slate-100 px-5 py-4 md:px-6'
const stepClass =
  'flex size-7 shrink-0 items-center justify-center rounded-full bg-slate-100 text-xs font-bold text-midnight'
const labelClass = 'mb-1.5 block text-sm font-medium text-slate-700'
const fieldWrapperClass =
  'rounded-xl border border-slate-200 bg-white transition-colors focus-within:border-midnight focus-within:ring-2 focus-within:ring-midnight/10'
const fieldClass = `${fieldWrapperClass} block h-11 w-full px-3.5 text-sm text-midnight outline-none placeholder:text-slate-400 focus:border-midnight focus:ring-2 focus:ring-midnight/10`
const fieldErrorClass = '!border-rose-400'
const errorClass = 'mt-1.5 text-xs text-rose-600'

const paymentOptions = [
  { value: 'hourly' as const, label: 'Hourly', hint: 'Pay for time worked' },
  { value: 'fixed' as const, label: 'Fixed price', hint: 'One price for the job' },
]

const route = useRoute()
const router = useRouter()
const jobsStore = useJobsStore()
const profilesStore = useProfilesStore()
const authStore = useAuthStore()

const editJobId = computed(() => {
  if (route.name !== 'job-edit') return null
  const id = route.params.id
  return typeof id === 'string' ? id : Array.isArray(id) ? id[0] ?? null : null
})
const isEdit = computed(() => !!editJobId.value)
const pageLoading = ref(false)
/** When editing, if the user clears the pin we must send location: null. */
const pinCleared = ref(false)

const form = reactive({
  title: '',
  description: '',
  address: '',
  budget_type: 'hourly' as 'hourly' | 'fixed',
  rate_hourly: '',
  price_fixed: '',
  skill_ids: [] as string[],
  latitude: null as number | null,
  longitude: null as number | null,
})

const errors = reactive({
  title: '',
  description: '',
  address: '',
  budget_type: '',
  budget_min: '',
  budget_max: '',
  rate_hourly: '',
  price_fixed: '',
  latitude: '',
})

const formError = ref('')
const skillTags = ref<{ id: string; name: string }[]>([])
const skillsLoadError = ref<string | null>(null)
const skillsLoading = ref(true)

const placeHits = ref<GeoHit[]>([])
const addressLoading = ref(false)
const resolvingAddress = ref(false)
const locating = ref(false)
const placeSearchError = ref('')
/** Address text the current pin belongs to; typing something else drops the stale pin. */
let pinnedAddress = ''
let searchTimer: ReturnType<typeof setTimeout> | null = null
let searchAbort: AbortController | null = null
let reverseAbort: AbortController | null = null

function clearFieldError(...keys: (keyof typeof errors)[]) {
  keys.forEach((key) => {
    errors[key] = ''
  })
  formError.value = ''
}

watch(() => form.title, () => clearFieldError('title'))
watch(() => form.description, () => clearFieldError('description'))
watch(() => form.address, () => clearFieldError('address'))
watch(() => form.budget_type, () => clearFieldError('budget_type'))
watch(() => form.rate_hourly, () => clearFieldError('rate_hourly', 'budget_min'))
watch(() => form.price_fixed, () => clearFieldError('price_fixed', 'budget_max'))

const hasPin = computed(() => form.latitude != null && form.longitude != null)

const addressSuggestions = computed((): Suggestion[] =>
  placeHits.value.map((hit, i) => {
    const [first, ...rest] = hit.label.split(', ')
    return {
      id: `${hit.lat},${hit.lng},${i}`,
      label: first,
      sublabel: rest.join(', ') || undefined,
      icon: 'location_on',
      data: hit,
    }
  }),
)

function onAddressInput(value: string) {
  placeSearchError.value = ''
  if (hasPin.value && value.trim() !== pinnedAddress) {
    // The pin no longer describes what's typed.
    form.latitude = null
    form.longitude = null
    if (isEdit.value) pinCleared.value = true
  }
  if (searchTimer) clearTimeout(searchTimer)
  const trimmed = value.trim()
  if (trimmed.length < 3) {
    placeHits.value = []
    addressLoading.value = false
    searchAbort?.abort()
    return
  }
  addressLoading.value = true
  searchTimer = setTimeout(() => {
    void runPlaceSearch(trimmed)
  }, 300)
}

function onAddressSelect(s: Suggestion) {
  selectPlace(s.data as GeoHit)
}

function onAddressClear() {
  placeHits.value = []
  clearMapPin()
}

function setPin(lat: number, lng: number, address: string) {
  form.latitude = roundJobCoord(lat)
  form.longitude = roundJobCoord(lng)
  form.address = address
  pinnedAddress = address.trim()
  pinCleared.value = false
  clearFieldError('address', 'latitude')
}

async function useMyLocation() {
  if (!('geolocation' in navigator)) {
    toast.error('Your browser cannot share its location.')
    return
  }
  locating.value = true
  navigator.geolocation.getCurrentPosition(
    async (pos) => {
      try {
        await onMapPick(pos.coords.latitude, pos.coords.longitude)
      } finally {
        locating.value = false
      }
    },
    () => {
      locating.value = false
      toast.error('Could not get your location. Type the address instead.')
    },
    { enableHighAccuracy: true, timeout: 10000 },
  )
}

// ---- Skills ----
const skillText = ref('')
const selectedSkills = computed(() =>
  form.skill_ids
    .map((id) => skillTags.value.find((t) => t.id === id))
    .filter((t): t is { id: string; name: string } => !!t),
)
const skillSuggestions = computed((): Suggestion[] => {
  const q = skillText.value.trim().toLowerCase()
  return skillTags.value
    .filter((t) => !form.skill_ids.includes(t.id) && (!q || t.name.toLowerCase().includes(q)))
    .slice(0, 40)
    .map((t) => ({ id: t.id, label: t.name }))
})
const popularSkills = computed(() => skillTags.value.slice(0, 6))

function onSkillSelect(s: Suggestion) {
  if (!form.skill_ids.includes(s.id)) form.skill_ids.push(s.id)
  skillText.value = ''
}

// ---- Budget ----
const amountError = computed(() =>
  form.budget_type === 'hourly'
    ? errors.rate_hourly || errors.budget_min
    : errors.price_fixed || errors.budget_max,
)

function onAmountInput(e: Event) {
  const v = (e.target as HTMLInputElement).value
  if (form.budget_type === 'hourly') form.rate_hourly = v
  else form.price_fixed = v
}

// ---- Preview + checklist ----
const previewJob = computed((): Job => {
  const amount = Number(form.budget_type === 'hourly' ? form.rate_hourly : form.price_fixed) || 0
  const profile = profilesStore.profile
  return {
    id: editJobId.value || 'preview',
    title: form.title.trim() || 'Your job title',
    description: form.description.trim() || 'Your description will appear here.',
    address: form.address.trim().split(', ').slice(0, 2).join(', '),
    budget_min: amount,
    budget_max: amount,
    payment_schedule: form.budget_type === 'hourly' ? 'HOURLY' : 'FIXED',
    status: 'OPEN',
    client: String(authStore.user?.id ?? ''),
    client_name: profile?.full_name || 'You',
    client_profile: profile
      ? {
          id: String(authStore.user?.id ?? ''),
          full_name: profile.full_name || 'You',
          email: '',
          avatar: profile.avatar ?? null,
          location: '',
          member_since: '',
        }
      : null,
    required_skills: selectedSkills.value,
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString(),
  }
})

const checklist = computed(() => [
  { label: 'Title', done: !!form.title.trim() },
  { label: 'Description', done: form.description.trim().length >= 20 },
  { label: 'Address', done: !!form.address.trim() },
  { label: 'Budget', done: Number(form.budget_type === 'hourly' ? form.rate_hourly : form.price_fixed) > 0 },
  { label: 'Skills', done: form.skill_ids.length > 0, optional: true },
  { label: 'Map pin', done: hasPin.value, optional: true },
])
const doneCount = computed(() => checklist.value.filter((c) => c.done).length)

function cancel() {
  if (isEdit.value && editJobId.value) router.push(`/jobs/${editJobId.value}`)
  else router.push({ name: 'jobs', query: { tab: 'mine' } })
}

async function runPlaceSearch(q: string) {
  searchAbort?.abort()
  searchAbort = new AbortController()
  try {
    const bias =
      form.latitude != null && form.longitude != null
        ? { lat: form.latitude, lng: form.longitude }
        : undefined
    placeHits.value = await searchPlaces(q, bias, searchAbort.signal)
    addressLoading.value = false
  } catch (err: unknown) {
    if (err instanceof DOMException && err.name === 'AbortError') return
    placeHits.value = []
    addressLoading.value = false
    placeSearchError.value = 'Address suggestions are unavailable right now. You can still type it in.'
  }
}

function selectPlace(hit: GeoHit) {
  setPin(hit.lat, hit.lng, hit.label)
  placeHits.value = []
}

function clearMapPin() {
  form.latitude = null
  form.longitude = null
  pinnedAddress = ''
  pinCleared.value = true
  clearFieldError('latitude')
}

function clearErrors() {
  Object.keys(errors).forEach((key) => {
    errors[key as keyof typeof errors] = ''
  })
  formError.value = ''
}

function applyFieldErrors(source: Record<string, unknown>) {
  const fieldMap: Record<string, keyof typeof errors> = {
    title: 'title',
    description: 'description',
    address: 'address',
    location: 'latitude',
    budget_type: 'budget_type',
    budget_min: 'budget_min',
    budget_max: 'budget_max',
    rate_hourly: 'rate_hourly',
    price_fixed: 'price_fixed',
    latitude: 'latitude',
    longitude: 'latitude',
    payment_schedule: 'budget_type',
  }
  Object.entries(source).forEach(([key, val]) => {
    const target = fieldMap[key]
    if (!target) return
    if (val && typeof val === 'object' && !Array.isArray(val)) {
      const nested = val as Record<string, unknown>
      const msg =
        nested.latitude ?? nested.longitude ?? nested.non_field_errors ?? nested[Object.keys(nested)[0] ?? '']
      errors[target] = Array.isArray(msg) ? String(msg[0] ?? '') : String(msg ?? '')
      return
    }
    errors[target] = Array.isArray(val) ? String(val[0] ?? '') : String(val ?? '')
  })
}

function populateFromJob(job: Job) {
  form.title = job.title || ''
  form.description = job.description || ''
  form.address = jobAddressText(job)
  const hourly = job.payment_schedule === 'HOURLY' || job.budget_type === 'hourly'
  form.budget_type = hourly ? 'hourly' : 'fixed'
  const amount = job.budget_max ?? job.budget_min
  if (hourly) {
    form.rate_hourly = amount != null ? String(amount) : ''
    form.price_fixed = ''
  } else {
    form.price_fixed = amount != null ? String(amount) : ''
    form.rate_hourly = ''
  }
  form.skill_ids = (job.required_skills ?? []).map((s) => s.id)
  const coords = jobCoordinates(job)
  if (coords) {
    form.latitude = roundJobCoord(coords.lat)
    form.longitude = roundJobCoord(coords.lng)
    pinnedAddress = form.address.trim()
  } else {
    form.latitude = null
    form.longitude = null
  }
  pinCleared.value = false
}

async function loadSkills() {
  skillsLoadError.value = null
  skillsLoading.value = true
  try {
    await profilesStore.fetchTags({ category: 'SKILL' })
    const data = profilesStore.tags ?? []
    skillTags.value = Array.isArray(data) ? data.map((t: { id: string; name: string }) => ({ id: t.id, name: t.name })) : []
  } catch (_err: any) {
    skillsLoadError.value = _err.response?.data?.detail || 'Could not load skills.'
    skillTags.value = []
  } finally {
    skillsLoading.value = false
  }
}

async function loadEditJob() {
  const id = editJobId.value
  if (!id) return
  pageLoading.value = true
  try {
    const { data: job } = await jobsService.get(id)
    const userId = authStore.user?.id
    if (!userId || job.client !== userId) {
      toast.error('You can only edit your own jobs.')
      await router.replace(`/jobs/${id}`)
      return
    }
    populateFromJob(job)
  } catch {
    toast.error('Could not load job for editing.')
    await router.replace({ name: 'jobs', query: { tab: 'mine' } })
  } finally {
    pageLoading.value = false
  }
}

onMounted(() => {
  void loadSkills()
  if (isEdit.value) void loadEditJob()
})

onBeforeUnmount(() => {
  if (searchTimer) clearTimeout(searchTimer)
  searchAbort?.abort()
  reverseAbort?.abort()
})

function toggleSkill(id: string) {
  const i = form.skill_ids.indexOf(id)
  if (i >= 0) form.skill_ids.splice(i, 1)
  else form.skill_ids.push(id)
}

/** Map click / my location: drop the pin and fill the address with what's there. */
async function onMapPick(lat: number, lng: number) {
  form.latitude = roundJobCoord(lat)
  form.longitude = roundJobCoord(lng)
  pinCleared.value = false
  clearFieldError('latitude')

  reverseAbort?.abort()
  reverseAbort = new AbortController()
  resolvingAddress.value = true
  try {
    const label = await reversePlace(lat, lng, reverseAbort.signal)
    // Never write raw coordinates into the address.
    if (label && label !== 'Unknown place' && !/^-?\d+\.\d+, -?\d+\.\d+$/.test(label)) {
      setPin(lat, lng, label)
    } else {
      pinnedAddress = form.address.trim()
      if (!form.address.trim()) {
        errors.address = "We couldn't name this spot. Type the address so providers know where it is."
      }
    }
  } catch (err: unknown) {
    if (err instanceof DOMException && err.name === 'AbortError') return
    pinnedAddress = form.address.trim()
  } finally {
    if (!reverseAbort?.signal.aborted) resolvingAddress.value = false
  }
}

function getBudgetPayload(): { budget_min?: number; budget_max?: number } {
  if (form.budget_type === 'hourly') {
    const v = form.rate_hourly ? parseFloat(String(form.rate_hourly).trim()) : NaN
    if (!Number.isNaN(v) && v >= 0) return { budget_min: v, budget_max: v }
    return {}
  }
  const v = form.price_fixed ? parseFloat(String(form.price_fixed).trim()) : NaN
  if (!Number.isNaN(v) && v >= 0) return { budget_min: v, budget_max: v }
  return {}
}

function buildPayload(parsed: {
  title: string
  description: string
  address: string
  budget_type: 'hourly' | 'fixed'
  skill_ids: string[]
  latitude?: number | null
  longitude?: number | null
}): Record<string, unknown> {
  const budget = getBudgetPayload()
  const payload: Record<string, unknown> = {
    title: parsed.title,
    description: parsed.description,
    address: parsed.address.trim(),
    payment_schedule: parsed.budget_type === 'hourly' ? 'HOURLY' : 'FIXED',
    skill_ids: parsed.skill_ids,
    ...budget,
  }
  if (
    parsed.latitude != null &&
    parsed.longitude != null &&
    Number.isFinite(parsed.latitude) &&
    Number.isFinite(parsed.longitude)
  ) {
    payload.location = {
      latitude: roundJobCoord(parsed.latitude),
      longitude: roundJobCoord(parsed.longitude),
    }
  } else if (isEdit.value && pinCleared.value) {
    payload.location = null
  }
  return payload
}

async function handleSubmit() {
  clearErrors()

  const parsed = jobCreateSchema.safeParse({
    title: form.title,
    description: form.description,
    address: form.address,
    budget_type: form.budget_type,
    rate_hourly: form.rate_hourly,
    price_fixed: form.price_fixed,
    skill_ids: form.skill_ids,
    latitude: form.latitude,
    longitude: form.longitude,
  })

  if (!parsed.success) {
    parsed.error.issues.forEach((issue) => {
      const field = issue.path[0] as keyof typeof errors | undefined
      if (field && field in errors && !errors[field]) {
        errors[field] = issue.message
      }
    })
    return
  }

  try {
    const payload = buildPayload(parsed.data)
    if (isEdit.value && editJobId.value) {
      const job = await jobsStore.updateJob(editJobId.value, payload)
      toast.success('Job updated.')
      if (job?.id) {
        await router.push(`/jobs/${job.id}`)
        return
      }
      formError.value = 'Job was updated but we could not open it.'
      return
    }

    const job = await jobsStore.createJob(payload)
    if (job?.id) {
      await router.push(`/jobs/${job.id}`)
      return
    }
    // Create succeeded but body lacked id — still leave the form.
    toast.success('Job created.')
    await router.push({ name: 'jobs', query: { tab: 'mine' } })
  } catch (err: any) {
    const data = err.response?.data
    if (data && typeof data === 'object') {
      applyFieldErrors(data as Record<string, unknown>)
      const hasFieldError = Object.values(errors).some(Boolean)
      if (!hasFieldError) {
        formError.value =
          (data.error as string) ??
          (Array.isArray(data.non_field_errors) ? data.non_field_errors[0] : null) ??
          (isEdit.value ? 'Failed to update job.' : 'Failed to create job.')
      }
    } else {
      formError.value = isEdit.value
        ? 'Failed to update job. Please try again.'
        : 'Failed to create job. Please try again.'
    }
  }
}
</script>
