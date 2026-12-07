<template>
  <AppLayout>
    <div class="mx-auto w-full max-w-[1200px] px-4 md:px-6 lg:px-10 py-6 md:py-10">
      <!-- Header -->
      <div class="flex flex-col sm:flex-row sm:items-end justify-between gap-4 mb-6">
        <div>
          <h1 class="text-3xl md:text-4xl font-bold text-midnight tracking-tight">Contracts</h1>
          <p class="text-slate-500 text-sm md:text-base mt-1.5">
            {{ authStore.isClient ? 'Agreements with the providers you hire.' : 'Agreements with the clients you work for.' }}
          </p>
        </div>
        <Button v-if="authStore.isClient" class="h-11 px-5 rounded-lg gap-1.5 shrink-0" @click="openCreate()">
          <span class="material-symbols-outlined text-lg">add</span>
          New contract
        </Button>
      </div>

      <!-- Status filter -->
      <div class="flex gap-1 border-b border-slate-200 mb-5 overflow-x-auto">
        <button
          v-for="f in statusFilters"
          :key="f.value"
          type="button"
          class="relative -mb-px whitespace-nowrap border-b-2 px-3 pb-3 pt-1 text-sm font-semibold transition-colors"
          :class="status === f.value ? 'border-amber text-midnight' : 'border-transparent text-slate-500 hover:text-midnight'"
          @click="setStatus(f.value)"
        >
          {{ f.label }}
        </button>
      </div>

      <!-- Loading -->
      <div v-if="loading && contracts.length === 0" class="rounded-2xl border border-slate-200 bg-white divide-y divide-slate-100">
        <div v-for="i in 5" :key="i" class="flex items-center gap-4 px-5 py-4 animate-pulse">
          <div class="size-10 rounded-full bg-slate-200 shrink-0" />
          <div class="flex-1 space-y-2">
            <div class="h-4 w-1/2 rounded bg-slate-200" />
            <div class="h-3 w-1/3 rounded bg-slate-100" />
          </div>
          <div class="h-6 w-20 rounded bg-slate-100" />
        </div>
      </div>

      <!-- Empty -->
      <div
        v-else-if="!loading && contracts.length === 0"
        class="flex flex-col items-center text-center py-16 px-6 rounded-2xl border border-dashed border-slate-300 bg-white"
      >
        <span class="material-symbols-outlined text-4xl text-slate-300 mb-3">contract</span>
        <template v-if="status === 'ALL'">
          <p class="font-semibold text-midnight">No contracts yet</p>
          <p class="text-sm text-slate-500 mt-1 max-w-sm">
            {{ authStore.isClient
              ? 'Create a contract with a provider to agree on scope, price and timeline.'
              : 'When a client hires you, the contract will show up here.' }}
          </p>
          <Button v-if="authStore.isClient" class="mt-5 rounded-lg" @click="openCreate()">New contract</Button>
          <router-link v-else to="/jobs" class="mt-4 text-sm font-semibold text-midnight underline underline-offset-4 hover:text-amber">
            Find jobs
          </router-link>
        </template>
        <template v-else>
          <p class="font-semibold text-midnight">No {{ currentFilterLabel.toLowerCase() }} contracts</p>
          <button type="button" class="mt-3 text-sm font-semibold text-midnight underline underline-offset-4" @click="setStatus('ALL')">
            Show all contracts
          </button>
        </template>
      </div>

      <!-- List -->
      <div v-else class="transition-opacity duration-150" :class="loading ? 'opacity-60 pointer-events-none' : 'opacity-100'">
        <div class="rounded-2xl border border-slate-200 bg-white overflow-hidden">
          <!-- Column labels (desktop) -->
          <div class="hidden md:grid grid-cols-[minmax(0,1fr)_9rem_8rem_8rem] gap-4 px-5 py-2.5 border-b border-slate-100 bg-slate-50 text-xs font-medium text-slate-500">
            <span>Contract</span>
            <span>Amount</span>
            <span>Progress</span>
            <span class="text-right">Status</span>
          </div>
          <ul class="divide-y divide-slate-100">
            <li v-for="contract in contracts" :key="contract.id">
              <router-link
                :to="`/contracts/${contract.id}`"
                class="grid grid-cols-[minmax(0,1fr)_auto] md:grid-cols-[minmax(0,1fr)_9rem_8rem_8rem] items-center gap-x-4 gap-y-2 px-5 py-4 hover:bg-slate-50 transition-colors"
              >
                <!-- Title + counterpart -->
                <div class="flex items-center gap-3 min-w-0">
                  <UserAvatar
                    :name="counterpart(contract).name"
                    size-class="size-10"
                    rounded-class="rounded-full"
                    fallback-class="bg-slate-100 text-midnight"
                    text-class="text-xs font-bold"
                  />
                  <div class="min-w-0">
                    <p class="font-semibold text-midnight truncate">{{ contractTitle(contract) }}</p>
                    <p class="text-xs text-slate-500 truncate">
                      <template v-if="counterpart(contract).name">{{ counterpart(contract).role }} · {{ counterpart(contract).name }} · </template>
                      {{ formatDate(contract.start_date || contract.created_at) }}
                    </p>
                  </div>
                </div>

                <!-- Status (mobile: top-right) -->
                <div class="md:hidden justify-self-end">
                  <span class="rounded-md px-2 py-0.5 text-[11px] font-semibold" :class="statusMeta(contract.status).cls">
                    {{ statusMeta(contract.status).label }}
                  </span>
                </div>

                <!-- Amount -->
                <div class="text-sm md:block flex items-center gap-2 col-span-2 md:col-span-1 pl-[3.25rem] md:pl-0">
                  <span class="font-semibold text-midnight">{{ contractRate(contract) }}</span>
                  <span class="block text-xs text-slate-500">{{ contract.payment_schedule === 'HOURLY' ? 'Hourly' : 'Fixed price' }}</span>
                </div>

                <!-- Progress -->
                <div class="hidden md:block">
                  <template v-if="contract.status === 'PENDING_SIGNATURES' || contract.status === 'DRAFT'">
                    <p class="text-xs text-slate-500">{{ signatureLabel(contract) }}</p>
                  </template>
                  <template v-else-if="contract.completion_percentage != null">
                    <div class="h-1.5 w-full rounded-full bg-slate-100 overflow-hidden">
                      <div class="h-full rounded-full bg-midnight" :style="{ width: `${Math.min(100, Math.max(0, contract.completion_percentage))}%` }" />
                    </div>
                    <p class="mt-1 text-xs text-slate-500">{{ Math.round(contract.completion_percentage) }}% complete</p>
                  </template>
                  <span v-else class="text-xs text-slate-400">—</span>
                </div>

                <!-- Status (desktop) -->
                <div class="hidden md:flex justify-end">
                  <span class="rounded-md px-2 py-0.5 text-[11px] font-semibold" :class="statusMeta(contract.status).cls">
                    {{ statusMeta(contract.status).label }}
                  </span>
                </div>
              </router-link>
            </li>
          </ul>
        </div>

        <PaginationBar
          v-if="totalCount > pageSize"
          class="mt-6"
          :current-page="currentPage"
          :total-pages="totalPages"
          :total-count="totalCount"
          :page-size="pageSize"
          :loading="loading"
          @go-to-page="goToPage"
          @update-page-size="onPageSizeChange"
        />
      </div>
    </div>

    <!-- New contract panel -->
    <Teleport to="body">
      <Transition
        enter-active-class="transition-opacity duration-200"
        leave-active-class="transition-opacity duration-150"
        enter-from-class="opacity-0"
        leave-to-class="opacity-0"
      >
        <div v-if="createOpen" class="fixed inset-0 z-[70] bg-midnight/40" @click="closeCreate" />
      </Transition>
      <Transition
        enter-active-class="transition-transform duration-300 ease-out"
        leave-active-class="transition-transform duration-200 ease-in"
        enter-from-class="translate-x-full"
        leave-to-class="translate-x-full"
      >
        <aside
          v-if="createOpen"
          class="fixed inset-y-0 right-0 z-[71] flex w-full max-w-xl flex-col bg-white shadow-2xl"
          role="dialog"
          aria-modal="true"
          aria-labelledby="new-contract-title"
          @keydown.esc="closeCreate"
        >
          <header class="flex items-center justify-between gap-3 border-b border-slate-200 px-5 md:px-6 h-16 shrink-0">
            <div>
              <h2 id="new-contract-title" class="text-lg font-semibold text-midnight">New contract</h2>
            </div>
            <button
              type="button"
              class="size-9 rounded-lg flex items-center justify-center text-slate-500 hover:bg-slate-100 hover:text-midnight"
              aria-label="Close"
              @click="closeCreate"
            >
              <span class="material-symbols-outlined">close</span>
            </button>
          </header>
          <div class="flex-1 overflow-y-auto px-5 md:px-6 pt-5">
            <ContractForm
              :key="createKey"
              :provider-id="createParams.provider"
              :job-id="createParams.job"
              :application-id="createParams.application"
              @created="onCreated"
              @cancel="closeCreate"
            />
          </div>
        </aside>
      </Transition>
    </Teleport>
  </AppLayout>
