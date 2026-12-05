<template>
  <AppLayout>
    <MotionConfig reduced-motion="user">
      <!-- Scroll progress -->
      <motion.div
        class="fixed inset-x-0 top-0 z-[60] h-[3px] origin-left bg-gradient-to-r from-amber via-orange-500 to-amber-soft shadow-[0_0_12px_rgba(245,158,11,0.8)]"
        :style="{ scaleX: progress }"
      />
      <div class="relative w-full overflow-x-clip bg-ink">
        <LandingHero />
        <LandingStats />
        <LandingSteps />
        <LandingFeatures />
        <LandingCategories />
        <LandingTestimonials />
        <LandingCta />
      </div>
    </MotionConfig>
  </AppLayout>
</template>

<script setup lang="ts">
import { motion, MotionConfig, useScroll, useSpring } from 'motion-v'
import AppLayout from '@/components/AppLayout.vue'
import LandingHero from '@/components/landing/LandingHero.vue'
import LandingStats from '@/components/landing/LandingStats.vue'
import LandingSteps from '@/components/landing/LandingSteps.vue'
import LandingFeatures from '@/components/landing/LandingFeatures.vue'
import LandingCategories from '@/components/landing/LandingCategories.vue'
import LandingTestimonials from '@/components/landing/LandingTestimonials.vue'
import LandingCta from '@/components/landing/LandingCta.vue'

const { scrollYProgress } = useScroll()
const progress = useSpring(scrollYProgress, { stiffness: 120, damping: 30, restDelta: 0.001 })
</script>
