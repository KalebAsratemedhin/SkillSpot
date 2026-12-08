<template>
  <form class="space-y-6" @submit.prevent="handleSubmit">
    <!-- Provider -->
    <section>
      <h3 :class="sectionTitleClass">Service provider</h3>
      <div v-if="providerLoading" class="rounded-xl border border-slate-200">
        <SkeletonList :rows="1" avatar-class="size-12" row-class="p-3" />
      </div>
      <div v-else-if="provider" class="flex items-center gap-3 rounded-xl border border-slate-200 p-3">
        <UserAvatar
          :src="provider.avatar"
          :name="provider.full_name"
          size-class="size-12"
          rounded-class="rounded-full"
          fallback-class="bg-slate-100 text-midnight"
          text-class="text-sm font-bold"
        />
        <div class="min-w-0 flex-1">
          <div class="flex items-center gap-1">
            <router-link
              :to="`/providers/${provider.user_id}`"
              target="_blank"
              class="truncate font-semibold text-midnight hover:underline underline-offset-2"
            >
              {{ provider.full_name || 'Provider' }}
            </router-link>
            <span v-if="provider.is_verified" class="material-symbols-outlined icon-fill text-amber text-base">verified</span>
            <ProviderBadge :badge="provider.badge" />
          </div>
          <p class="text-xs text-slate-500 truncate">
            {{ providerMeta }}
          </p>
        </div>
        <button
          v-if="!lockProvider"
          type="button"
          class="shrink-0 rounded-md px-2 py-1 text-xs font-semibold text-slate-500 hover:bg-slate-100 hover:text-midnight"
          @click="clearProvider"
        >
          Change
        </button>
      </div>
      <template v-else>
        <AutocompleteInput
          v-model="providerQuery"
          class="h-11"
          input-wrapper-class="rounded-xl border border-slate-200 px-3 text-sm focus-within:border-slate-400"
          icon="person_search"
          placeholder="Search providers by name or skill"
          :suggestions="providerSuggestions"
          :loading="providerSearchLoading"
          @update:model-value="onProviderSearch"
          @select="(s) => selectProvider(String(s.data))"
        />
        <p v-if="errors.provider" class="mt-1.5 text-xs text-red-600">{{ errors.provider }}</p>
      </template>
    </section>

    <!-- Job -->
    <section>
      <h3 :class="sectionTitleClass">Job <span class="font-normal text-slate-400">(optional)</span></h3>
      <div v-if="lockJob && job" class="rounded-xl border border-slate-200 bg-slate-50 p-3">
        <p class="font-semibold text-midnight">{{ job.title }}</p>
        <p class="text-xs text-slate-500 mt-0.5">
          {{ isHourlyJob ? 'Hourly' : 'Fixed price' }}
          <template v-if="budgetCeiling != null"> · budget up to {{ formatMoney(budgetCeiling) }}{{ isHourlyJob ? '/hr' : '' }}</template>
        </p>
      </div>
      <template v-else>
        <Select
          :model-value="selectedJobId || NO_JOB"
          :disabled="myJobsLoading"
          @update:model-value="onJobPicked"
        >
          <SelectTrigger class="h-11" aria-label="Linked job">
            <SelectValue :placeholder="myJobsLoading ? 'Loading your jobs…' : 'Choose a job'" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem :value="NO_JOB">No job — standalone contract</SelectItem>
            <SelectItem v-for="j in myJobs" :key="j.id" :value="j.id">{{ j.title }}</SelectItem>
          </SelectContent>
        </Select>
        <p class="mt-1.5 text-xs text-slate-500">
          Linking a job fills in the details and keeps the contract within its budget.
        </p>
      </template>
      <div
        v-if="applicationPrefill"
        class="mt-3 rounded-lg bg-slate-50 px-3 py-2 text-xs text-slate-600"
      >
        Prefilled from the provider's proposal
        <span v-if="applicationPrefill.proposed_rate != null" class="font-semibold text-midnight">
          ({{ formatMoney(applicationPrefill.proposed_rate) }}{{ isHourlyJob ? '/hr' : '' }})
        </span>
      </div>
    </section>

    <!-- Scope -->
    <section class="space-y-4">
      <h3 :class="sectionTitleClass">Scope</h3>
      <FormField :error="errors.title">
        <Label :class="labelClass">Contract title</Label>
        <input v-model="form.title" :class="[fieldClass, 'h-11']" placeholder="e.g. Kitchen rewiring" />
      </FormField>
      <FormField :error="errors.description">
        <Label :class="labelClass">Description</Label>
        <textarea v-model="form.description" rows="3" :class="[fieldClass, 'py-2.5']" placeholder="What work is included?" />
      </FormField>
      <FormField :error="errors.terms">
        <Label :class="labelClass">Terms</Label>
        <textarea v-model="form.terms" rows="2" :class="[fieldClass, 'py-2.5']" placeholder="Payment terms, timeline, expectations…" />
      </FormField>
    </section>

    <!-- Payment -->
    <section class="space-y-4">
      <h3 :class="sectionTitleClass">Payment</h3>
      <div>
        <div class="grid grid-cols-2 rounded-lg bg-slate-100 p-1 text-sm font-semibold">
          <button
            v-for="opt in scheduleOptions"
            :key="opt.value"
            type="button"
            class="rounded-md py-2 transition-colors disabled:cursor-not-allowed"
            :class="form.payment_schedule === opt.value ? 'bg-white text-midnight shadow-sm' : 'text-slate-500 hover:text-midnight'"
            :disabled="!!job && form.payment_schedule !== opt.value"
            @click="form.payment_schedule = opt.value"
          >
            {{ opt.label }}
          </button>
        </div>
        <p class="mt-1.5 text-xs text-slate-500">
          <template v-if="job">Matches the job ({{ isHourlyJob ? 'hourly' : 'fixed price' }}).</template>
          <template v-else-if="form.payment_schedule === 'HOURLY'">The provider logs hours; you approve and pay them.</template>
          <template v-else>Split the total into milestones after the contract is created.</template>
        </p>
      </div>
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <FormField v-if="form.payment_schedule === 'HOURLY'" :error="errors.hourly_rate">
          <Label :class="labelClass">Hourly rate ($)</Label>
          <input
            v-model="form.hourly_rate"
            type="number"
            step="0.01"
            min="0"
            :max="budgetCeiling ?? undefined"
            :class="[fieldClass, 'h-11']"
            placeholder="0"
          />
        </FormField>
        <FormField v-if="form.payment_schedule === 'FIXED'" :error="errors.total_amount">
          <Label :class="labelClass">Total amount ($)</Label>
          <input
            v-model="form.total_amount"
            type="number"
            step="0.01"
            min="0"
            :max="budgetCeiling ?? undefined"
            :class="[fieldClass, 'h-11']"
            placeholder="0"
          />
        </FormField>
      </div>
    </section>

    <!-- Dates -->
    <section class="space-y-4">
      <h3 :class="sectionTitleClass">Timeline</h3>
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <FormField :error="errors.start_date">
          <Label :class="labelClass">Start date</Label>
          <DatePicker v-model="form.start_date" class="h-11" :clearable="false" :error="errors.start_date" placeholder="Choose start date" />
        </FormField>
        <FormField :error="errors.end_date">
          <Label :class="labelClass">End date <span class="font-normal text-slate-400">(optional)</span></Label>
          <DatePicker v-model="form.end_date" class="h-11" :min="form.start_date" :error="errors.end_date" placeholder="No end date" />
        </FormField>
      </div>
    </section>

    <div class="sticky bottom-0 -mx-5 md:-mx-6 border-t border-slate-200 bg-white px-5 md:px-6 py-4 flex gap-3">
      <Button type="button" variant="outline" class="h-11 flex-1 rounded-lg" @click="emit('cancel')">Cancel</Button>
      <Button type="submit" :loading="submitting" class="h-11 flex-[2] rounded-lg">Create contract</Button>
    </div>
  </form>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import ProviderBadge from '@/components/ProviderBadge.vue'