</template>

<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { toast } from 'vue-sonner'
import { useAuthStore } from '@/stores/auth'
import { contractsService, type Contract } from '@/services/contracts'
import { formatMoney } from '@/lib/utils'
import AppLayout from '@/components/AppLayout.vue'
import UserAvatar from '@/components/UserAvatar.vue'
import Button from '@/components/ui/Button.vue'
import PaginationBar from '@/components/PaginationBar.vue'
import ContractForm from '@/components/contracts/ContractForm.vue'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const contracts = ref<Contract[]>([])
const totalCount = ref(0)
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(10)
const totalPages = computed(() => Math.max(1, Math.ceil(totalCount.value / pageSize.value)))

/* ---------- Status ---------- */
const statusFilters = [
  { value: 'ALL', label: 'All' },
  { value: 'PENDING_SIGNATURES', label: 'Awaiting signatures' },
  { value: 'ACTIVE', label: 'Active' },
  { value: 'COMPLETED', label: 'Completed' },
  { value: 'DRAFT', label: 'Drafts' },
  { value: 'TERMINATED', label: 'Terminated' },
]
const status = ref(String(route.query.status || 'ALL'))
const currentFilterLabel = computed(() => statusFilters.find((f) => f.value === status.value)?.label ?? '')

const STATUS_META: Record<string, { label: string; cls: string }> = {
  DRAFT: { label: 'Draft', cls: 'bg-slate-100 text-slate-600' },
  PENDING_SIGNATURES: { label: 'Awaiting signatures', cls: 'bg-amber/15 text-amber-dark' },
  ACTIVE: { label: 'Active', cls: 'bg-emerald-50 text-emerald-700' },
  COMPLETED: { label: 'Completed', cls: 'bg-slate-100 text-slate-700' },
  TERMINATED: { label: 'Terminated', cls: 'bg-red-50 text-red-700' },
  CANCELLED: { label: 'Cancelled', cls: 'bg-red-50 text-red-700' },
}
function statusMeta(s: string) {
  return STATUS_META[s] ?? { label: s.replace(/_/g, ' ').toLowerCase(), cls: 'bg-slate-100 text-slate-600' }
}

