<template>
  <section
    ref="heroRef"
    class="relative isolate flex min-h-[calc(100svh-4rem)] items-center overflow-hidden bg-ink text-white"
    @mousemove="onMove"
  >
    <!-- Aurora -->
    <div class="pointer-events-none absolute inset-0 -z-10">
      <motion.div
        class="absolute -left-40 -top-40 size-[620px] rounded-full bg-amber/30 blur-[140px] will-change-transform"
        :animate="{ x: [0, 140, -40, 0], y: [0, 90, 160, 0], scale: [1, 1.2, 0.9, 1] }"
        :transition="{ duration: 20, repeat: Infinity, ease: 'easeInOut' }"
      />
      <motion.div
        class="absolute -right-32 top-10 size-[560px] rounded-full bg-orange-500/15 blur-[140px] will-change-transform"
        :animate="{ x: [0, -120, 60, 0], y: [0, 120, -40, 0], scale: [1, 0.85, 1.15, 1] }"
        :transition="{ duration: 24, repeat: Infinity, ease: 'easeInOut' }"
      />
      <motion.div
        class="absolute bottom-[-220px] left-1/3 size-[520px] rounded-full bg-orange-600/20 blur-[150px] will-change-transform"
        :animate="{ x: [0, 100, -120, 0], y: [0, -80, 20, 0] }"
        :transition="{ duration: 26, repeat: Infinity, ease: 'easeInOut' }"
      />
      <div class="hero-grid absolute inset-0" />
      <motion.div class="absolute inset-0" :style="{ background: spotlight }" />
      <div class="noise absolute inset-0" />
    </div>

    <motion.div
      class="relative z-10 mx-auto grid w-full max-w-[1400px] grid-cols-1 items-center gap-16 px-6 pb-28 pt-16 lg:grid-cols-12 lg:pt-20"
      :style="{ y: contentY, opacity: contentOpacity, scale: contentScale }"
    >
      <!-- Copy -->
      <div class="flex flex-col gap-8 lg:col-span-7">

        <h1 class="font-display text-[clamp(2.75rem,5.6vw,5.5rem)] font-bold leading-[0.95] tracking-[-0.04em]">
          <span class="block">
            <motion.span
              v-for="(word, i) in line1"
              :key="word"
              class="mr-[0.22em] inline-block"
              :initial="{ opacity: 0, y: 60, rotateX: -60, filter: 'blur(12px)' }"
              :animate="{ opacity: 1, y: 0, rotateX: 0, filter: 'blur(0px)' }"
              :transition="{ duration: 0.9, delay: 0.15 + i * 0.08, ease: [0.16, 1, 0.3, 1] }"
            >{{ word }}</motion.span>
          </span>
          <span class="relative block h-[1.1em] overflow-hidden pb-[0.1em]">
            <AnimatePresence mode="wait">
              <motion.span
                :key="trades[tradeIndex]"
                class="text-gradient-amber font-serif-accent absolute left-0 top-0 inline-block whitespace-nowrap pr-4 italic font-normal tracking-[-0.02em]"
                :initial="{ y: '100%', opacity: 0, filter: 'blur(8px)' }"
                :animate="{ y: '0%', opacity: 1, filter: 'blur(0px)' }"
                :exit="{ y: '-100%', opacity: 0, filter: 'blur(8px)' }"
                :transition="{ duration: 0.55, ease: [0.16, 1, 0.3, 1] }"
              >{{ trades[tradeIndex] }}</motion.span>
            </AnimatePresence>
          </span>
          <span class="block">
            <motion.span
              v-for="(word, i) in line3"
              :key="word"
              class="mr-[0.22em] inline-block"
              :initial="{ opacity: 0, y: 60, filter: 'blur(12px)' }"
              :animate="{ opacity: 1, y: 0, filter: 'blur(0px)' }"
              :transition="{ duration: 0.9, delay: 0.5 + i * 0.08, ease: [0.16, 1, 0.3, 1] }"
            >{{ word }}</motion.span>
          </span>
        </h1>

        <motion.p
          class="max-w-[560px] text-lg leading-relaxed text-slate-400 md:text-xl"
          :initial="{ opacity: 0, y: 20 }"
          :animate="{ opacity: 1, y: 0 }"
          :transition="{ duration: 0.8, delay: 0.75 }"
        >
          From high-voltage electrical work to master carpentry: post a job, sign a clear contract, chat in real time and
          pay securely. All in one place.
        </motion.p>

        <motion.div
          class="flex flex-wrap items-center gap-4"
          :initial="{ opacity: 0, y: 20 }"
          :animate="{ opacity: 1, y: 0 }"
          :transition="{ duration: 0.8, delay: 0.9 }"
        >
          <MagneticButton>
            <router-link
              to="/browse"
              class="btn-shine group relative inline-flex h-14 items-center gap-3 overflow-hidden rounded-full bg-amber px-8 text-base font-bold text-midnight shadow-[0_0_40px_-8px_rgba(245,158,11,0.8)] transition-shadow hover:shadow-[0_0_60px_-4px_rgba(245,158,11,0.9)]"
            >
              Browse professionals
              <span class="material-symbols-outlined transition-transform duration-300 group-hover:translate-x-1">arrow_forward</span>
            </router-link>
          </MagneticButton>
          <MagneticButton>
            <router-link
              to="/jobs/create"
              class="inline-flex h-14 items-center gap-2 rounded-full border border-white/15 bg-white/5 px-8 text-base font-semibold text-white backdrop-blur-md transition-colors hover:border-white/30 hover:bg-white/10"
            >
              <span class="material-symbols-outlined text-amber">add_circle</span>
              Post a job
            </router-link>
          </MagneticButton>
        </motion.div>

        <div class="flex items-center gap-5 pt-2">
          <div class="flex -space-x-3">
            <motion.img
              v-for="(src, i) in avatars"
              :key="src"
              :src="src"
              alt=""
              class="size-11 rounded-full border-2 border-ink object-cover"
              :initial="{ opacity: 0, scale: 0, x: -10 }"
              :animate="{ opacity: 1, scale: 1, x: 0 }"
              :transition="{ type: 'spring', stiffness: 300, damping: 18, delay: 1.05 + i * 0.1 }"
            />
            <motion.div
              class="flex size-11 items-center justify-center rounded-full border-2 border-ink bg-amber text-xs font-black text-midnight"
              :initial="{ opacity: 0, scale: 0 }"
              :animate="{ opacity: 1, scale: 1 }"
              :transition="{ type: 'spring', stiffness: 300, damping: 18, delay: 1.45 }"
            >25k+</motion.div>
          </div>
          <div class="flex flex-col gap-0.5">
            <div class="flex text-amber">
              <motion.span
                v-for="s in 5"
                :key="s"
                class="material-symbols-outlined icon-fill text-lg"
                :initial="{ opacity: 0, scale: 0, rotate: -90 }"
                :animate="{ opacity: 1, scale: 1, rotate: 0 }"
                :transition="{ type: 'spring', stiffness: 400, damping: 15, delay: 1.3 + s * 0.07 }"
              >star</motion.span>
            </div>
            <motion.p
              class="text-sm text-slate-400"
              :initial="{ opacity: 0 }"
              :animate="{ opacity: 1 }"
              :transition="{ delay: 1.6 }"
            >Loved by <span class="font-semibold text-white">25,000+</span> happy clients</motion.p>
          </div>
        </div>
      </div>

      <!-- Visual -->
      <motion.div
        class="relative hidden h-[560px] md:block lg:col-span-5"
        :initial="{ opacity: 0, scale: 0.9, rotate: 4 }"
        :animate="{ opacity: 1, scale: 1, rotate: 0 }"
        :transition="{ duration: 1.2, delay: 0.3, ease: [0.16, 1, 0.3, 1] }"
      >
        <TiltCard :max="10" class="h-full w-full">
          <!-- Main image -->
          <motion.div
            class="absolute left-[8%] top-[4%] h-[72%] w-[62%] overflow-hidden rounded-[2rem] border border-white/15 shadow-[0_40px_80px_-20px_rgba(0,0,0,0.8)]"
            :style="{ z: 20 }"
            :animate="{ y: [0, -10, 0] }"
            :transition="{ duration: 7, repeat: Infinity, ease: 'easeInOut' }"
          >
            <img src="https://images.unsplash.com/photo-1621905251189-08b45d6a269e?w=700&q=80" alt="Electrician at work" class="h-full w-full object-cover" />
            <div class="absolute inset-0 bg-gradient-to-t from-ink/80 via-transparent to-transparent" />
            <div class="glass absolute left-4 top-4 flex items-center gap-2 rounded-full py-1.5 pl-2 pr-4">
              <span class="flex size-7 items-center justify-center rounded-full bg-amber text-midnight">
                <span class="material-symbols-outlined icon-fill text-base">bolt</span>
              </span>
              <span class="text-sm font-semibold">Electrical Excellence</span>
            </div>
          </motion.div>

          <!-- Secondary image -->
          <motion.div
            class="absolute bottom-[2%] right-[2%] h-[52%] w-[46%] overflow-hidden rounded-[1.75rem] border border-white/15 shadow-[0_40px_80px_-20px_rgba(0,0,0,0.8)]"
            :style="{ z: 60 }"
            :animate="{ y: [0, 12, 0] }"
            :transition="{ duration: 8, repeat: Infinity, ease: 'easeInOut', delay: 0.5 }"
          >
            <img src="https://images.unsplash.com/photo-1607472586893-edb57bdc0e39?w=500&q=80" alt="Plumber at work" class="h-full w-full object-cover" />
            <div class="absolute inset-x-3 bottom-3 rounded-xl bg-amber px-3 py-2 text-midnight">
              <p class="text-sm font-black">Expert Plumbing</p>
              <p class="text-xs font-semibold opacity-80">Licensed &amp; insured</p>
            </div>
          </motion.div>

          <!-- Floating chip: contract -->
          <motion.div
            class="glass absolute -left-6 top-[40%] flex items-center gap-3 rounded-2xl px-4 py-3"
            :style="{ z: 90 }"
            :initial="{ opacity: 0, x: -40 }"
            :animate="{ opacity: 1, x: 0, y: [0, -8, 0] }"
            :transition="{ opacity: { delay: 1.2 }, x: { delay: 1.2, type: 'spring' }, y: { duration: 5, repeat: Infinity, ease: 'easeInOut' } }"
          >
            <div class="flex size-10 items-center justify-center rounded-full bg-emerald-500/20">
              <svg viewBox="0 0 24 24" class="size-5 text-emerald-400" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
                <motion.path
                  d="M5 12.5l4.5 4.5L19 7"
                  :initial="{ pathLength: 0 }"
                  :animate="{ pathLength: 1 }"
                  :transition="{ duration: 0.6, delay: 1.6, ease: 'easeOut' }"
                />
              </svg>
            </div>
            <div>
              <p class="text-sm font-bold">Contract signed</p>
              <p class="text-xs text-slate-400">Kitchen rewiring · just now</p>
            </div>
          </motion.div>

          <!-- Floating chip: payment -->
          <motion.div
            class="glass absolute right-0 top-[6%] rounded-2xl px-4 py-3"
            :style="{ z: 110 }"
            :initial="{ opacity: 0, y: -30 }"
            :animate="{ opacity: 1, y: [0, 10, 0] }"
            :transition="{ opacity: { delay: 1.4 }, y: { duration: 6, repeat: Infinity, ease: 'easeInOut' } }"
          >
            <p class="text-xs uppercase tracking-wider text-slate-400">Payment released</p>
            <p class="font-display text-2xl font-bold text-amber">$<AnimatedCounter :value="480" :decimals="2" :duration="1.8" /></p>
            <div class="mt-2 h-1.5 w-36 overflow-hidden rounded-full bg-white/10">
              <motion.div
                class="h-full rounded-full bg-gradient-to-r from-amber to-orange-500"
                :initial="{ width: '0%' }"
                :animate="{ width: '100%' }"
                :transition="{ duration: 1.8, delay: 1.6, ease: [0.16, 1, 0.3, 1] }"
              />
            </div>
          </motion.div>

          <!-- Floating chip: rating -->
          <motion.div
            class="glass absolute bottom-[8%] left-[4%] flex items-center gap-3 rounded-2xl px-4 py-3"
            :style="{ z: 80 }"
            :initial="{ opacity: 0, scale: 0.6 }"
            :animate="{ opacity: 1, scale: 1, y: [0, -6, 0] }"
            :transition="{ opacity: { delay: 1.7 }, scale: { delay: 1.7, type: 'spring' }, y: { duration: 4.5, repeat: Infinity, ease: 'easeInOut' } }"
          >
            <span class="font-display text-3xl font-bold">4.9</span>
            <div>
              <div class="flex text-amber">
                <span v-for="s in 5" :key="s" class="material-symbols-outlined icon-fill text-sm">star</span>
              </div>
              <p class="text-xs text-slate-400">avg. pro rating</p>
            </div>
          </motion.div>
        </TiltCard>
      </motion.div>
    </motion.div>



    <div class="pointer-events-none absolute inset-x-0 bottom-0 h-32 bg-gradient-to-b from-transparent to-ink" />
  </section>
