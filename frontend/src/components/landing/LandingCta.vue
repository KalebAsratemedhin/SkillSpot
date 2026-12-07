<template>
  <section ref="ctaRef" class="relative bg-ink px-6 pb-24 pt-10 md:pb-28">
    <motion.div class="relative mx-auto max-w-[1300px]" :style="{ scale, opacity }">
      <!-- rotating conic border -->
      <div class="relative overflow-hidden rounded-[2.5rem] p-px">
        <motion.div
          class="absolute left-1/2 top-1/2 aspect-square w-[150%] -translate-x-1/2 -translate-y-1/2"
          style="background: conic-gradient(from 0deg, transparent 0deg, #f59e0b 60deg, transparent 120deg, transparent 240deg, #f97316 300deg, transparent 360deg)"
          :animate="{ rotate: 360 }"
          :transition="{ duration: 8, repeat: Infinity, ease: 'linear' }"
        />
        <div class="relative overflow-hidden rounded-[calc(2.5rem-1px)] bg-[#0a0f24] px-8 py-20 text-center md:px-16 md:py-28">
          <div class="hero-grid absolute inset-0 opacity-60" />
          <motion.div
            class="absolute left-1/2 top-full size-[600px] -translate-x-1/2 -translate-y-1/2 rounded-full bg-amber/30 blur-[120px]"
            :animate="{ scale: [1, 1.2, 1] }"
            :transition="{ duration: 6, repeat: Infinity, ease: 'easeInOut' }"
          />
          <div class="relative flex flex-col items-center gap-8">
            <h2 class="max-w-4xl font-display text-[clamp(2.5rem,6vw,5.5rem)] font-bold leading-[0.95] tracking-[-0.04em] text-white">
              <motion.span
                v-for="(word, i) in words"
                :key="i"
                class="mr-[0.22em] inline-block"
                :initial="{ opacity: 0, y: 50, filter: 'blur(10px)' }"
                :while-in-view="{ opacity: 1, y: 0, filter: 'blur(0px)' }"
                :in-view-options="{ once: true }"
                :transition="{ duration: 0.8, delay: i * 0.07, ease: [0.16, 1, 0.3, 1] }"
              ><span :class="word === 'away.' ? 'text-gradient-amber font-serif-accent italic font-normal' : ''">{{ word }}</span></motion.span>
            </h2>
            <motion.p
              class="max-w-xl text-lg text-slate-400"
              :initial="{ opacity: 0, y: 20 }"
              :while-in-view="{ opacity: 1, y: 0 }"
              :in-view-options="{ once: true }"
              :transition="{ delay: 0.5 }"
            >
              Join thousands of clients and professionals building great work together on SkillSpot.
            </motion.p>
            <motion.div
              class="flex flex-wrap justify-center gap-4"
              :initial="{ opacity: 0, y: 20 }"
              :while-in-view="{ opacity: 1, y: 0 }"
              :in-view-options="{ once: true }"
              :transition="{ delay: 0.65 }"
            >
              <MagneticButton>
                <router-link
                  to="/register"
                  class="btn-shine group relative inline-flex h-14 items-center gap-3 overflow-hidden rounded-full bg-amber px-9 text-base font-bold text-midnight shadow-[0_0_50px_-6px_rgba(245,158,11,0.9)]"
                >
                  Get started free
                  <span class="material-symbols-outlined transition-transform group-hover:translate-x-1">arrow_forward</span>
                </router-link>
              </MagneticButton>
              <MagneticButton>
                <router-link
                  to="/jobs?tab=providers"
                  class="inline-flex h-14 items-center rounded-full border border-white/15 bg-white/5 px-9 text-base font-semibold text-white backdrop-blur-md transition-colors hover:bg-white/10"
                >
                  Browse pros
                </router-link>
              </MagneticButton>
            </motion.div>
          </div>
        </div>
      </div>
    </motion.div>
  </section>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { motion, useScroll, useTransform } from 'motion-v'
import MagneticButton from './MagneticButton.vue'

const words = 'Your next great hire is one click away.'.split(' ')

const ctaRef = ref<HTMLElement | null>(null)
const { scrollYProgress } = useScroll({ target: ctaRef, offset: ['start end', 'center center'] })
const scale = useTransform(scrollYProgress, [0, 1], [0.86, 1])
const opacity = useTransform(scrollYProgress, [0, 0.6], [0.3, 1])
</script>
