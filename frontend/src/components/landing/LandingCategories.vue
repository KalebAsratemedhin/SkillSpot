<template>
  <section class="relative bg-ink py-28 md:py-36">
    <div class="mx-auto max-w-[1400px] px-6">
      <div class="flex flex-col items-start justify-between gap-8 md:flex-row md:items-end">
        <SectionHeading title="Trending categories" :accent="['categories']" />
        <motion.div
          :initial="{ opacity: 0, x: 20 }"
          :while-in-view="{ opacity: 1, x: 0 }"
          :in-view-options="{ once: true }"
          :transition="{ delay: 0.3 }"
        >
          <router-link
            to="/categories"
            class="group inline-flex items-center gap-2 rounded-full border border-white/15 px-6 py-3 font-semibold text-white transition-colors hover:border-amber hover:text-amber"
          >
            Explore all categories
            <span class="material-symbols-outlined transition-transform group-hover:translate-x-1">east</span>
          </router-link>
        </motion.div>
      </div>

      <div class="mt-16 grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
        <motion.div
          v-for="(c, i) in categories"
          :key="c.slug"
          :initial="{ opacity: 0, y: 60, rotateX: 25 }"
          :while-in-view="{ opacity: 1, y: 0, rotateX: 0 }"
          :in-view-options="{ once: true, amount: 0.3 }"
          :transition="{ duration: 0.9, delay: i * 0.1, ease: [0.16, 1, 0.3, 1] }"
        >
          <TiltCard :max="10" class="h-full">
            <router-link
              :to="'/categories#' + c.slug"
              class="group relative flex h-[420px] flex-col justify-end overflow-hidden rounded-[2rem] border border-white/10"
            >
              <img
                :src="c.image"
                :alt="c.name"
                class="absolute inset-0 h-full w-full object-cover transition-transform duration-[1.2s] ease-out group-hover:scale-110"
              />
              <div class="absolute inset-0 bg-gradient-to-t from-ink via-ink/70 to-ink/10" />
              <div class="absolute inset-0 bg-amber/0 mix-blend-overlay transition-colors duration-500 group-hover:bg-amber/25" />

              <div class="relative flex flex-col gap-3 p-7" style="transform: translateZ(50px)">
                <div class="flex size-14 items-center justify-center rounded-2xl bg-white/10 text-white backdrop-blur-md transition-all duration-500 group-hover:rotate-[-8deg] group-hover:scale-110 group-hover:bg-amber group-hover:text-midnight">
                  <span class="material-symbols-outlined text-3xl">{{ c.icon }}</span>
                </div>
                <h3 class="font-display text-3xl font-bold text-white">{{ c.name }}</h3>
                <p class="text-sm leading-relaxed text-slate-300">{{ c.description }}</p>
                <div class="mt-2 flex items-center justify-between border-t border-white/10 pt-4">
                  <span class="text-sm font-semibold text-slate-400">{{ c.count }}+ pros</span>
                  <span class="flex size-9 items-center justify-center rounded-full bg-white/10 text-white transition-all duration-300 group-hover:bg-amber group-hover:text-midnight">
                    <span class="material-symbols-outlined text-lg transition-transform duration-300 group-hover:-rotate-45">arrow_forward</span>
                  </span>
                </div>
              </div>
            </router-link>
          </TiltCard>
        </motion.div>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import { motion } from 'motion-v'
import SectionHeading from './SectionHeading.vue'
import TiltCard from './TiltCard.vue'

const categories = [
  {
    name: 'Plumbing', slug: 'plumbing', icon: 'plumbing', count: 840,
    description: 'Leak detection, fixture installation and repairs by licensed plumbers.',
    image: 'https://images.unsplash.com/photo-1607472586893-edb57bdc0e39?w=600&q=80',
  },
  {
    name: 'Electrical', slug: 'electrical', icon: 'bolt', count: 520,
    description: 'Wiring, smart home setup and industrial electrical work.',
    image: 'https://images.unsplash.com/photo-1621905251189-08b45d6a269e?w=600&q=80',
  },
  {
    name: 'Carpentry', slug: 'carpentry', icon: 'carpenter', count: 680,
    description: 'Custom furniture, cabinetry and architectural woodworking.',
    image: 'https://images.unsplash.com/photo-1504148455328-c376907d081c?w=600&q=80',
  },
  {
    name: 'Mechanics', slug: 'mechanics', icon: 'build', count: 410,
    description: 'Auto repair, maintenance and diagnostics by certified mechanics.',
    image: 'https://images.unsplash.com/photo-1487754180451-c456f719a1fc?w=600&q=80',
  },
]
</script>
