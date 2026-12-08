<template>
  <Dialog :open="open" @update:open="(v: boolean) => emit('update:open', v)">
    <DialogContent class="gap-0 overflow-hidden p-0 sm:max-w-[480px]">
      <!-- Who you're reviewing -->
      <div class="relative bg-ink px-6 pb-6 pt-7 text-white">
        <div class="pointer-events-none absolute inset-0 hero-grid opacity-60" />
        <div class="relative flex items-center gap-4">
          <UserAvatar
            :src="counterpartAvatar"
            :name="counterpartName"
            size-class="size-14"
            rounded-class="rounded-full"
            fallback-class="bg-white/10 text-white"
            text-class="text-base font-bold"
            class="ring-2 ring-white/15"
          />
          <div class="min-w-0">
            <p class="font-mono text-[11px] uppercase tracking-[0.18em] text-amber">
              {{ isRatingProvider ? 'Review your provider' : 'Review your client' }}
            </p>
            <DialogTitle class="mt-1 truncate font-display text-xl font-bold tracking-[-0.02em] text-white">
              {{ counterpartName }}
            </DialogTitle>
            <DialogDescription class="mt-0.5 truncate text-sm text-slate-400">
              {{ contractTitle }}
            </DialogDescription>
          </div>
        </div>
      </div>

      <form class="space-y-6 px-6 py-6" @submit.prevent="submit">
        <!-- Stars -->
        <div class="text-center">
          <p class="text-sm font-semibold text-midnight">{{ question }}</p>
          <div
            class="mt-3 inline-flex gap-1"
            role="radiogroup"
            aria-label="Rating"
            @mouseleave="hover = 0"
            @keydown="onStarsKey"
          >
            <button
              v-for="i in 5"
              :key="i"
              type="button"
              role="radio"
              :aria-checked="score === i"
              :aria-label="`${i} star${i > 1 ? 's' : ''}: ${LABELS[i - 1]}`"
              :tabindex="(score || 1) === i ? 0 : -1"
              class="group rounded-lg p-1 outline-none transition-transform focus-visible:ring-2 focus-visible:ring-amber/50 active:scale-90"
              @mouseenter="hover = i"
              @click="score = i"
            >
              <span
                class="material-symbols-outlined text-[40px] leading-none transition-[color,transform] duration-150"
                :class="i <= shown ? 'icon-fill scale-110 text-amber' : 'text-slate-300 group-hover:text-slate-400'"
              >star</span>
            </button>
          </div>
          <p class="mt-1 h-5 text-sm font-semibold transition-colors" :class="shown ? TONES[shown - 1] : 'text-slate-400'">
            {{ shown ? LABELS[shown - 1] : 'Tap a star to rate' }}
          </p>
        </div>

        <!-- Highlights -->
        <div v-if="score">
          <p class="text-xs font-semibold text-slate-500">{{ score >= 4 ? 'What stood out?' : 'What could be better?' }} <span class="font-normal text-slate-400">(optional)</span></p>
          <div class="mt-2 flex flex-wrap gap-2">
            <button
              v-for="h in highlights"
              :key="h"
              type="button"
              :aria-pressed="picked.has(h)"
              class="inline-flex items-center gap-1 rounded-full border px-3 py-1.5 text-xs font-medium transition-colors"
              :class="picked.has(h)
                ? 'border-midnight bg-midnight text-white'
                : 'border-slate-200 bg-white text-slate-600 hover:border-slate-300 hover:text-midnight'"
              @click="toggle(h)"
            >
              <span v-if="picked.has(h)" class="material-symbols-outlined text-[14px]">check</span>
              {{ h }}
            </button>
          </div>
        </div>

        <!-- Comment -->
        <div>
          <label for="review-comment" class="text-xs font-semibold text-slate-500">
            Your review <span class="font-normal text-slate-400">(optional)</span>
          </label>
          <textarea
            id="review-comment"
            v-model="comment"
            :maxlength="MAX"
            rows="4"
            class="mt-2 w-full resize-none rounded-xl border border-slate-200 bg-white p-3 text-sm text-midnight placeholder:text-slate-400 focus:border-midnight focus:outline-none focus:ring-4 focus:ring-amber/20"
            :placeholder="placeholder"
          />
          <div class="mt-1.5 flex items-start justify-between gap-4 text-xs text-slate-400">
            <p class="flex items-start gap-1.5">
              <span class="material-symbols-outlined text-[15px]">visibility</span>
              <span>
                Shown on {{ firstName }}'s profile<template v-if="isRatingProvider"> and counts toward their badge</template>.
              </span>
            </p>
            <span class="shrink-0 tabular-nums" :class="comment.length > MAX - 50 ? 'text-amber-dark' : ''">{{ comment.length }}/{{ MAX }}</span>
          </div>
        </div>

        <div class="flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
          <Button type="button" variant="outline" class="h-11 rounded-lg" @click="emit('update:open', false)">Not now</Button>
          <Button type="submit" class="h-11 rounded-lg px-6" :loading="submitting" :disabled="!score">
            Submit review
          </Button>
        </div>
      </form>
    </DialogContent>
  </Dialog>
