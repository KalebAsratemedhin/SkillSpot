<template>
  <section class="relative overflow-hidden bg-ink py-28 md:py-36">
    <div class="mx-auto max-w-[1100px] px-6">
      <SectionHeading title="People love getting things done" :accent="['love']" center />

      <div class="relative mt-16 min-h-[320px] md:min-h-[260px]">
        <span class="font-serif-accent pointer-events-none absolute -top-20 -left-4 md:-left-10 select-none text-[12rem] leading-none text-amber/10">“</span>
        <AnimatePresence mode="wait">
          <motion.figure
            :key="current"
            class="relative flex flex-col items-center gap-8 text-center"
            :initial="{ opacity: 0, y: 30, filter: 'blur(10px)' }"
            :animate="{ opacity: 1, y: 0, filter: 'blur(0px)' }"
            :exit="{ opacity: 0, y: -30, filter: 'blur(10px)' }"
            :transition="{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }"
          >
            <blockquote class="font-display text-2xl font-medium leading-snug text-white md:text-4xl">
              “{{ items[current].quote }}”
            </blockquote>
            <figcaption class="flex items-center gap-4">
              <img :src="items[current].avatar" alt="" class="size-14 rounded-full border-2 border-amber object-cover" />
              <div class="text-left">
                <p class="font-semibold text-white">{{ items[current].name }}</p>
                <p class="text-sm text-slate-400">{{ items[current].role }}</p>
              </div>
            </figcaption>
          </motion.figure>
        </AnimatePresence>
      </div>

      <div class="mt-10 flex items-center justify-center gap-3">
        <button
          v-for="(t, i) in items"
          :key="t.name"
          type="button"
          class="relative h-2 overflow-hidden rounded-full bg-white/15 transition-all duration-500"
          :class="i === current ? 'w-12' : 'w-2 hover:bg-white/30'"
          :aria-label="`Show testimonial ${i + 1}`"
          @click="go(i)"
        >
          <motion.span
            v-if="i === current"
            :key="`${current}-${cycle}`"
            class="absolute inset-y-0 left-0 rounded-full bg-amber"
            :initial="{ width: '0%' }"
            :animate="{ width: '100%' }"
            :transition="{ duration: INTERVAL / 1000, ease: 'linear' }"
          />
        </button>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { motion, AnimatePresence } from 'motion-v'
import SectionHeading from './SectionHeading.vue'

const INTERVAL = 6000
const items = [
  {
    quote: 'I posted a rewiring job on Monday and had a verified electrician on site by Wednesday. The contract and payment flow made it effortless.',
    name: 'Sarah Mitchell', role: 'Homeowner',
    avatar: 'https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?w=120&h=120&fit=crop',
  },
  {
    quote: 'SkillSpot keeps my calendar full. Milestone payments mean I never chase invoices again, and the reviews bring in repeat clients.',
    name: 'Marcus Reed', role: 'Master Electrician',
    avatar: 'https://images.unsplash.com/photo-1560250097-0b93528c311a?w=120&h=120&fit=crop',
  },
  {
    quote: 'Real-time chat with the carpenter meant every detail of our built-ins was exactly right. Best hiring experience we’ve had.',
    name: 'Priya Sharma', role: 'Interior Designer',
    avatar: 'https://images.unsplash.com/photo-1580489944761-15a19d654956?w=120&h=120&fit=crop',
  },
]

const current = ref(0)
const cycle = ref(0)
let timer: ReturnType<typeof setInterval> | undefined

function go(i: number) {
  current.value = i
  cycle.value++
  restart()
}
function restart() {
  clearInterval(timer)
  timer = setInterval(() => {
    current.value = (current.value + 1) % items.length
    cycle.value++
  }, INTERVAL)
}
onMounted(restart)
onBeforeUnmount(() => clearInterval(timer))
</script>
