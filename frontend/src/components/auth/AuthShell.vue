<template>
  <div class="min-h-screen bg-[#f4f3ef] lg:grid lg:grid-cols-[minmax(0,5fr)_minmax(0,6fr)]">
    <!-- Brand / story panel -->
    <aside class="relative isolate overflow-hidden bg-ink text-white lg:sticky lg:top-0 lg:h-screen">
      <div class="pointer-events-none absolute inset-0 -z-10">
        <div class="hero-grid absolute inset-0" />
        <div class="noise absolute inset-0" />
        <div class="absolute -right-32 top-1/3 h-[420px] w-[420px] rounded-full bg-amber/20 blur-[120px]" />
      </div>

      <div class="flex h-full flex-col px-6 py-6 sm:px-10 lg:px-14 lg:py-12">
        <div class="flex items-center justify-between">
          <router-link to="/" class="flex items-center gap-2.5" aria-label="SkillSpot home">
            <span class="flex size-9 items-center justify-center rounded-lg bg-amber">
              <span class="material-symbols-outlined text-[20px] font-bold text-midnight">handyman</span>
            </span>
            <span class="font-brand text-2xl font-bold leading-none tracking-[-0.03em]">SkillSpot</span>
          </router-link>
          <span class="hidden font-mono text-[11px] uppercase tracking-[0.2em] text-slate-500 sm:block">{{ tag }}</span>
        </div>

        <div class="flex flex-1 flex-col justify-center py-8 lg:py-0">
          <h2 class="font-display text-[clamp(2rem,4.2vw,3.75rem)] font-bold leading-[0.95] tracking-[-0.04em]">
            <slot name="headline" />
          </h2>
          <p class="mt-5 max-w-md text-[15px] leading-relaxed text-slate-400">
            <slot name="lede" />
          </p>
          <div class="mt-10 hidden lg:block">
            <slot name="visual" />
          </div>
        </div>

        <ul class="hidden flex-wrap gap-x-6 gap-y-2 border-t border-white/10 pt-6 text-xs text-slate-400 lg:flex">
          <li v-for="item in assurances" :key="item.label" class="flex items-center gap-1.5">
            <span class="material-symbols-outlined text-[16px] text-amber">{{ item.icon }}</span>
            {{ item.label }}
          </li>
        </ul>
      </div>
    </aside>

    <!-- Form panel -->
    <main class="relative flex min-h-full flex-col">
      <div class="flex justify-end px-6 pt-6 text-sm text-slate-500 sm:px-10">
        <slot name="switch" />
      </div>
      <div class="mx-auto flex w-full max-w-[460px] flex-1 flex-col justify-center px-6 py-10 sm:px-0">
        <slot />
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
defineProps<{ tag: string }>()

const assurances = [
  { icon: 'lock', label: 'Secure payments' },
  { icon: 'contract', label: 'Signed contracts per job' },
  { icon: 'forum', label: 'Real-time chat' },
]
</script>
