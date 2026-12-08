<template>
  <PopoverRoot v-model:open="open">
    <PopoverTrigger as-child :disabled="disabled">
      <button
        :id="id"
        type="button"
        :disabled="disabled"
        :aria-invalid="!!error || undefined"
        :class="cn(
          'group flex h-10 w-full items-center gap-2.5 rounded-lg border bg-white px-3 text-left text-sm transition-colors',
          'focus-visible:outline-none focus-visible:ring-4 focus-visible:ring-amber/20 disabled:cursor-not-allowed disabled:bg-slate-50 disabled:opacity-60',
          error ? 'border-red-400' : open ? 'border-midnight' : 'border-slate-200 hover:border-slate-300',
          props.class,
        )"
      >
        <span
          class="material-symbols-outlined text-[18px] transition-colors"
          :class="open ? 'text-amber-dark' : 'text-slate-400 group-hover:text-slate-500'"
        >calendar_month</span>
        <span class="min-w-0 flex-1 truncate" :class="selected ? 'font-medium text-midnight' : 'text-slate-400'">
          {{ selected ? display(selected) : placeholder }}
        </span>
        <span
          v-if="clearable && selected && !disabled"
          aria-hidden="true"
          title="Clear"
          class="material-symbols-outlined -mr-1 rounded-md p-0.5 text-[16px] text-slate-400 hover:bg-slate-100 hover:text-midnight"
          @click.stop="setValue(undefined)"
          @pointerdown.stop
        >close</span>
      </button>
    </PopoverTrigger>

    <PopoverPortal>
      <PopoverContent
        align="start"
        :side-offset="6"
        :collision-padding="12"
        class="z-[60] w-[19rem] rounded-2xl border border-slate-200 bg-white p-3 text-midnight shadow-[0_24px_48px_-16px_rgba(10,17,40,0.28)] popover-pop"
      >
        <CalendarRoot
          v-slot="{ weekDays, grid }"
          :model-value="selected"
          :placeholder="view"
          :min-value="minDate"
          :max-value="maxDate"
          :week-starts-on="1"
          weekday-format="short"
          fixed-weeks
          prevent-deselect
          initial-focus
          class="select-none"
          @update:model-value="(d) => setValue(d as DateValue | undefined)"
          @update:placeholder="(d) => (view = d as CalendarDate)"
        >
          <!-- Header: month/year toggles the quick picker -->
          <CalendarHeader class="mb-2 flex items-center justify-between gap-1">
            <button
              type="button"
              class="flex items-center gap-1 rounded-lg px-2 py-1.5 font-display text-[15px] font-bold tracking-[-0.01em] hover:bg-slate-100"
              :aria-expanded="picking"
              @click="picking = !picking"
            >
              {{ monthLabel(view) }}
              <span class="material-symbols-outlined text-[18px] text-slate-400 transition-transform" :class="picking ? 'rotate-180' : ''">expand_more</span>
            </button>
            <div v-if="!picking" class="flex items-center">
              <CalendarPrev :class="navBtn" aria-label="Previous month">
                <span class="material-symbols-outlined text-[20px]">chevron_left</span>
              </CalendarPrev>
              <CalendarNext :class="navBtn" aria-label="Next month">
                <span class="material-symbols-outlined text-[20px]">chevron_right</span>
              </CalendarNext>
            </div>
            <div v-else class="flex items-center">
              <button type="button" :class="navBtn" aria-label="Previous year" @click="shiftYear(-1)">
                <span class="material-symbols-outlined text-[20px]">chevron_left</span>
              </button>
              <span class="w-12 text-center text-sm font-semibold tabular-nums">{{ view.year }}</span>
              <button type="button" :class="navBtn" aria-label="Next year" @click="shiftYear(1)">
                <span class="material-symbols-outlined text-[20px]">chevron_right</span>
              </button>
            </div>
          </CalendarHeader>

          <!-- Quick month picker -->
          <div v-if="picking" class="grid grid-cols-3 gap-1.5 py-1">
            <button
              v-for="m in 12"
              :key="m"
              type="button"
              :disabled="!monthAllowed(view.year, m)"
              class="h-11 rounded-lg text-sm font-medium transition-colors disabled:cursor-not-allowed disabled:text-slate-300"
              :class="m === view.month
                ? 'bg-midnight text-white'
                : m === today.month && view.year === today.year
                  ? 'text-amber-dark ring-1 ring-inset ring-amber/40 hover:bg-amber/10'
                  : 'text-slate-700 hover:bg-slate-100'"
              @click="pickMonth(m)"
            >{{ shortMonth(m) }}</button>
          </div>

          <!-- Day grid -->
          <template v-else>
            <CalendarGrid v-for="month in grid" :key="month.value.toString()" class="w-full border-collapse">
              <CalendarGridHead>
                <CalendarGridRow class="grid grid-cols-7">
                  <CalendarHeadCell
                    v-for="day in weekDays"
                    :key="day"
                    class="pb-1.5 text-center text-[11px] font-semibold uppercase tracking-wide text-slate-400"
                  >{{ day.slice(0, 2) }}</CalendarHeadCell>
                </CalendarGridRow>
              </CalendarGridHead>
              <CalendarGridBody class="grid gap-y-0.5">
                <CalendarGridRow v-for="(week, i) in month.rows" :key="i" class="grid grid-cols-7">
                  <CalendarCell v-for="date in week" :key="date.toString()" :date="date" class="relative flex justify-center p-0">
                    <CalendarCellTrigger
                      :day="date"
                      :month="month.value"
                      class="relative flex size-9 items-center justify-center rounded-full text-sm tabular-nums text-slate-700 outline-none transition-colors
                        hover:bg-slate-100
                        focus-visible:ring-2 focus-visible:ring-amber/50
                        data-[outside-view]:text-slate-300
                        data-[today]:font-bold data-[today]:text-amber-dark
                        data-[today]:after:absolute data-[today]:after:bottom-1 data-[today]:after:size-1 data-[today]:after:rounded-full data-[today]:after:bg-amber
                        data-[selected]:!bg-midnight data-[selected]:!text-white data-[selected]:font-semibold data-[selected]:after:!bg-amber
                        data-[disabled]:cursor-not-allowed data-[disabled]:text-slate-300 data-[disabled]:line-through data-[disabled]:hover:bg-transparent
                        data-[unavailable]:text-slate-300"
                    />
                  </CalendarCell>
                </CalendarGridRow>
              </CalendarGridBody>
            </CalendarGrid>
          </template>

          <!-- Footer -->
          <div class="mt-2 flex items-center justify-between border-t border-slate-100 pt-2.5">
            <button
              type="button"
              class="rounded-lg px-2.5 py-1.5 text-xs font-semibold text-midnight hover:bg-slate-100 disabled:cursor-not-allowed disabled:text-slate-300 disabled:hover:bg-transparent"
              :disabled="!inRange(today)"
              @click="setValue(today)"
            >Today</button>
            <button
              v-if="clearable && selected"
              type="button"
              class="rounded-lg px-2.5 py-1.5 text-xs font-semibold text-slate-500 hover:bg-slate-100 hover:text-midnight"
              @click="setValue(undefined)"
            >Clear</button>
          </div>
        </CalendarRoot>
      </PopoverContent>
    </PopoverPortal>
  </PopoverRoot>
