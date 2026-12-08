<template>
  <AppLayout>
    <div class="mx-auto w-full max-w-[1200px] px-4 md:px-6 lg:px-10 py-6 md:py-10">
      <!-- Header -->
      <div class="flex flex-col gap-4 md:flex-row md:items-end md:justify-between">
        <div>
          <h1 class="text-2xl md:text-3xl font-bold tracking-tight text-midnight">{{ isEarner ? 'Earnings' : 'Payments' }}</h1>
          <p class="mt-1 text-sm text-slate-500">
            {{ isEarner ? 'Money you have been paid for your work, after SkillSpot fees.' : 'Everything you have paid for work on SkillSpot.' }}
          </p>
        </div>
        <Button v-if="isEarner" variant="outline" :loading="stripeLoading" @click="openStripeDashboard">
          <span class="material-symbols-outlined text-[18px]">account_balance</span>
          Payout settings
        </Button>
        <router-link v-else to="/contracts">
          <Button variant="outline">Go to contracts</Button>
        </router-link>
      </div>

      <!-- Overview -->
      <section class="mt-6 grid overflow-hidden rounded-2xl border border-slate-200 bg-white lg:grid-cols-[minmax(0,1fr)_minmax(0,1.15fr)]">
        <div class="p-6 md:p-7">
          <p class="text-sm text-slate-500">{{ isEarner ? 'Total earned' : 'Total paid' }}</p>
          <p class="mt-1 text-4xl font-bold tracking-tight tabular-nums text-midnight">
            <Skeleton v-if="summaryLoading && !summary" class="inline-block h-10 w-40 rounded-lg" />
            <template v-else>{{ money(headline) }}</template>
          </p>
          <p class="mt-1.5 text-sm text-slate-500">
            <span class="font-semibold tabular-nums text-midnight">{{ money(thisMonth) }}</span> this month
          </p>

          <dl class="mt-6 grid grid-cols-2 gap-3">
            <div class="rounded-xl bg-slate-50 px-4 py-3">
              <dt class="flex items-center gap-1.5 text-xs text-slate-500">
                <span class="size-1.5 rounded-full bg-sky-500" />
                {{ isEarner ? 'On the way' : 'Processing' }}
              </dt>
              <dd class="mt-1 font-semibold tabular-nums text-midnight">{{ money(pendingAmount) }}</dd>
            </div>
            <div class="rounded-xl bg-slate-50 px-4 py-3">
              <dt class="flex items-center gap-1.5 text-xs text-slate-500">
                <span class="size-1.5 rounded-full bg-slate-400" />
                {{ isEarner ? 'SkillSpot fees' : 'Payments made' }}
              </dt>
              <dd class="mt-1 font-semibold tabular-nums text-midnight">
                {{ isEarner ? money(Number(summary?.fees ?? 0)) : (summary?.counts?.COMPLETED ?? 0) }}
              </dd>
            </div>
          </dl>
        </div>

        <!-- Last 6 months -->
        <div class="border-t border-slate-100 p-6 md:p-7 lg:border-l lg:border-t-0">
          <div class="flex items-baseline justify-between">
            <p class="text-sm font-semibold text-midnight">Last 6 months</p>
            <p class="text-xs text-slate-500">{{ hoveredMonth ? `${hoveredMonth.label}: ${money(hoveredMonth.value)}` : (isEarner ? 'Earned per month' : 'Paid per month') }}</p>
          </div>
          <div class="mt-5 flex h-40 items-end gap-3" @mouseleave="hoveredIndex = null">
            <button
              v-for="(m, i) in months"
              :key="m.key"
              type="button"
              class="group flex h-full flex-1 flex-col items-center justify-end gap-2 focus:outline-none"
              :aria-label="`${m.label}: ${money(m.value)}`"
              @mouseenter="hoveredIndex = i"
              @focus="hoveredIndex = i"
            >
              <div class="flex w-full flex-1 items-end">
                <div
                  class="w-full rounded-md transition-colors"
                  :class="[
                    m.value > 0 ? '' : 'bg-slate-100',
                    m.value > 0 && (hoveredIndex === i || (hoveredIndex === null && i === months.length - 1)) ? 'bg-midnight' : '',
                    m.value > 0 && !(hoveredIndex === i || (hoveredIndex === null && i === months.length - 1)) ? 'bg-slate-300 group-hover:bg-slate-400' : '',
                  ]"
                  :style="{ height: `${m.value > 0 ? Math.max(6, (m.value / maxMonth) * 100) : 3}%` }"
                />
              </div>
              <span class="text-[11px]" :class="i === months.length - 1 ? 'font-semibold text-midnight' : 'text-slate-500'">{{ m.short }}</span>
            </button>
          </div>
        </div>
      </section>

      <!-- Transactions -->
      <section class="mt-6 overflow-hidden rounded-2xl border border-slate-200 bg-white">
        <header class="flex flex-wrap items-center gap-3 border-b border-slate-100 px-5 py-4">
          <h2 class="mr-auto text-base font-semibold text-midnight">Transactions</h2>
          <div class="flex flex-wrap gap-1.5">
            <button
              v-for="f in visibleFilters"
              :key="f.value"
              type="button"
              class="inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-medium transition-colors"
              :class="selectedStatus === f.value ? 'border-midnight bg-midnight text-white' : 'border-slate-200 bg-white text-slate-600 hover:border-slate-300'"
              @click="selectedStatus = f.value"
            >
              {{ f.label }}
              <span v-if="f.count != null" class="tabular-nums" :class="selectedStatus === f.value ? 'text-white/60' : 'text-slate-400'">{{ f.count }}</span>
            </button>
          </div>
        </header>

        <SkeletonList v-if="loading && !payments.length" :rows="6" avatar="square" trailing />

        <div v-else-if="!payments.length" class="px-5 py-16 text-center">
          <span class="material-symbols-outlined text-3xl text-slate-300">receipt_long</span>
          <p class="mt-1 font-semibold text-midnight">{{ selectedStatus === 'all' ? 'No transactions yet' : 'Nothing here' }}</p>
          <p class="mt-1 text-sm text-slate-500">
            <template v-if="selectedStatus !== 'all'">No {{ statusMeta(selectedStatus).label.toLowerCase() }} payments.</template>
            <template v-else-if="isEarner">Payments from clients show up here once they pay a milestone or approved hours.</template>
            <template v-else>Pay for work from a contract and it shows up here.</template>
          </p>
        </div>

        <div v-else :class="loading ? 'opacity-60 pointer-events-none' : ''" class="transition-opacity">
          <template v-for="group in groupedPayments" :key="group.label">
            <p class="sticky top-0 z-[1] border-b border-slate-100 bg-slate-50/95 px-5 py-2 text-xs font-semibold text-slate-500 backdrop-blur">
              {{ group.label }}
            </p>
            <ul class="divide-y divide-slate-100">
              <li v-for="p in group.items" :key="p.id">
                <button
                  type="button"
                  class="grid w-full grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-x-4 gap-y-1 px-5 py-4 text-left transition-colors hover:bg-slate-50/70 md:grid-cols-[auto_minmax(0,1fr)_8rem_7.5rem_8rem]"
                  :aria-expanded="expandedId === p.id"
                  @click="expandedId = expandedId === p.id ? null : p.id"
                >
                  <span
                    class="grid size-10 place-items-center rounded-full"
                    :class="isIncoming(p) ? 'bg-emerald-50 text-emerald-600' : 'bg-slate-100 text-midnight'"
                  >
                    <span class="material-symbols-outlined text-[20px]">{{ isIncoming(p) ? 'south_west' : 'north_east' }}</span>
                  </span>
                  <span class="min-w-0">
                    <span class="block truncate text-sm font-semibold text-midnight">{{ paymentTitle(p) }}</span>
                    <span class="flex min-w-0 items-center gap-1.5 text-xs text-slate-500">
                      <span class="truncate">{{ [p.contract_title, p.counterpart?.name ? `${isIncoming(p) ? 'from' : 'to'} ${p.counterpart.name}` : ''].filter(Boolean).join(' · ') }}</span>
                      <ProviderBadge :badge="p.counterpart?.badge" compact />
                    </span>
                  </span>
                  <span class="hidden text-sm text-slate-500 md:block">{{ formatDay(p.completed_at || p.created_at) }}</span>
                  <span class="hidden md:block">
                    <span class="inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-xs font-semibold" :class="statusMeta(p.status).chip">
                      <span class="size-1.5 rounded-full" :class="statusMeta(p.status).dot" />
                      {{ statusMeta(p.status).label }}
                    </span>
                  </span>
                  <span class="text-right">
                    <span
                      class="block text-sm font-semibold tabular-nums"
                      :class="[isIncoming(p) ? 'text-emerald-700' : 'text-midnight', p.status === 'FAILED' || p.status === 'CANCELLED' ? 'line-through opacity-50' : '']"
                    >
                      {{ isIncoming(p) ? '+' : '' }}{{ money(isIncoming(p) ? netOf(p) : Number(p.amount)) }}
                    </span>
                    <span class="block text-xs text-slate-500 md:hidden">{{ statusMeta(p.status).label }}</span>
                  </span>
                </button>

                <!-- Details -->
                <div v-if="expandedId === p.id" class="border-t border-slate-100 bg-slate-50/60 px-5 py-5 md:pl-[4.75rem]">
                  <div class="grid gap-6 md:grid-cols-[minmax(0,1fr)_minmax(0,1fr)]">
                    <dl class="space-y-2 text-sm">
                      <div class="flex justify-between gap-4">
                        <dt class="text-slate-500">{{ isIncoming(p) ? 'Client paid' : 'Amount' }}</dt>
                        <dd class="tabular-nums text-midnight">{{ money(Number(p.amount)) }}</dd>
                      </div>
                      <div v-if="isIncoming(p)" class="flex justify-between gap-4">
                        <dt class="text-slate-500">SkillSpot fee</dt>
                        <dd class="tabular-nums text-midnight">−{{ money(Number(p.platform_fee ?? 0)) }}</dd>
                      </div>
                      <div v-if="isIncoming(p)" class="flex justify-between gap-4 border-t border-slate-200 pt-2 font-semibold">
                        <dt class="text-midnight">You get</dt>
                        <dd class="tabular-nums text-emerald-700">{{ money(netOf(p)) }}</dd>
                      </div>
                    </dl>
                    <dl class="space-y-2 text-sm">
                      <div class="flex justify-between gap-4">
                        <dt class="text-slate-500">Status</dt>
                        <dd class="text-midnight">{{ statusMeta(p.status).label }}</dd>
                      </div>
                      <div class="flex justify-between gap-4">
                        <dt class="text-slate-500">{{ p.completed_at ? 'Completed' : 'Started' }}</dt>
                        <dd class="text-midnight">{{ formatDateTime(p.completed_at || p.created_at) }}</dd>
                      </div>
                      <div class="flex justify-between gap-4">
                        <dt class="text-slate-500">Method</dt>
                        <dd class="text-midnight">{{ formatMethod(p.payment_method) }}</dd>
                      </div>
                      <div class="flex justify-between gap-4">
                        <dt class="text-slate-500">Reference</dt>
                        <dd>
                          <button
                            type="button"
                            class="inline-flex items-center gap-1 font-mono text-xs text-slate-600 hover:text-midnight"
                            title="Copy reference"
                            @click.stop="copyRef(p)"
                          >
                            {{ shortRef(p) }}
                            <span class="material-symbols-outlined text-[14px]">content_copy</span>
                          </button>
                        </dd>
                      </div>
                    </dl>
                  </div>
                  <router-link
                    v-if="contractIdOf(p)"
                    :to="`/contracts/${contractIdOf(p)}`"
                    class="mt-4 inline-flex items-center gap-1 text-sm font-semibold text-midnight no-underline underline-offset-4 hover:underline"
                  >
                    Open contract
                    <span class="material-symbols-outlined text-[16px]">arrow_forward</span>
                  </router-link>
                </div>
              </li>
            </ul>
          </template>
        </div>

        <div v-if="totalCount > pageSize" class="border-t border-slate-100 px-5 py-4">
          <PaginationBar
            :current-page="currentPage"
            :total-pages="totalPages"
            :total-count="totalCount"
            :page-size="pageSize"
            :loading="loading"
            @go-to-page="onGoToPage"
            @update-page-size="onPageSizeChange"
          />
        </div>
      </section>
    </div>
  </AppLayout>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import ProviderBadge from '@/components/ProviderBadge.vue'
