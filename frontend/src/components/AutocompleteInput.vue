<template>
  <div ref="rootRef" class="relative" :class="$attrs.class as string">
    <label class="flex h-full items-center gap-2.5" :class="inputWrapperClass">
      <span v-if="icon" class="material-symbols-outlined text-slate-400 text-xl shrink-0">{{ icon }}</span>
      <input
        ref="inputRef"
        :value="modelValue"
        type="text"
        role="combobox"
        autocomplete="off"
        :aria-expanded="isOpen"
        :aria-controls="listId"
        :aria-activedescendant="activeIndex >= 0 ? `${listId}-${activeIndex}` : undefined"
        class="w-full min-w-0 bg-transparent outline-none text-midnight placeholder:text-slate-400"
        :class="inputClass"
        :placeholder="placeholder"
        @input="onInput"
        @focus="onFocus"
        @keydown.down.prevent="move(1)"
        @keydown.up.prevent="move(-1)"
        @keydown.enter="onEnter"
        @keydown.esc="close"
        @keydown.tab="close"
      />
      <span v-if="loading" class="material-symbols-outlined animate-spin text-slate-300 text-lg shrink-0">progress_activity</span>
      <button
        v-else-if="clearable && modelValue"
        type="button"
        class="size-6 shrink-0 rounded-md flex items-center justify-center text-slate-400 hover:bg-slate-100 hover:text-midnight"
        aria-label="Clear"
        @click.prevent="clear"
      >
        <span class="material-symbols-outlined text-[18px]">close</span>
      </button>
    </label>

    <ul
      v-if="isOpen"
      :id="listId"
      role="listbox"
      class="absolute left-0 right-0 top-full z-40 mt-1.5 max-h-72 overflow-y-auto overscroll-contain rounded-lg border border-slate-200 bg-white py-1 shadow-lg"
      :class="listClass"
      @mousedown.prevent
    >
      <template v-for="(s, i) in suggestions" :key="s.id">
        <li
          v-if="s.group && s.group !== suggestions[i - 1]?.group"
          class="px-3 pt-2 pb-1 text-[11px] font-semibold text-slate-400"
          role="presentation"
        >
          {{ s.group }}
        </li>
        <li
          :id="`${listId}-${i}`"
          role="option"
          :aria-selected="i === activeIndex"
          class="flex cursor-pointer items-center gap-2.5 px-3 py-2 text-sm"
          :class="i === activeIndex ? 'bg-slate-100' : ''"
          @mouseenter="activeIndex = i"
          @click="choose(s)"
        >
          <span v-if="s.icon" class="material-symbols-outlined text-[18px] text-slate-400 shrink-0">{{ s.icon }}</span>
          <span class="min-w-0 flex-1">
            <span class="block truncate text-midnight" v-html="highlight(s.label)" />
            <span v-if="s.sublabel" class="block truncate text-xs text-slate-500">{{ s.sublabel }}</span>
          </span>
          <span v-if="s.selected" class="material-symbols-outlined text-[18px] text-amber shrink-0">check</span>
        </li>
      </template>
    </ul>
  </div>
</template>

<script setup lang="ts">
import { computed, nextTick, ref, watch } from 'vue'
import { onClickOutside } from '@vueuse/core'

export interface Suggestion {
  id: string
  label: string
  sublabel?: string
  icon?: string
  /** Consecutive suggestions with the same group get one heading. */
  group?: string
  selected?: boolean
  /** Anything the parent needs back on select. */
  data?: unknown
}

const props = withDefaults(
  defineProps<{
    modelValue: string
    suggestions: Suggestion[]
    placeholder?: string
    icon?: string
    loading?: boolean
    clearable?: boolean
    /** Show suggestions on focus even before typing (for pick-from-list fields). */
    openOnFocus?: boolean
    inputClass?: string
    inputWrapperClass?: string
    listClass?: string
  }>(),
  { placeholder: '', loading: false, clearable: false, openOnFocus: false },
)

const emit = defineEmits<{
  'update:modelValue': [value: string]
  select: [suggestion: Suggestion]
  /** Enter pressed with no suggestion highlighted. */
  submit: []
  clear: []
  /** List dismissed (click outside, Esc, Tab or after a pick). */
  close: []
}>()

defineOptions({ inheritAttrs: false })

const listId = `ac-${Math.random().toString(36).slice(2, 9)}`
const rootRef = ref<HTMLElement | null>(null)
const inputRef = ref<HTMLInputElement | null>(null)
const open = ref(false)
const activeIndex = ref(-1)

const isOpen = computed(() => open.value && props.suggestions.length > 0)

onClickOutside(rootRef, () => close())

watch(
  () => props.suggestions,
  () => {
    activeIndex.value = -1
  },
)

function onInput(e: Event) {
  emit('update:modelValue', (e.target as HTMLInputElement).value)
  open.value = true
}

function onFocus() {
  if (props.openOnFocus || props.modelValue.trim()) open.value = true
}

function close() {
  open.value = false
  activeIndex.value = -1
  emit('close')
}

function move(delta: number) {
  if (!open.value) {
    open.value = true
    return
  }
  const n = props.suggestions.length
  if (!n) return
  activeIndex.value = (activeIndex.value + delta + n) % n
  void nextTick(() => {
    document.getElementById(`${listId}-${activeIndex.value}`)?.scrollIntoView({ block: 'nearest' })
  })
}

function onEnter(e: KeyboardEvent) {
  if (isOpen.value && activeIndex.value >= 0) {
    e.preventDefault()
    choose(props.suggestions[activeIndex.value])
    return
  }
  close()
  emit('submit')
}

function choose(s: Suggestion) {
  emit('select', s)
  close()
}

function clear() {
  emit('update:modelValue', '')
  emit('clear')
  inputRef.value?.focus()
}

function escapeHtml(text: string) {
  return text.replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!)
}

/** Bold the part of the label that matches what the user typed. */
function highlight(label: string) {
  const q = props.modelValue.trim()
  const safe = escapeHtml(label)
  if (!q) return safe
  const idx = label.toLowerCase().indexOf(q.toLowerCase())
  if (idx < 0) return safe
  return (
    escapeHtml(label.slice(0, idx)) +
    `<strong class="font-semibold">${escapeHtml(label.slice(idx, idx + q.length))}</strong>` +
    escapeHtml(label.slice(idx + q.length))
  )
}

defineExpose({ focus: () => inputRef.value?.focus(), close })
</script>