import SkeletonList from '@/components/skeleton/SkeletonList.vue'
import { toast } from 'vue-sonner'
import { formatMoney } from '@/lib/utils'
import { jobsService, type Job, type JobApplication } from '@/services/jobs'
import { contractsService, type Contract, type CreateContractPayload } from '@/services/contracts'
import { profilesService, type PublicProvider } from '@/services/profiles'
import UserAvatar from '@/components/UserAvatar.vue'
import AutocompleteInput, { type Suggestion } from '@/components/AutocompleteInput.vue'
import Button from '@/components/ui/Button.vue'
import DatePicker from '@/components/ui/DatePicker.vue'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import Label from '@/components/ui/Label.vue'
import FormField from '@/components/ui/FormField.vue'

const props = defineProps<{
  providerId?: string
  jobId?: string
  applicationId?: string
}>()

const emit = defineEmits<{
  created: [contract: Contract]
  cancel: []
}>()

const sectionTitleClass = 'mb-2 text-sm font-semibold text-midnight'
const labelClass = 'text-xs font-medium text-slate-600'
const fieldClass =
  'w-full rounded-xl border border-slate-200 bg-white px-3 text-sm text-midnight placeholder:text-slate-400 outline-none focus:border-slate-400 disabled:bg-slate-50'

const scheduleOptions = [
  { value: 'FIXED' as const, label: 'Fixed price' },
  { value: 'HOURLY' as const, label: 'Hourly' },
]