import { toast } from 'vue-sonner'
import { useAuthStore } from '@/stores/auth'
import { paymentsService, type Payment, type PaymentSummary } from '@/services/payments'
import AppLayout from '@/components/AppLayout.vue'
import Skeleton from '@/components/skeleton/Skeleton.vue'
import SkeletonList from '@/components/skeleton/SkeletonList.vue'
import PaginationBar from '@/components/PaginationBar.vue'
import Button from '@/components/ui/Button.vue'

const authStore = useAuthStore()
/** Providers see what they earned; everyone else sees what they paid. */
const isEarner = computed(() => authStore.isProvider)

const payments = ref<Payment[]>([])
const totalCount = ref(0)
const loading = ref(false)
const selectedStatus = ref('all')
const currentPage = ref(1)
const pageSize = ref(20)
const expandedId = ref<string | null>(null)

const summary = ref<PaymentSummary | null>(null)
const summaryLoading = ref(false)
const stripeLoading = ref(false)
const hoveredIndex = ref<number | null>(null)

// ---------------- Summary ----------------
const headline = computed(() => Number((isEarner.value ? summary.value?.received : summary.value?.paid) ?? 0))
const thisMonth = computed(() =>
  Number((isEarner.value ? summary.value?.this_month_received : summary.value?.this_month_paid) ?? 0),
)
const pendingAmount = computed(() => Number((isEarner.value ? summary.value?.pending_in : summary.value?.pending_out) ?? 0))