function setStatus(value: string) {
  if (status.value === value) return
  status.value = value
  currentPage.value = 1
  void router.replace({ query: { ...route.query, status: value === 'ALL' ? undefined : value } })
  void fetchContracts()
}

/* ---------- Row helpers ---------- */
function formatDate(dateString?: string) {
  if (!dateString) return ''
  return new Date(dateString).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
}

function contractTitle(contract: Contract) {
  return contract.title?.trim() || contract.job_title?.trim() || `Contract #${contract.id.slice(0, 8)}`
}

function contractRate(contract: Contract) {
  if (contract.payment_schedule === 'HOURLY' && contract.hourly_rate != null) {
    return `${formatMoney(contract.hourly_rate)}/hr`
  }
  return formatMoney(contract.total_amount)
}

function counterpart(contract: Contract) {
  const me = String(authStore.user?.id ?? '')
  const iAmClient = String(contract.client) === me || (String(contract.provider) !== me && authStore.isClient)
  return iAmClient
    ? { role: 'Provider', name: contract.provider_name || contract.provider_email || '' }
    : { role: 'Client', name: contract.client_name || contract.client_email || '' }
}

function signatureLabel(contract: Contract) {
  const c = contract.signed_by_client
  const p = contract.signed_by_provider
  if (c && !p) return 'Waiting for provider'
  if (p && !c) return 'Waiting for client'
  return 'Not signed yet'
}

