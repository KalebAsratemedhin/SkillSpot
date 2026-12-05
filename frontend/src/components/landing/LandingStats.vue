<template>
  <section class="relative overflow-hidden bg-ink py-20">
    <div class="flex flex-col gap-4">
      <Marquee :items="rowA" :duration="45" />
      <Marquee :items="rowB" :duration="50" reverse />
    </div>

    <div class="mx-auto mt-20 max-w-[1400px] px-6">
    <div class="grid grid-cols-2 gap-px overflow-hidden rounded-[2rem] border border-white/10 bg-white/10 lg:grid-cols-4">
      <motion.div
        v-for="(stat, i) in stats"
        :key="stat.label"
        class="group relative flex flex-col gap-2 bg-ink p-8 md:p-10"
        :initial="{ opacity: 0, y: 30 }"
        :while-in-view="{ opacity: 1, y: 0 }"
        :in-view-options="{ once: true, amount: 0.4 }"
        :transition="{ duration: 0.7, delay: i * 0.1, ease: [0.16, 1, 0.3, 1] }"
      >
        <div class="absolute inset-0 bg-gradient-to-b from-amber/0 to-amber/0 transition-colors duration-500 group-hover:from-amber/[0.06]" />
        <span class="material-symbols-outlined text-2xl text-amber">{{ stat.icon }}</span>
        <p class="font-display text-4xl font-bold tracking-tight text-white md:text-6xl">
          <AnimatedCounter :value="stat.value" :suffix="stat.suffix" :decimals="stat.decimals ?? 0" />
        </p>
        <p class="text-sm font-medium text-slate-400 md:text-base">{{ stat.label }}</p>
      </motion.div>
    </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import { motion } from 'motion-v'
import Marquee from './Marquee.vue'
import AnimatedCounter from './AnimatedCounter.vue'

const rowA = [
  { label: 'Plumbing', icon: 'plumbing' },
  { label: 'Electrical', icon: 'bolt' },
  { label: 'Carpentry', icon: 'carpenter' },
  { label: 'Mechanics', icon: 'build' },
  { label: 'Painting', icon: 'format_paint' },
  { label: 'Gardening', icon: 'yard' },
  { label: 'HVAC', icon: 'mode_fan' },
]
const rowB = [
  { label: 'Tutoring', icon: 'school' },
  { label: 'Cleaning', icon: 'cleaning_services' },
  { label: 'Roofing', icon: 'roofing' },
  { label: 'Moving', icon: 'local_shipping' },
  { label: 'Appliance repair', icon: 'kitchen' },
  { label: 'Smart home', icon: 'home_iot_device' },
  { label: 'Welding', icon: 'hardware' },
]

const stats: { label: string; icon: string; value: number; suffix: string; decimals?: number }[] = [
  { label: 'Happy clients', icon: 'sentiment_very_satisfied', value: 25000, suffix: '+' },
  { label: 'Verified professionals', icon: 'verified', value: 2450, suffix: '+' },
  { label: 'Average pro rating', icon: 'star', value: 4.9, suffix: '/5', decimals: 1 },
  { label: 'Paid out to pros', icon: 'payments', value: 12, suffix: 'M+' },
]
</script>