</template>

<script setup lang="ts">
import { computed, reactive, ref, watch } from 'vue'
import type { RatingType } from '@/services/ratings'
import UserAvatar from '@/components/UserAvatar.vue'
import Button from '@/components/ui/Button.vue'
import { Dialog, DialogContent, DialogDescription, DialogTitle } from '@/components/ui/dialog'

const props = defineProps<{
  open: boolean
  /** CLIENT_TO_PROVIDER: the client reviews the provider; PROVIDER_TO_CLIENT: the reverse. */
  type: RatingType
  counterpartName: string
  counterpartAvatar?: string | null
  contractTitle: string
  submitting?: boolean
}>()

const emit = defineEmits<{
  'update:open': [boolean]
  submit: [{ score: number; comment: string }]
}>()

const MAX = 1000
const LABELS = ['Poor', 'Fair', 'Good', 'Great', 'Excellent']
const TONES = ['text-red-500', 'text-orange-500', 'text-amber-dark', 'text-emerald-600', 'text-emerald-600']

const HIGHLIGHTS = {
  provider: {
    good: ['Quality work', 'Finished on time', 'Clear communication', 'Professional', 'Fair price', 'Would hire again'],
    bad: ['Quality issues', 'Missed deadlines', 'Hard to reach', 'Over budget', 'Unprofessional'],
  },
  client: {
    good: ['Clear requirements', 'Paid promptly', 'Responsive', 'Respectful', 'Fair expectations', 'Would work again'],
    bad: ['Unclear requirements', 'Slow to pay', 'Hard to reach', 'Changing scope', 'Unrealistic expectations'],
  },
} as const

const score = ref(0)
const hover = ref(0)
const comment = ref('')
const picked = reactive(new Set<string>())

const isRatingProvider = computed(() => props.type === 'CLIENT_TO_PROVIDER')
const firstName = computed(() => props.counterpartName.split(' ')[0] || 'their')
const shown = computed(() => hover.value || score.value)
const question = computed(() =>
  isRatingProvider.value ? `How was working with ${firstName.value}?` : `How was ${firstName.value} as a client?`,
)
const highlights = computed(() => {
  const set = HIGHLIGHTS[isRatingProvider.value ? 'provider' : 'client']
  return score.value >= 4 ? set.good : score.value ? set.bad : []
})
const placeholder = computed(() => {
  if (!score.value) return 'Pick a rating first, then tell others what it was like.'
  if (score.value >= 4) return `What made ${firstName.value} great to work with?`
  return 'What happened, and what could have gone better?'
})

// Switching between a good and a bad score changes the highlight set.
watch(() => score.value >= 4, () => picked.clear())

// Fresh form each time it opens.
watch(
  () => props.open,
  (isOpen) => {
    if (!isOpen) return
    score.value = 0
    hover.value = 0
    comment.value = ''
    picked.clear()
  },
)

function toggle(h: string) {
  if (picked.has(h)) picked.delete(h)
  else picked.add(h)
}

function onStarsKey(e: KeyboardEvent) {
  if (['ArrowRight', 'ArrowUp'].includes(e.key)) score.value = Math.min(5, score.value + 1)
  else if (['ArrowLeft', 'ArrowDown'].includes(e.key)) score.value = Math.max(1, score.value - 1)
  else return
  e.preventDefault()
  ;(e.currentTarget as HTMLElement).querySelectorAll<HTMLElement>('[role=radio]')[score.value - 1]?.focus()
}

/** Highlights lead the review text, e.g. "Quality work · Finished on time. Great job on…" */
function submit() {
  if (!score.value) return
  const tags = highlights.value.filter((h) => picked.has(h)).join(' · ')
  const text = comment.value.trim()
  emit('submit', { score: score.value, comment: [tags && `${tags}.`, text].filter(Boolean).join(' ').slice(0, MAX) })
}
</script>
