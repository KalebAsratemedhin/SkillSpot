<template>
  <Dialog :open="open" @update:open="(v: boolean) => !busy && emit('update:open', v)">
    <DialogContent class="gap-0 overflow-hidden p-0 sm:max-w-[440px]">
      <DialogHeader class="sr-only">
        <DialogTitle>Review payment</DialogTitle>
        <DialogDescription>Check what you are paying for, then continue to secure checkout.</DialogDescription>
      </DialogHeader>

      <!-- Who + how much -->
      <div class="px-6 pb-5 pt-6">
        <div class="flex items-center gap-3">
          <UserAvatar
            :src="providerAvatar"
            :name="providerName"
            size-class="size-11"
            rounded-class="rounded-full"
            fallback-class="bg-slate-100 text-midnight"
            text-class="text-sm font-bold"
          />
          <div class="min-w-0 leading-tight">
            <p class="text-xs text-slate-500">Paying</p>
            <p class="flex min-w-0 items-center gap-1.5">
              <span class="truncate font-semibold text-midnight">{{ providerName }}</span>
              <ProviderBadge :badge="contract.provider_badge" compact />
            </p>
          </div>
        </div>
        <p class="mt-5 text-[2.5rem] font-bold leading-none tracking-tight tabular-nums text-midnight">{{ money(item?.amount ?? 0) }}</p>
        <p class="mt-2 text-sm text-slate-500">{{ itemTitle }}</p>
      </div>

      <!-- Breakdown -->
      <div class="border-y border-slate-100 bg-slate-50/70 px-6 py-4">
        <ul v-if="item?.kind === 'hours' && item.entries?.length" class="max-h-40 space-y-1.5 overflow-y-auto text-sm">
          <li v-for="e in item.entries" :key="e.id" class="flex justify-between gap-4">
            <span class="text-slate-600">{{ formatDay(e.date) }} · {{ Number(e.hours) }}h</span>
            <span class="tabular-nums text-midnight">{{ money(Number(e.amount ?? 0)) }}</span>
          </li>
        </ul>
        <dl class="space-y-1.5 text-sm" :class="item?.kind === 'hours' && item.entries?.length ? 'mt-3 border-t border-slate-200 pt-3' : ''">
          <div class="flex justify-between gap-4">
            <dt class="text-slate-500">Contract</dt>
            <dd class="truncate text-right text-midnight">{{ contractTitle }}</dd>
          </div>
          <div class="flex justify-between gap-4">
            <dt class="text-slate-500">Extra fees</dt>
            <dd class="text-midnight">None</dd>
          </div>
          <div class="flex justify-between gap-4 font-semibold">
            <dt class="text-midnight">You pay</dt>
            <dd class="tabular-nums text-midnight">{{ money(item?.amount ?? 0) }} {{ currency }}</dd>
          </div>
        </dl>
      </div>

      <div class="px-6 py-5">
        <p v-if="tooSmall" class="mb-3 rounded-lg bg-rose-50 px-3 py-2 text-sm text-rose-700">
          Card payments must be at least $0.50.
        </p>
        <Button class="h-12 w-full rounded-xl text-[15px]" :disabled="busy || tooSmall" @click="pay">
          <span class="material-symbols-outlined text-[18px]" :class="busy ? 'animate-spin' : ''">{{ busy ? 'progress_activity' : 'lock' }}</span>
          {{ busy ? 'Opening checkout…' : `Pay ${money(item?.amount ?? 0)}` }}
        </Button>
        <p class="mt-3 text-center text-xs leading-relaxed text-slate-500">
          You'll finish on Stripe's secure checkout, then come back here.
          {{ providerFirstName }} is paid once the payment goes through.
        </p>
      </div>
    </DialogContent>
  </Dialog>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import ProviderBadge from '@/components/ProviderBadge.vue'
import { toast } from 'vue-sonner'
import type { Contract, ContractMilestone, TimeEntry } from '@/services/contracts'
import { paymentsService } from '@/services/payments'
import UserAvatar from '@/components/UserAvatar.vue'
import Button from '@/components/ui/Button.vue'
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@/components/ui/dialog'

export type PayItem =
  | { kind: 'fixed'; amount: number }
  | { kind: 'milestone'; amount: number; milestone: ContractMilestone }
  | { kind: 'hours'; amount: number; entries: TimeEntry[] }

const props = defineProps<{
  open: boolean
  contract: Contract
  item: PayItem | null
  providerAvatar?: string | null
}>()
const emit = defineEmits<{ 'update:open': [boolean] }>()

const busy = ref(false)

const currency = computed(() => (props.contract.currency || 'USD').toUpperCase())
const providerName = computed(() => props.contract.provider_name || 'the provider')
const providerFirstName = computed(() =>
  props.contract.provider_name ? props.contract.provider_name.split(' ')[0] : 'The provider',
)
const contractTitle = computed(() => props.contract.title || props.contract.job_title || 'Contract')
const tooSmall = computed(() => (props.item?.amount ?? 0) < 0.5)

const itemTitle = computed(() => {
  const it = props.item
  if (!it) return ''
  if (it.kind === 'milestone') return `Milestone: ${it.milestone.title}`
  if (it.kind === 'hours') {
    const hours = it.entries.reduce((s, e) => s + Number(e.hours ?? 0), 0)
    return `${hours.toLocaleString()} approved hour${hours === 1 ? '' : 's'} across ${it.entries.length} entr${it.entries.length === 1 ? 'y' : 'ies'}`
  }
  return 'Full contract amount'
})

function money(n: number) {
  return `$${n.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
}
function formatDay(d: string) {
  return new Date(`${d}T00:00:00`).toLocaleDateString(undefined, { month: 'short', day: 'numeric' })
}

async function pay() {
  const it = props.item
  const c = props.contract
  if (!it || busy.value) return
  busy.value = true
  const back = `${window.location.origin}/contracts/${c.id}`
  try {
    let url: string | undefined
    if (it.kind === 'hours') {
      const { data } = await paymentsService.createCheckoutSessionForTimeEntries({
        contract_id: c.id,
        success_url: `${back}?payment=success`,
        cancel_url: `${back}?payment=cancelled`,
      })
      url = data?.url
    } else {
      const { data: payment } = await paymentsService.create({
        contract: c.id,
        amount: it.amount,
        currency: c.currency || 'USD',
        payment_method: 'STRIPE',
        ...(it.kind === 'milestone'
          ? { milestone_id: it.milestone.id, description: `Payment for milestone: ${it.milestone.title}` }
          : { description: 'Full contract payment' }),
      })
      const { data } = await paymentsService.createCheckoutSession({
        payment_id: payment.id,
        success_url: `${back}?payment=success`,
        cancel_url: `${back}?payment=cancelled`,
      })
      url = data?.url
    }
    if (!url) throw new Error('no-url')
    window.location.href = url
  } catch (err: any) {
    toast.error(err.response?.data?.error ?? err.response?.data?.detail ?? 'Could not open checkout. Please try again.')
    busy.value = false
  }
}
</script>