/* ---------- Data ---------- */
let fetchSeq = 0
async function fetchContracts() {
  const seq = ++fetchSeq
  loading.value = true
  try {
    const response = await contractsService.list({
      page: currentPage.value,
      page_size: pageSize.value,
      status: status.value === 'ALL' ? undefined : status.value,
    })
    if (seq !== fetchSeq) return
    contracts.value = response.data.results || []
    totalCount.value = response.data.count ?? 0
  } catch (err) {
    if (seq !== fetchSeq) return
    console.error('Failed to fetch contracts:', err)
    contracts.value = []
    totalCount.value = 0
  } finally {
    if (seq === fetchSeq) loading.value = false
  }
}

function goToPage(page: number) {
  if (page < 1 || page > totalPages.value) return
  currentPage.value = page
  void fetchContracts()
}

function onPageSizeChange(size: number) {
  pageSize.value = size
  currentPage.value = 1
  void fetchContracts()
}

/* ---------- New contract panel (driven by ?new=1&provider=…&job=…&application=…) ---------- */
const createOpen = computed(() => route.query.new === '1' && authStore.isClient)
const createParams = computed(() => ({
  provider: (route.query.provider as string) || undefined,
  job: (route.query.job as string) || undefined,
  application: (route.query.application as string) || undefined,
}))
/** Re-mount the form when opened for a different provider/job. */
const createKey = computed(() => `${createParams.value.provider}|${createParams.value.job}|${createParams.value.application}`)

function openCreate(params: { provider?: string; job?: string } = {}) {
  void router.push({ query: { ...route.query, new: '1', ...params } })
}

function closeCreate() {
  const { new: _n, provider: _p, job: _j, application: _a, ...rest } = route.query
  void router.replace({ query: rest })
}

function onCreated(contract: Contract) {
  toast.success('Contract created. Both of you can review and sign it now.')
  if (contract?.id) void router.push(`/contracts/${contract.id}`)
  else {
    closeCreate()
    void fetchContracts()
  }
}

// Lock page scroll and support Esc while the panel is open.
function onKeydown(e: KeyboardEvent) {
  if (e.key === 'Escape' && createOpen.value) closeCreate()
}
watch(
  createOpen,
  (open) => {
    document.body.style.overflow = open ? 'hidden' : ''
  },
  { immediate: true },
)

onMounted(() => {
  window.addEventListener('keydown', onKeydown)
  if (route.query.new === '1' && !authStore.isClient) {
    toast.error('Only clients can create contracts.')
    closeCreate()
  }
  void fetchContracts()
})

onUnmounted(() => {
  window.removeEventListener('keydown', onKeydown)
  document.body.style.overflow = ''
})
</script>
