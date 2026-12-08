<template>
  <Toaster position="top-right" richColors closeButton />

  <router-view v-slot="{ Component }">
    <Suspense>
      <component :is="Component" />
      <template #fallback>
        <div class="min-h-screen bg-slate-50">
          <div class="h-16 bg-midnight" />
          <div class="mx-auto max-w-[1400px] px-4 md:px-6 lg:px-10 py-10">
            <SkeletonPage />
          </div>
        </div>
      </template>
    </Suspense>
  </router-view>
</template>

<script setup lang="ts">
import { watch } from 'vue'
import { useRoute } from 'vue-router'
import { useDocumentVisibility } from '@vueuse/core'
import type { Section } from '@/services/notifications'
import SkeletonPage from '@/components/skeleton/SkeletonPage.vue'
import { Toaster } from 'vue-sonner'
import { useAuthStore } from '@/stores/auth'
import { useMessagingStore } from '@/stores/messaging'
import { useNotificationsStore } from '@/stores/notifications'

const authStore = useAuthStore()
const messagingStore = useMessagingStore()
const notificationsStore = useNotificationsStore()
const route = useRoute()
const visibility = useDocumentVisibility()

watch(
  () => authStore.isAuthenticated,
  async (authed) => {
    if (authed) {
      await messagingStore.fetchUnreadCount()
      await messagingStore.connectInbox()
      notificationsStore.fetchNotifications(1, 20).catch(() => {})
      notificationsStore.fetchSections()
      return
    }
    messagingStore.disconnectInbox()
    messagingStore.disconnectChat()
    notificationsStore.reset()
  },
  { immediate: true }
)

/** Which header section the current page belongs to, if any. */
function sectionOf(path: string): Section | null {
  if (path === '/contracts' || path.startsWith('/contracts/')) return 'contracts'
  if (path === '/payments' || path.startsWith('/payments/')) return 'payments'
  return null
}

// Being on Contracts/Payments counts as seeing it, including activity that
// arrives while the page is open (and in view).
watch(
  () => {
    const section = sectionOf(route.path)
    return [section, section ? notificationsStore.sections[section] : 0, visibility.value, authStore.isAuthenticated] as const
  },
  ([section, count, vis, authed]) => {
    if (!authed || !section || vis !== 'visible') return
    if (count > 0 || !notificationsStore.sectionsLoaded) notificationsStore.markSectionSeen(section)
  },
  { immediate: true }
)

// Back from another tab/app: pick up anything missed while the socket was asleep.
watch(visibility, (vis) => {
  if (vis === 'visible' && authStore.isAuthenticated) notificationsStore.fetchSections()
})
</script>