const months = computed(() =>
  (summary.value?.monthly ?? []).map((m) => {
    const d = new Date(`${m.month}T00:00:00`)
    return {
      key: m.month,
      short: d.toLocaleDateString(undefined, { month: 'short' }),
      label: d.toLocaleDateString(undefined, { month: 'long', year: 'numeric' }),
      value: Number(isEarner.value ? m.received : m.paid),
    }
  }),
)
const maxMonth = computed(() => Math.max(1, ...months.value.map((m) => m.value)))
const hoveredMonth = computed(() => (hoveredIndex.value != null ? months.value[hoveredIndex.value] : null))

// ---------------- Filters ----------------
const STATUS: Record<string, { label: string; chip: string; dot: string }> = {
  COMPLETED: { label: 'Completed', chip: 'bg-emerald-50 text-emerald-700', dot: 'bg-emerald-500' },
  PENDING: { label: 'Pending', chip: 'bg-slate-100 text-slate-600', dot: 'bg-slate-400' },
  PROCESSING: { label: 'Processing', chip: 'bg-sky-50 text-sky-700', dot: 'bg-sky-500' },
  FAILED: { label: 'Failed', chip: 'bg-rose-50 text-rose-700', dot: 'bg-rose-500' },
  REFUNDED: { label: 'Refunded', chip: 'bg-violet-50 text-violet-700', dot: 'bg-violet-500' },
  CANCELLED: { label: 'Cancelled', chip: 'bg-slate-100 text-slate-500', dot: 'bg-slate-300' },
}
function statusMeta(status: string) {
  return STATUS[status] ?? { label: status, chip: 'bg-slate-100 text-slate-600', dot: 'bg-slate-400' }
}