</template>

<script setup lang="ts">
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { motion, AnimatePresence, useMotionValue, useMotionTemplate, useScroll, useTransform } from 'motion-v'
import MagneticButton from './MagneticButton.vue'
import TiltCard from './TiltCard.vue'
import AnimatedCounter from './AnimatedCounter.vue'

const line1 = ['Hire', 'trusted', 'local']
const line3 = ['in', 'minutes.']
const trades = ['electricians.', 'plumbers.', 'carpenters.', 'mechanics.', 'tutors.', 'gardeners.']
const avatars = [
  'https://images.unsplash.com/photo-1560250097-0b93528c311a?w=96&h=96&fit=crop',
  'https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?w=96&h=96&fit=crop',
  'https://images.unsplash.com/photo-1580489944761-15a19d654956?w=96&h=96&fit=crop',
]

const tradeIndex = ref(0)
let timer: ReturnType<typeof setInterval> | undefined
onMounted(() => {
  timer = setInterval(() => {
    tradeIndex.value = (tradeIndex.value + 1) % trades.length
  }, 2400)
})
onBeforeUnmount(() => clearInterval(timer))

// Cursor spotlight
const mx = useMotionValue(-1000)
const my = useMotionValue(-1000)
const spotlight = useMotionTemplate`radial-gradient(650px circle at ${mx}px ${my}px, rgba(245, 158, 11, 0.10), transparent 70%)`
function onMove(e: MouseEvent) {
  const r = (e.currentTarget as HTMLElement).getBoundingClientRect()
  mx.set(e.clientX - r.left)
  my.set(e.clientY - r.top)
}

// Scroll-linked exit
const heroRef = ref<HTMLElement | null>(null)
const { scrollYProgress } = useScroll({ target: heroRef, offset: ['start start', 'end start'] })
const contentY = useTransform(scrollYProgress, [0, 1], [0, 180])
const contentOpacity = useTransform(scrollYProgress, [0, 0.7], [1, 0])
const contentScale = useTransform(scrollYProgress, [0, 1], [1, 0.92])
</script>
