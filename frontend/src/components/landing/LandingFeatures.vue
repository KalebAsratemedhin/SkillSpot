<template>
  <section class="relative overflow-hidden bg-ink py-28 md:py-36">
    <motion.div
      class="pointer-events-none absolute left-1/2 top-1/3 size-[700px] -translate-x-1/2 rounded-full bg-amber/[0.08] blur-[160px]"
      :animate="{ scale: [1, 1.15, 1], opacity: [0.6, 1, 0.6] }"
      :transition="{ duration: 10, repeat: Infinity, ease: 'easeInOut' }"
    />
    <div class="relative mx-auto max-w-[1400px] px-6">
      <SectionHeading
        title="Built for trust. Designed for quality."
        :accent="['trust.', 'quality.']"
        subtitle="Every part of the hiring journey is covered, from vetted profiles to protected payments."
        center
      />

      <div class="mt-16 grid auto-rows-[minmax(300px,auto)] grid-cols-1 gap-5 md:grid-cols-6">
        <!-- Verified -->
        <motion.div v-bind="reveal(0)" class="md:col-span-3">
          <SpotlightCard class="h-full">
            <div class="flex h-full flex-col justify-between gap-8 p-8">
              <div class="relative mx-auto w-full max-w-sm overflow-hidden rounded-2xl border border-white/10 bg-white/[0.04] p-5">
                <motion.div
                  class="absolute inset-x-0 h-16 bg-gradient-to-b from-transparent via-amber/20 to-transparent"
                  :animate="{ y: ['-100%', '400%'] }"
                  :transition="{ duration: 2.8, repeat: Infinity, ease: 'linear', repeatDelay: 0.6 }"
                />
                <div class="relative flex items-center gap-4">
                  <img src="https://images.unsplash.com/photo-1560250097-0b93528c311a?w=120&h=120&fit=crop" alt="" class="size-14 rounded-xl object-cover" />
                  <div class="flex-1">
                    <p class="font-semibold text-white">Marcus Reed</p>
                    <p class="text-sm text-slate-400">Master Electrician · 12 yrs</p>
                  </div>
                  <motion.div
                    class="flex items-center gap-1 rounded-full bg-emerald-500/15 px-3 py-1 text-xs font-bold text-emerald-400"
                    :initial="{ scale: 0, opacity: 0 }"
                    :while-in-view="{ scale: 1, opacity: 1 }"
                    :in-view-options="{ once: true }"
                    :transition="{ type: 'spring', stiffness: 400, damping: 14, delay: 0.8 }"
                  >
                    <span class="material-symbols-outlined icon-fill text-sm">verified</span> Verified
                  </motion.div>
                </div>
                <div class="relative mt-5 space-y-2.5">
                  <div v-for="(row, i) in checks" :key="row" class="flex items-center gap-2 text-sm text-slate-300">
                    <motion.span
                      class="material-symbols-outlined text-base text-emerald-400"
                      :initial="{ scale: 0 }"
                      :while-in-view="{ scale: 1 }"
                      :in-view-options="{ once: true }"
                      :transition="{ type: 'spring', delay: 0.3 + i * 0.2 }"
                    >check_circle</motion.span>
                    {{ row }}
                  </div>
                </div>
              </div>
              <FeatureText icon="verified_user" title="Verified professionals" body="Skills and profiles are vetted, so you can hire with total confidence." />
            </div>
          </SpotlightCard>
        </motion.div>

        <!-- Payments -->
        <motion.div v-bind="reveal(1)" class="md:col-span-3">
          <SpotlightCard class="h-full">
            <div class="flex h-full flex-col justify-between gap-8 p-8">
              <div class="mx-auto w-full max-w-sm rounded-2xl border border-white/10 bg-white/[0.04] p-5">
                <div class="flex items-center justify-between">
                  <p class="text-sm text-slate-400">Milestone 2 of 3</p>
                  <span class="rounded-full bg-amber/15 px-2.5 py-0.5 text-xs font-bold text-amber">Secured</span>
                </div>
                <p class="mt-3 font-display text-4xl font-bold text-white">$<AnimatedCounter :value="1250" :decimals="2" /></p>
                <div class="mt-5 flex gap-2">
                  <div v-for="m in 3" :key="m" class="h-2 flex-1 overflow-hidden rounded-full bg-white/10">
                    <motion.div
                      class="h-full rounded-full bg-gradient-to-r from-amber to-orange-500"
                      :initial="{ width: '0%' }"
                      :while-in-view="{ width: m < 3 ? '100%' : '35%' }"
                      :in-view-options="{ once: true }"
                      :transition="{ duration: 0.9, delay: 0.3 + m * 0.4, ease: 'easeOut' }"
                    />
                  </div>
                </div>
                <div class="mt-4 flex items-center gap-2 text-xs text-slate-400">
                  <span class="material-symbols-outlined text-sm text-amber">lock</span> Protected by Stripe until you approve
                </div>
              </div>
              <FeatureText icon="payments" title="Secure payments" body="Funds are held safely. Pay only when you’re satisfied with the work." />
            </div>
          </SpotlightCard>
        </motion.div>

        <!-- Contracts -->
        <motion.div v-bind="reveal(2)" class="md:col-span-2">
          <SpotlightCard class="h-full">
            <div class="flex h-full flex-col justify-between gap-8 p-8">
              <div class="rounded-2xl border border-white/10 bg-white/[0.04] p-5">
                <div class="space-y-2">
                  <div class="h-2 w-3/4 rounded-full bg-white/15" />
                  <div class="h-2 w-full rounded-full bg-white/10" />
                  <div class="h-2 w-5/6 rounded-full bg-white/10" />
                </div>
                <svg viewBox="0 0 220 60" class="mt-4 h-14 w-full" fill="none">
                  <motion.path
                    d="M8 42 C 22 10, 34 10, 36 36 S 52 54, 62 30 S 80 8, 86 34 S 100 50, 112 28 C 120 16, 128 22, 130 34 C 134 46, 148 40, 160 30 S 190 20, 212 26"
                    stroke="#F59E0B"
                    stroke-width="3"
                    stroke-linecap="round"
                    :initial="{ pathLength: 0 }"
                    :while-in-view="{ pathLength: 1 }"
                    :in-view-options="{ once: true }"
                    :transition="{ duration: 2, delay: 0.4, ease: 'easeInOut' }"
                  />
                </svg>
                <div class="mt-1 h-px w-full bg-white/20" />
              </div>
              <FeatureText icon="description" title="Clear contracts" body="Agreed scope, timeline and payment. Both parties sign." />
            </div>
          </SpotlightCard>
        </motion.div>

        <!-- Messaging -->
        <motion.div v-bind="reveal(3)" class="md:col-span-2">
          <SpotlightCard class="h-full">
            <div class="flex h-full flex-col justify-between gap-8 p-8">
              <div class="flex flex-col gap-2.5">
                <motion.div
                  v-for="(msg, i) in messages"
                  :key="msg.text"
                  :class="[
                    'max-w-[85%] rounded-2xl px-4 py-2.5 text-sm',
                    msg.me ? 'self-end rounded-br-md bg-amber font-medium text-midnight' : 'self-start rounded-bl-md bg-white/10 text-slate-200',
                  ]"
                  :initial="{ opacity: 0, y: 16, scale: 0.9 }"
                  :while-in-view="{ opacity: 1, y: 0, scale: 1 }"
                  :in-view-options="{ once: true }"
                  :transition="{ type: 'spring', stiffness: 300, damping: 22, delay: 0.3 + i * 0.6 }"
                >{{ msg.text }}</motion.div>
                <motion.div
                  class="flex w-fit gap-1 self-start rounded-2xl rounded-bl-md bg-white/10 px-4 py-3"
                  :initial="{ opacity: 0 }"
                  :while-in-view="{ opacity: 1 }"
                  :in-view-options="{ once: true }"
                  :transition="{ delay: 2.2 }"
                >
                  <motion.span
                    v-for="d in 3"
                    :key="d"
                    class="size-1.5 rounded-full bg-slate-300"
                    :animate="{ y: [0, -4, 0], opacity: [0.4, 1, 0.4] }"
                    :transition="{ duration: 0.9, repeat: Infinity, delay: d * 0.15 }"
                  />
                </motion.div>
              </div>
              <FeatureText icon="forum" title="Real-time chat" body="Talk details instantly with live messaging and notifications." />
            </div>
          </SpotlightCard>
        </motion.div>

        <!-- Reviews -->
        <motion.div v-bind="reveal(4)" class="md:col-span-2">
          <SpotlightCard class="h-full">
            <div class="flex h-full flex-col justify-between gap-8 p-8">
              <div class="flex flex-col items-center gap-3 rounded-2xl border border-white/10 bg-white/[0.04] p-6">
                <p class="font-display text-5xl font-bold text-white"><AnimatedCounter :value="4.9" :decimals="1" /></p>
                <div class="flex gap-1">
                  <motion.span
                    v-for="s in 5"
                    :key="s"
                    class="material-symbols-outlined icon-fill text-3xl text-amber"
                    :initial="{ scale: 0, rotate: -120, opacity: 0 }"
                    :while-in-view="{ scale: 1, rotate: 0, opacity: 1 }"
                    :in-view-options="{ once: true }"
                    :transition="{ type: 'spring', stiffness: 380, damping: 12, delay: 0.3 + s * 0.12 }"
                  >star</motion.span>
                </div>
                <p class="text-xs text-slate-400">from completed jobs only</p>
              </div>
              <FeatureText icon="rate_review" title="Reviews that matter" body="Real feedback from finished work helps you choose the best fit." />
            </div>
          </SpotlightCard>
        </motion.div>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import { defineComponent, h } from 'vue'