/** All + Completed always; the rest only when there's something in them. */
const visibleFilters = computed(() => {
  const counts = summary.value?.counts ?? {}
  const total = Object.values(counts).reduce((a, b) => a + b, 0)
  const list: { value: string; label: string; count: number | null }[] = [
    { value: 'all', label: 'All', count: summary.value ? total : null },
  ]
  for (const status of ['COMPLETED', 'PROCESSING', 'PENDING', 'FAILED', 'REFUNDED', 'CANCELLED']) {
    const n = counts[status] ?? 0
    if (status === 'COMPLETED' || n > 0 || selectedStatus.value === status) {
      list.push({ value: status, label: statusMeta(status).label, count: summary.value ? n : null })
    }
  }
  return list
})

// ---------------- Rows ----------------
function isIncoming(p: Payment) {
  if (p.direction) return p.direction === 'in'
  return isEarner.value
}
function netOf(p: Payment) {
  return Number(p.provider_amount ?? Number(p.amount) - Number(p.platform_fee ?? 0))
}
function paymentTitle(p: Payment) {
  if (p.milestone_title) return p.milestone_title
  if (p.time_entry_date) return `Hours on ${formatDay(p.time_entry_date)}`
  if (p.description) return p.description
  return 'Contract payment'
}
function contractIdOf(p: Payment) {
  return typeof p.contract === 'string' ? p.contract : p.contract?.id
}

