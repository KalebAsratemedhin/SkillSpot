<template>
  <Dialog :open="open" @update:open="(v: boolean) => emit('update:open', v)">
    <DialogContent class="sm:max-w-[420px]">
      <DialogHeader>
        <DialogTitle>Adjust photo</DialogTitle>
        <DialogDescription>Drag to reposition. Zoom to resize. The circle shows how it will appear.</DialogDescription>
      </DialogHeader>

      <!-- Stage -->
      <div class="flex justify-center">
        <div
          ref="stageRef"
          class="relative size-72 touch-none select-none overflow-hidden rounded-2xl bg-slate-900 outline-none focus-visible:ring-4 focus-visible:ring-amber/40"
          :class="dragging ? 'cursor-grabbing' : 'cursor-grab'"
          tabindex="0"
          role="application"
          aria-label="Photo crop area. Use arrow keys to move, plus and minus to zoom."
          @pointerdown="onPointerDown"
          @pointermove="onPointerMove"
          @pointerup="onPointerUp"
          @pointercancel="onPointerUp"
          @wheel.prevent="onWheel"
          @keydown="onKeydown"
        >
          <img
            v-if="src"
            :src="src"
            alt=""
            draggable="false"
            class="pointer-events-none absolute left-1/2 top-1/2 max-w-none"
            :style="imageStyle"
            @load="onImageLoad"
            @error="onImageError"
          />
          <!-- Circular guide: everything outside it is dimmed -->
          <div class="pointer-events-none absolute inset-0 rounded-full shadow-[0_0_0_9999px_rgba(5,8,26,0.55)] ring-2 ring-white/80" />
          <div v-if="!ready" class="absolute inset-0 flex items-center justify-center">
            <span class="material-symbols-outlined animate-spin text-3xl text-white/60">progress_activity</span>
          </div>
        </div>
      </div>

      <!-- Controls -->
      <div class="flex items-center gap-3">
        <button type="button" :class="iconBtn" aria-label="Zoom out" :disabled="!ready" @click="zoomBy(-0.2)">
          <span class="material-symbols-outlined text-[20px]">zoom_out</span>
        </button>
        <input
          v-model.number="zoom"
          type="range"
          :min="MIN_ZOOM"
          :max="MAX_ZOOM"
          step="0.01"
          class="h-1.5 flex-1 cursor-pointer accent-amber"
          aria-label="Zoom"
          :disabled="!ready"
          @input="clampOffset"
        />
        <button type="button" :class="iconBtn" aria-label="Zoom in" :disabled="!ready" @click="zoomBy(0.2)">
          <span class="material-symbols-outlined text-[20px]">zoom_in</span>
        </button>
        <span class="h-6 w-px bg-slate-200" />
        <button type="button" :class="iconBtn" aria-label="Rotate" title="Rotate 90°" :disabled="!ready" @click="rotate">
          <span class="material-symbols-outlined text-[20px]">rotate_right</span>
        </button>
        <button type="button" :class="iconBtn" aria-label="Reset" title="Reset" :disabled="!ready" @click="reset">
          <span class="material-symbols-outlined text-[20px]">restart_alt</span>
        </button>
      </div>

      <DialogFooter>
        <Button variant="outline" @click="emit('update:open', false)">Cancel</Button>
        <Button :loading="saving" :disabled="!ready" @click="confirm">Save photo</Button>
      </DialogFooter>
    </DialogContent>
  </Dialog>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { toast } from 'vue-sonner'
import Button from '@/components/ui/Button.vue'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog'

const props = defineProps<{
  open: boolean
  file: File | null
  /** Parent sets this while the upload runs. */
  saving?: boolean
}>()

const emit = defineEmits<{
  'update:open': [boolean]
  /** The cropped square image, ready to upload. */
  confirm: [File]
}>()

const STAGE = 288 // px, matches size-72
const OUTPUT = 512 // px, exported square
const MIN_ZOOM = 1
const MAX_ZOOM = 4

const iconBtn =
  'flex size-9 shrink-0 items-center justify-center rounded-lg text-slate-500 transition-colors hover:bg-slate-100 hover:text-midnight disabled:opacity-40'

const stageRef = ref<HTMLDivElement | null>(null)
const src = ref<string | null>(null)
const img = ref<HTMLImageElement | null>(null)
const ready = ref(false)

const natural = ref({ w: 0, h: 0 })
const zoom = ref(1)
const rotation = ref(0) // quarter turns
const offset = ref({ x: 0, y: 0 }) // image centre, px from stage centre

// Rotated image's footprint, then the scale at which it just covers the stage.
const rotatedSize = computed(() =>
  rotation.value % 2 ? { w: natural.value.h, h: natural.value.w } : { w: natural.value.w, h: natural.value.h },
)
const coverScale = computed(() => {
  const { w, h } = rotatedSize.value
  return w && h ? Math.max(STAGE / w, STAGE / h) : 1
})
const scale = computed(() => coverScale.value * zoom.value)

const imageStyle = computed(() => ({
  width: `${natural.value.w}px`,
  height: `${natural.value.h}px`,
  transform: `translate(-50%, -50%) translate(${offset.value.x}px, ${offset.value.y}px) rotate(${rotation.value * 90}deg) scale(${scale.value})`,
  transformOrigin: 'center',
}))