/** Coming from an application/invitation, provider and job are fixed. */
const lockProvider = computed(() => !!props.applicationId)
const lockJob = computed(() => !!props.applicationId)

/* ---------- Provider ---------- */
const provider = ref<PublicProvider | null>(null)
const providerLoading = ref(false)
const providerQuery = ref('')
const providerSuggestions = ref<Suggestion[]>([])
const providerSearchLoading = ref(false)
let providerSearchTimer: ReturnType<typeof setTimeout> | undefined
let providerSearchSeq = 0

const providerMeta = computed(() => {
  const p = provider.value
  if (!p) return ''
  const parts: string[] = []
  if (p.headline_skills?.length) parts.push(p.headline_skills.slice(0, 2).map((s) => s.name).join(', '))
  if (p.hourly_rate) parts.push(`${formatMoney(p.hourly_rate)}/hr`)
  if ((p.rating?.count ?? 0) > 0) parts.push(`★ ${Number(p.rating.average).toFixed(1)}`)
  if (p.location) parts.push(p.location)
  return parts.join(' · ')
})

async function selectProvider(id: string) {
  providerLoading.value = true
  errors.provider = ''
  try {
    const res = await profilesService.getPublicProvider(id)
    provider.value = res.data
    providerQuery.value = ''
  } catch {
    provider.value = null
    toast.error('Could not load that provider.')
  } finally {
    providerLoading.value = false
  }
}

function clearProvider() {
  provider.value = null
}

function onProviderSearch() {
  clearTimeout(providerSearchTimer)
  const q = providerQuery.value.trim()
  if (q.length < 2) {
    providerSearchSeq++
    providerSuggestions.value = []
    providerSearchLoading.value = false
    return
  }
  providerSearchTimer = setTimeout(async () => {
    const seq = ++providerSearchSeq
    providerSearchLoading.value = true
    try {
      const res = await profilesService.listPublicProviders({ q, page_size: 8 })
      const list = Array.isArray(res.data) ? res.data : res.data.results || []
      if (seq !== providerSearchSeq) return
      providerSuggestions.value = list.map((p) => ({
        id: p.user_id,
        label: p.full_name || 'Provider',
        sublabel: [p.headline_skills?.[0]?.name, p.location].filter(Boolean).join(' · ') || undefined,
        icon: 'person',
        data: p.user_id,
      }))
    } catch {
      if (seq === providerSearchSeq) providerSuggestions.value = []
    } finally {
      if (seq === providerSearchSeq) providerSearchLoading.value = false
    }
  }, 250)
}