const groupedPayments = computed(() => {
  const groups: { label: string; items: Payment[] }[] = []
  for (const p of payments.value) {
    const d = new Date(p.completed_at || p.created_at)
    const label = d.toLocaleDateString(undefined, { month: 'long', year: 'numeric' })
    const last = groups[groups.length - 1]
    if (last?.label === label) last.items.push(p)
    else groups.push({ label, items: [p] })
  }
  return groups
})

// ---------------- Formatting ----------------
function money(n: number) {
  return `$${(Number.isFinite(n) ? n : 0).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
}
function formatDay(s?: string | null) {
  if (!s) return ''
  return new Date(s.length === 10 ? `${s}T00:00:00` : s).toLocaleDateString(undefined, { month: 'short', day: 'numeric' })
}
function formatDateTime(s?: string | null) {
  if (!s) return '—'
  return new Date(s).toLocaleString(undefined, { month: 'short', day: 'numeric', year: 'numeric', hour: 'numeric', minute: '2-digit' })
}
function formatMethod(method: string) {
  return ({ STRIPE: 'Card via Stripe', BANK_TRANSFER: 'Bank transfer', OTHER: 'Other' } as Record<string, string>)[method] ?? method
}
function shortRef(p: Payment) {
  return `#${p.id.slice(0, 8).toUpperCase()}`
}
async function copyRef(p: Payment) {
  try {
    await navigator.clipboard.writeText(p.id)
    toast.success('Reference copied')
  } catch {
    toast.error('Could not copy')
  }
}

// ---------------- Data ----------------
const totalPages = computed(() => Math.max(1, Math.ceil(totalCount.value / pageSize.value)))

async function fetchPayments() {
  loading.value = true
  try {
    const params: Record<string, string | number> = { page: currentPage.value, page_size: pageSize.value }
    if (selectedStatus.value !== 'all') params.status = selectedStatus.value
    const { data } = await paymentsService.list(params)
    payments.value = data.results || []
    totalCount.value = data.count ?? 0
  } catch {
    payments.value = []
    totalCount.value = 0
  } finally {
    loading.value = false
  }
}

async function fetchSummary() {
  summaryLoading.value = true
  try {
    summary.value = (await paymentsService.summary()).data
  } catch {
    summary.value = null
  } finally {
    summaryLoading.value = false
  }
}

async function openStripeDashboard() {
  stripeLoading.value = true
  try {
    const { data } = await paymentsService.loginStripeConnect()
    if (data.login_url) window.open(data.login_url, '_blank', 'noopener')
    else toast.error(data.message ?? 'Set up payouts from your profile first.')
  } catch (err: any) {
    toast.error(err.response?.data?.error ?? 'Set up payouts from your profile first.')
  } finally {
    stripeLoading.value = false
  }
}

watch(selectedStatus, () => {
  currentPage.value = 1
  expandedId.value = null
  void fetchPayments()
})

function onGoToPage(page: number) {
  if (page < 1 || page > totalPages.value) return
  currentPage.value = page
  expandedId.value = null
  void fetchPayments()
}

function onPageSizeChange(size: number) {
  pageSize.value = size
  currentPage.value = 1
  void fetchPayments()
}

onMounted(() => {
  void fetchSummary()
  void fetchPayments()
})
</script>