</template>

<script setup lang="ts">
import { computed, ref, shallowRef, watch } from 'vue'
import {
  CalendarCell,
  CalendarCellTrigger,
  CalendarGrid,
  CalendarGridBody,
  CalendarGridHead,
  CalendarGridRow,
  CalendarHeadCell,
  CalendarHeader,
  CalendarNext,
  CalendarPrev,
  CalendarRoot,
  PopoverContent,
  PopoverPortal,
  PopoverRoot,
  PopoverTrigger,
} from 'radix-vue'
import {
  type CalendarDate,
  type DateValue,
  getLocalTimeZone,
  parseDate,
  today as todayIn,
} from '@internationalized/date'
import { cn } from '@/lib/utils'

/**
 * App-wide date field. v-model is an ISO date string (YYYY-MM-DD) or '' — the same
 * shape the API and the old <input type="date"> used, so forms need no changes.
 */
const props = withDefaults(
  defineProps<{
    modelValue?: string | null
    /** Earliest selectable date, YYYY-MM-DD. */
    min?: string | null
    /** Latest selectable date, YYYY-MM-DD. */
    max?: string | null
    placeholder?: string
    disabled?: boolean
    clearable?: boolean
    error?: string
    id?: string
    class?: string
  }>(),
  { placeholder: 'Pick a date', clearable: true, disabled: false },
)

const emit = defineEmits<{ 'update:modelValue': [value: string] }>()

const navBtn =
  'flex size-8 items-center justify-center rounded-lg text-slate-500 transition-colors hover:bg-slate-100 hover:text-midnight data-[disabled]:pointer-events-none data-[disabled]:opacity-30'

const open = ref(false)
const picking = ref(false)
const today = todayIn(getLocalTimeZone())

function parse(v?: string | null): CalendarDate | undefined {
  if (!v) return undefined
  try {
    return parseDate(v.slice(0, 10))
  } catch {
    return undefined
  }
}

const selected = computed(() => parse(props.modelValue))
const minDate = computed(() => parse(props.min))
const maxDate = computed(() => parse(props.max))

/** The month on screen. Opens on the selected date, else today (kept within min/max). */
const view = shallowRef<CalendarDate>(selected.value ?? today)
watch(open, (isOpen) => {
  if (!isOpen) return
  picking.value = false
  let start = selected.value ?? today
  if (minDate.value && start.compare(minDate.value) < 0) start = minDate.value
  if (maxDate.value && start.compare(maxDate.value) > 0) start = maxDate.value
  view.value = start
})

function inRange(d: DateValue) {
  return !(minDate.value && d.compare(minDate.value) < 0) && !(maxDate.value && d.compare(maxDate.value) > 0)
}

function monthAllowed(year: number, month: number) {
  const first = view.value.set({ year, month, day: 1 })
  const last = first.add({ months: 1 }).subtract({ days: 1 })
  return !(minDate.value && last.compare(minDate.value) < 0) && !(maxDate.value && first.compare(maxDate.value) > 0)
}

function setValue(d?: DateValue) {
  emit('update:modelValue', d ? d.toString().slice(0, 10) : '')
  open.value = false
}

function shiftYear(delta: number) {
  view.value = view.value.add({ years: delta })
}

function pickMonth(m: number) {
  view.value = view.value.set({ month: m })
  picking.value = false
}

const tz = getLocalTimeZone()
const fmtDisplay = new Intl.DateTimeFormat(undefined, { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric' })
const fmtMonth = new Intl.DateTimeFormat(undefined, { month: 'long', year: 'numeric' })
const fmtShortMonth = new Intl.DateTimeFormat(undefined, { month: 'short' })

const display = (d: DateValue) => fmtDisplay.format(d.toDate(tz))
const monthLabel = (d: DateValue) => fmtMonth.format(d.toDate(tz))
const shortMonth = (m: number) => fmtShortMonth.format(new Date(2000, m - 1, 1))
</script>