/** Keep the image covering the whole crop square. */
function clampOffset() {
  const maxX = Math.max(0, (rotatedSize.value.w * scale.value - STAGE) / 2)
  const maxY = Math.max(0, (rotatedSize.value.h * scale.value - STAGE) / 2)
  offset.value = {
    x: Math.min(maxX, Math.max(-maxX, offset.value.x)),
    y: Math.min(maxY, Math.max(-maxY, offset.value.y)),
  }
}

function setZoom(next: number) {
  zoom.value = Math.min(MAX_ZOOM, Math.max(MIN_ZOOM, next))
  clampOffset()
}
const zoomBy = (delta: number) => setZoom(zoom.value + delta)

function rotate() {
  rotation.value = (rotation.value + 1) % 4
  clampOffset()
}

function reset() {
  zoom.value = 1
  rotation.value = 0
  offset.value = { x: 0, y: 0 }
}

/* ---------- Loading ---------- */
function load(file: File | null) {
  if (src.value) URL.revokeObjectURL(src.value)
  ready.value = false
  img.value = null
  src.value = file ? URL.createObjectURL(file) : null
  reset()
}

function onImageLoad(e: Event) {
  const el = e.target as HTMLImageElement
  img.value = el
  natural.value = { w: el.naturalWidth, h: el.naturalHeight }
  ready.value = true
  stageRef.value?.focus()
}

function onImageError() {
  toast.error("That image couldn't be opened. Try a JPG or PNG.")
  emit('update:open', false)
}

watch(() => [props.open, props.file] as const, ([open, file]) => load(open ? file : null), { immediate: true })
onBeforeUnmount(() => load(null))

/* ---------- Drag & pinch (pointer events: mouse, pen and touch) ---------- */
const pointers = new Map<number, { x: number; y: number }>()
const dragging = ref(false)
let pinchStart: { dist: number; zoom: number } | null = null

function distance() {
  const [a, b] = [...pointers.values()]
  return Math.hypot(a.x - b.x, a.y - b.y)
}

function onPointerDown(e: PointerEvent) {
  if (!ready.value) return
  stageRef.value?.setPointerCapture(e.pointerId)
  pointers.set(e.pointerId, { x: e.clientX, y: e.clientY })
  dragging.value = true
  if (pointers.size === 2) pinchStart = { dist: distance(), zoom: zoom.value }
}

function onPointerMove(e: PointerEvent) {
  const prev = pointers.get(e.pointerId)
  if (!prev) return
  pointers.set(e.pointerId, { x: e.clientX, y: e.clientY })
  if (pointers.size === 2 && pinchStart) {
    setZoom(pinchStart.zoom * (distance() / pinchStart.dist))
    return
  }
  offset.value = { x: offset.value.x + e.clientX - prev.x, y: offset.value.y + e.clientY - prev.y }
  clampOffset()
}

function onPointerUp(e: PointerEvent) {
  pointers.delete(e.pointerId)
  if (pointers.size < 2) pinchStart = null
  dragging.value = pointers.size > 0
}

function onWheel(e: WheelEvent) {
  if (!ready.value) return
  setZoom(zoom.value * Math.exp(-e.deltaY * 0.0015))
}

function onKeydown(e: KeyboardEvent) {
  if (!ready.value) return
  const step = e.shiftKey ? 30 : 8
  const moves: Record<string, [number, number]> = {
    ArrowLeft: [-step, 0], ArrowRight: [step, 0], ArrowUp: [0, -step], ArrowDown: [0, step],
  }
  if (moves[e.key]) {
    const [dx, dy] = moves[e.key]
    offset.value = { x: offset.value.x + dx, y: offset.value.y + dy }
    clampOffset()
  } else if (e.key === '+' || e.key === '=') {
    zoomBy(0.1)
  } else if (e.key === '-') {
    zoomBy(-0.1)
  } else {
    return
  }
  e.preventDefault()
}

/* ---------- Export ---------- */
async function confirm() {
  if (!img.value) return
  const canvas = document.createElement('canvas')
  canvas.width = OUTPUT
  canvas.height = OUTPUT
  const ctx = canvas.getContext('2d')
  if (!ctx) return
  const k = OUTPUT / STAGE
  ctx.fillStyle = '#ffffff' // transparent PNGs would otherwise turn black as JPEG
  ctx.fillRect(0, 0, OUTPUT, OUTPUT)
  ctx.imageSmoothingQuality = 'high'
  // Same transform as the preview, scaled from stage to output pixels.
  ctx.translate(OUTPUT / 2 + offset.value.x * k, OUTPUT / 2 + offset.value.y * k)
  ctx.rotate((rotation.value * Math.PI) / 2)
  ctx.scale(scale.value * k, scale.value * k)
  ctx.drawImage(img.value, -natural.value.w / 2, -natural.value.h / 2)

  const blob = await new Promise<Blob | null>((resolve) => canvas.toBlob(resolve, 'image/jpeg', 0.9))
  if (!blob) {
    toast.error("Couldn't process the photo. Please try another image.")
    return
  }
  const base = (props.file?.name || 'avatar').replace(/\.[^.]+$/, '')
  emit('confirm', new File([blob], `${base}.jpg`, { type: 'image/jpeg' }))
}
</script>