import { motion } from 'motion-v'
import SectionHeading from './SectionHeading.vue'
import SpotlightCard from './SpotlightCard.vue'
import AnimatedCounter from './AnimatedCounter.vue'

const checks = ['Identity confirmed', 'License & insurance on file', '48 completed jobs']
const messages = [
  { text: 'Hi! Can you come by Thursday to check the wiring?', me: true },
  { text: 'Absolutely. 10am works. I’ll send the contract now.', me: false },
]

function reveal(i: number) {
  return {
    initial: { opacity: 0, y: 50, scale: 0.96 },
    whileInView: { opacity: 1, y: 0, scale: 1 },
    inViewOptions: { once: true, amount: 0.25 },
    transition: { duration: 0.8, delay: (i % 3) * 0.12, ease: [0.16, 1, 0.3, 1] },
  }
}

const FeatureText = defineComponent({
  props: { icon: { type: String, required: true }, title: { type: String, required: true }, body: { type: String, required: true } },
  setup(props) {
    return () =>
      h('div', { class: 'flex flex-col gap-2' }, [
        h('div', { class: 'flex items-center gap-2' }, [
          h('span', { class: 'material-symbols-outlined text-2xl text-amber' }, props.icon),
          h('h3', { class: 'font-display text-2xl font-bold text-white' }, props.title),
        ]),
        h('p', { class: 'text-slate-400 leading-relaxed' }, props.body),
      ])
  },
})
</script>