/* ---------- Job ---------- */
const job = ref<Job | null>(null)
const myJobs = ref<Job[]>([])
const myJobsLoading = ref(false)
const selectedJobId = ref(props.jobId ?? '')
const applicationPrefill = ref<JobApplication | null>(null)

const isHourlyJob = computed(() => {
  const j = job.value
  return !!j && (j.payment_schedule === 'HOURLY' || j.budget_type === 'hourly')
})

const budgetCeiling = computed(() => {
  const j = job.value
  if (!j) return null
  const max = j.budget_max ?? j.budget_min
  if (max == null || Number.isNaN(Number(max))) return null
  return Number(max)
})

async function loadMyJobs() {
  myJobsLoading.value = true
  try {
    const res = await jobsService.list({ my_jobs: true, status: 'OPEN', page_size: 50 })
    myJobs.value = res.data.results || []
    // Make sure a preselected job shows up even if it isn't OPEN any more.
    if (job.value && !myJobs.value.some((j) => j.id === job.value!.id)) myJobs.value.unshift(job.value)
  } catch {
    myJobs.value = job.value ? [job.value] : []
  } finally {
    myJobsLoading.value = false
  }
}

async function loadJob(id: string) {
  try {
    const res = await jobsService.get(id)
    job.value = res.data
    applyJobDefaults()
  } catch {
    job.value = null
    toast.error('Could not load the job.')
  }
}

/** Radix Select items can't use '' as a value, so "no job" gets a stand-in. */
const NO_JOB = '__none__'

function onJobPicked(value: string) {
  selectedJobId.value = value === NO_JOB ? '' : value
  if (!selectedJobId.value) {
    job.value = null
    return
  }
  const picked = myJobs.value.find((j) => j.id === selectedJobId.value)
  if (picked) {
    job.value = picked
    applyJobDefaults()
  } else {
    void loadJob(selectedJobId.value)
  }
}

/* ---------- Form ---------- */
const submitting = ref(false)

const form = reactive({
  title: '',
  description: '',
  terms: '',
  payment_schedule: 'FIXED' as 'FIXED' | 'HOURLY',
  hourly_rate: '' as string | number,
  total_amount: '' as string | number,
  start_date: new Date().toISOString().slice(0, 10),
  end_date: '',
})

const errors = reactive({
  provider: '',
  title: '',
  description: '',
  terms: '',
  payment_schedule: '',
  hourly_rate: '',
  total_amount: '',
  start_date: '',
  end_date: '',
})

function clearErrors() {
  for (const key of Object.keys(errors) as (keyof typeof errors)[]) errors[key] = ''
}

function applyJobDefaults() {
  const j = job.value
  if (!j) return
  form.title = j.title ?? ''
  form.description = (j.description ?? '').trim() || 'As per job description.'
  if (!form.terms) form.terms = 'Payment and terms as agreed. As per job agreement.'
  const ceiling = j.budget_max ?? j.budget_min
  if (ceiling != null) form.total_amount = String(ceiling)
  if (j.payment_schedule === 'HOURLY' || j.budget_type === 'hourly') {
    form.payment_schedule = 'HOURLY'
    form.hourly_rate = String(j.budget_min ?? j.budget_max ?? '')
  } else {
    form.payment_schedule = 'FIXED'
    form.hourly_rate = ''
  }
}

