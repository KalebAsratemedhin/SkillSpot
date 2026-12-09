<template>
  <div :class="['flex flex-col bg-slate-50', isMessagesPage ? 'h-dvh overflow-hidden' : '']">
    <Header />
    <!--
      Main is at least a full viewport tall, so the footer always starts below
      the fold. Content that changes height while loading (skeleton → real data)
      then can't drag the footer up and down on screen.
    -->
    <main :class="isMessagesPage ? 'flex-1 min-h-0' : 'min-h-screen'">
      <slot />
    </main>
    <Footer v-if="!isMessagesPage" />
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import Header from '@/components/Header.vue'
import Footer from '@/components/Footer.vue'

const route = useRoute()
const isMessagesPage = computed(() => route.path.startsWith('/messages'))
</script>
