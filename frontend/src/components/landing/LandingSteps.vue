<template>
  <section class="relative bg-ink py-28 md:py-36">
    <div class="pointer-events-none absolute left-1/2 top-0 h-px w-2/3 -translate-x-1/2 bg-gradient-to-r from-transparent via-amber/40 to-transparent" />
    <div class="mx-auto grid max-w-[1400px] grid-cols-1 gap-16 px-6 lg:grid-cols-12">
      <div class="lg:col-span-5">
        <div class="lg:sticky lg:top-32">
          <SectionHeading
            title="From idea to done in three steps"
            :accent="['done']"
            subtitle="A clear path from first message to final payment, with no guesswork, no chasing invoices and no surprises."
          />
          <motion.div
            class="mt-10 hidden lg:block"
            :initial="{ opacity: 0 }"
            :while-in-view="{ opacity: 1 }"
            :in-view-options="{ once: true }"
            :transition="{ delay: 0.5 }"
          >
            <router-link to="/register" class="group inline-flex items-center gap-2 font-semibold text-amber">
              Create your free account
              <span class="material-symbols-outlined transition-transform group-hover:translate-x-1">arrow_forward</span>
            </router-link>
          </motion.div>
        </div>
      </div>

      <div ref="listRef" class="relative lg:col-span-7">
        <!-- track + scroll-drawn progress -->
        <div class="absolute bottom-6 left-[27px] top-6 w-px bg-white/10 md:left-[35px]" />
        <motion.div
          class="absolute bottom-6 left-[27px] top-6 w-px origin-top bg-gradient-to-b from-amber via-orange-500 to-amber shadow-[0_0_12px_rgba(245,158,11,0.8)] md:left-[35px]"
          :style="{ scaleY: progress }"
        />

        <div class="flex flex-col gap-10">
          <motion.div
            v-for="(step, i) in steps"
            :key="step.title"
            class="relative flex gap-6 md:gap-8"
            :initial="{ opacity: 0, x: 40 }"
            :while-in-view="{ opacity: 1, x: 0 }"
            :in-view-options="{ once: true, amount: 0.5 }"
            :transition="{ duration: 0.8, ease: [0.16, 1, 0.3, 1] }"
          >
            <motion.div
              class="relative z-10 flex size-14 shrink-0 items-center justify-center rounded-2xl border border-amber/40 bg-ink font-display text-xl font-bold text-amber md:size-[72px] md:text-2xl"
              :initial="{ scale: 0.6, rotate: -20 }"
              :while-in-view="{ scale: 1, rotate: 0 }"
              :in-view-options="{ once: true, amount: 0.5 }"
              :transition="{ type: 'spring', stiffness: 260, damping: 16 }"
            >
              0{{ i + 1 }}
            </motion.div>
            <SpotlightCard class="flex-1">
              <div class="flex flex-col gap-6 p-7 md:p-9">
                <div class="flex items-center gap-3">
                  <span class="material-symbols-outlined text-3xl text-amber">{{ step.icon }}</span>
                  <h3 class="font-display text-2xl font-bold text-white md:text-3xl">{{ step.title }}</h3>
                </div>
                <p class="text-base leading-relaxed text-slate-400 md:text-lg">{{ step.body }}</p>
                <div class="flex flex-wrap gap-2">
                  <motion.span
                    v-for="(tag, t) in step.tags"
                    :key="tag"
                    class="rounded-full border border-white/10 bg-white/5 px-3 py-1 text-xs font-medium text-slate-300"
                    :initial="{ opacity: 0, y: 10 }"
                    :while-in-view="{ opacity: 1, y: 0 }"
                    :in-view-options="{ once: true }"
                    :transition="{ delay: 0.3 + t * 0.08 }"
                  >{{ tag }}</motion.span>
                </div>
              </div>
            </SpotlightCard>
          </motion.div>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { motion, useScroll, useSpring } from 'motion-v'
import SectionHeading from './SectionHeading.vue'
import SpotlightCard from './SpotlightCard.vue'

const steps = [
  {
    icon: 'travel_explore',
    title: 'Post or browse',
    body: 'Clients post a job with skills, location and budget. Providers browse and apply, or get invited directly.',
    tags: ['Skill matching', 'Map search', 'Invitations'],
  },
  {
    icon: 'handshake',
    title: 'Agree & sign',
    body: 'Create a contract with fixed-price milestones or hourly terms. Both parties sign, and the job begins.',
    tags: ['Milestones', 'Hourly tracking', 'Real-time chat'],
  },
  {
    icon: 'workspace_premium',
    title: 'Pay & review',
    body: 'Pay securely through the platform when the work is done, then leave a review that helps the whole community.',
    tags: ['Stripe payouts', 'Payment history', 'Ratings'],
  },
]

const listRef = ref<HTMLElement | null>(null)
const { scrollYProgress } = useScroll({ target: listRef, offset: ['start 70%', 'end 60%'] })
const progress = useSpring(scrollYProgress, { stiffness: 120, damping: 30, restDelta: 0.001 })
</script>