function applyApplicationDefaults(app: JobApplication) {
  applicationPrefill.value = app
  const rate = app.proposed_rate != null ? Number(app.proposed_rate) : NaN
  if (!Number.isFinite(rate) || rate < 0) return
  // proposed_rate is hourly on HOURLY jobs, total price on FIXED jobs.
  if (isHourlyJob.value) {
    form.payment_schedule = 'HOURLY'
    form.hourly_rate = String(rate)
  } else {
    form.payment_schedule = 'FIXED'
    form.hourly_rate = ''
    form.total_amount = String(rate)
  }
}

async function handleSubmit() {
  clearErrors()
  if (!provider.value) {
    errors.provider = 'Choose who this contract is with.'
    return
  }
  const schedule = job.value ? (isHourlyJob.value ? 'HOURLY' : 'FIXED') : form.payment_schedule
  form.payment_schedule = schedule
  const amount = form.total_amount !== '' ? parseFloat(String(form.total_amount)) : NaN
  const hourlyRate = form.hourly_rate !== '' ? parseFloat(String(form.hourly_rate)) : NaN

  if (!form.title.trim()) errors.title = 'Title is required.'
  if (!form.start_date) errors.start_date = 'Start date is required.'
  if (form.end_date && form.start_date && form.end_date < form.start_date) errors.end_date = 'End date must be after the start date.'
  if (schedule === 'HOURLY') {
    if (Number.isNaN(hourlyRate) || hourlyRate <= 0) errors.hourly_rate = 'Enter a valid hourly rate.'
    else if (budgetCeiling.value != null && hourlyRate > budgetCeiling.value)
      errors.hourly_rate = `Cannot exceed the job budget of ${formatMoney(budgetCeiling.value)}/hr.`
  }
  if (schedule === 'FIXED') {
    if (Number.isNaN(amount) || amount < 0) errors.total_amount = 'Enter a valid amount.'
    else if (budgetCeiling.value != null && amount > budgetCeiling.value)
      errors.total_amount = `Cannot exceed the job budget of ${formatMoney(budgetCeiling.value)}.`
  }
  if (Object.values(errors).some(Boolean)) return

  const payload: CreateContractPayload = {
    provider_id: provider.value.user_id,
    title: form.title.trim(),
    description: form.description.trim() || 'As per job description.',
    terms: form.terms.trim() || 'As per job agreement.',
    currency: 'USD',
    payment_schedule: schedule,
    start_date: form.start_date,
  }
  if (schedule === 'HOURLY') payload.hourly_rate = hourlyRate
  else payload.total_amount = amount
  if (job.value) payload.job = job.value.id
  if (props.applicationId) payload.job_application = props.applicationId
  if (form.end_date) payload.end_date = form.end_date

  submitting.value = true
  try {
    const res = await contractsService.create(payload)
    emit('created', res.data)
  } catch (err: any) {
    const data = err.response?.data
    if (data && typeof data === 'object') {
      toast.error(data.error ?? (Array.isArray(data.non_field_errors) ? data.non_field_errors[0] : null) ?? 'Failed to create contract.')
      if (data.provider_id) errors.provider = Array.isArray(data.provider_id) ? data.provider_id[0] : data.provider_id
      for (const key of Object.keys(errors) as (keyof typeof errors)[]) {
        const val = data[key]
        if (val) errors[key] = Array.isArray(val) ? val[0] : String(val)
      }
    } else {
      toast.error('Failed to create contract. Please try again.')
    }
  } finally {
    submitting.value = false
  }
}

onMounted(async () => {
  const tasks: Promise<unknown>[] = []
  if (props.providerId) tasks.push(selectProvider(props.providerId))
  if (props.jobId) tasks.push(loadJob(props.jobId))
  await Promise.all(tasks)
  if (props.applicationId) {
    try {
      const res = await jobsService.getApplication(props.applicationId)
      applyApplicationDefaults(res.data)
    } catch {
      toast.error('Could not load the proposal. Fill in the terms manually.')
    }
  }
  if (!lockJob.value) void loadMyJobs()
})
</script>
