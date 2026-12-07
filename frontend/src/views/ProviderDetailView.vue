<template>
  <AppLayout>
    <div class="mx-auto w-full max-w-[1200px] px-4 md:px-6 lg:px-10 py-6 md:py-10">
      <router-link
        to="/jobs?tab=providers"
        class="mb-4 inline-flex items-center gap-1 text-sm font-semibold text-slate-500 hover:text-midnight"
      >
        <span class="material-symbols-outlined text-[18px]">arrow_back</span>
        Providers
      </router-link>

      <!-- Loading -->
      <div v-if="loading && !provider" class="space-y-6 animate-pulse">
        <div class="rounded-2xl border border-slate-200 bg-white p-8 flex gap-6">
          <div class="size-28 rounded-full bg-slate-200 shrink-0" />
          <div class="flex-1 space-y-3">
            <div class="h-8 bg-slate-200 rounded-lg w-1/2" />
            <div class="h-4 bg-slate-200 rounded w-1/3" />
          </div>
        </div>
        <div class="rounded-2xl border border-slate-200 bg-white px-6">
          <SectionLoader :lines="5" />
        </div>
      </div>

      <!-- Not found -->
      <div v-else-if="!provider" class="rounded-2xl border border-dashed border-slate-300 bg-white py-16 text-center">
        <span class="material-symbols-outlined text-4xl text-slate-300">person_off</span>
        <p class="mt-2 font-semibold text-midnight">Provider not found</p>
        <p class="text-sm text-slate-500 mt-1">This profile may have been removed or is not public.</p>
        <router-link to="/jobs?tab=providers">
          <Button variant="outline" class="mt-5 rounded-lg border-slate-200 text-midnight">Browse providers</Button>
        </router-link>
      </div>

      <div v-else class="space-y-6">
        <!-- ===== Header ===== -->
        <section class="rounded-2xl border border-slate-200 bg-white p-5 md:p-8">
          <div class="flex flex-col sm:flex-row items-center sm:items-start gap-5 md:gap-7">
            <UserAvatar
              :src="provider.avatar"
              :name="provider.full_name"
              size-class="size-24 md:size-28"
              rounded-class="rounded-full"
              fallback-class="bg-slate-100 text-midnight"
              text-class="text-3xl font-bold"
            />
            <div class="flex-1 min-w-0 text-center sm:text-left">
              <div class="flex flex-wrap items-center justify-center sm:justify-start gap-x-2.5 gap-y-1">
                <h1 class="text-2xl md:text-3xl font-bold tracking-tight text-midnight">
                  {{ provider.full_name || 'Service provider' }}
                </h1>
                <span v-if="provider.is_verified" class="material-symbols-outlined icon-fill text-amber text-2xl" title="Verified">verified</span>
              </div>
              <p v-if="displaySkills.length" class="mt-1 text-slate-600">
                {{ displaySkills.slice(0, 3).map((s) => s.name).join(' · ') }}
              </p>
              <div class="mt-2 flex flex-wrap items-center justify-center sm:justify-start gap-x-4 gap-y-1.5 text-sm text-slate-500">
                <span v-if="provider.location" class="inline-flex items-center gap-1">
                  <span class="material-symbols-outlined text-[18px]">location_on</span>{{ provider.location }}
                </span>
                <span v-if="provider.member_since" class="inline-flex items-center gap-1">
                  <span class="material-symbols-outlined text-[18px]">calendar_today</span>Joined {{ formatMemberSince(provider.member_since) }}
                </span>
                <span v-if="provider.availability" class="inline-flex items-center gap-1.5">
                  <span class="size-2 rounded-full" :class="availabilityDot" />{{ availabilityLabel }}
                </span>
              </div>
            </div>

            <!-- Rate + CTA -->
            <div class="w-full sm:w-auto shrink-0 flex flex-col items-center sm:items-end gap-3">
              <p v-if="provider.hourly_rate" class="text-2xl font-bold text-midnight">
                {{ formatMoney(provider.hourly_rate) }}<span class="text-sm font-medium text-slate-500"> / hour</span>
              </p>
              <router-link v-if="isSelf" to="/profile" class="w-full sm:w-auto">
                <Button variant="outline" class="w-full h-10 rounded-lg border-slate-200 text-midnight">Edit your profile</Button>
              </router-link>
              <Button
                v-else-if="authStore.isAuthenticated"
                variant="default"
                class="w-full sm:w-auto h-10 rounded-lg"
                :disabled="startingChat"
                @click="messageProvider"
              >
                <span class="material-symbols-outlined text-[18px] mr-1.5">chat</span>
                {{ startingChat ? 'Opening…' : 'Message' }}
              </Button>
              <router-link v-else :to="{ name: 'login', query: { redirect: route.fullPath } }" class="w-full sm:w-auto">
                <Button variant="default" class="w-full h-10 rounded-lg">Sign in to hire</Button>
              </router-link>
            </div>
          </div>

          <!-- Stats -->
          <dl class="mt-6 md:mt-8 grid grid-cols-2 md:grid-cols-4 gap-px overflow-hidden rounded-xl border border-slate-200 bg-slate-200">
            <div class="bg-white px-4 py-3.5">
              <dt class="text-xs font-medium text-slate-500">Rating</dt>
              <dd class="mt-1 flex items-baseline gap-1 text-xl font-bold text-midnight">
                <template v-if="provider.rating.count > 0">
                  <span class="material-symbols-outlined icon-fill text-amber text-lg self-center">star</span>
                  {{ Number(provider.rating.average).toFixed(1) }}
                  <span class="text-xs font-medium text-slate-500">({{ provider.rating.count }})</span>
                </template>
                <template v-else>—</template>
              </dd>
            </div>
            <div class="bg-white px-4 py-3.5">
              <dt class="text-xs font-medium text-slate-500">Jobs completed</dt>
              <dd class="mt-1 text-xl font-bold text-midnight">{{ provider.jobs_closed_count ?? closedJobs.length }}</dd>
            </div>
            <div class="bg-white px-4 py-3.5">
              <dt class="text-xs font-medium text-slate-500">In progress</dt>
              <dd class="mt-1 text-xl font-bold text-midnight">{{ provider.jobs_in_progress_count ?? inProgressJobs.length }}</dd>
            </div>
            <div class="bg-white px-4 py-3.5">
              <dt class="text-xs font-medium text-slate-500">Experience</dt>
              <dd class="mt-1 text-xl font-bold text-midnight">
                <template v-if="provider.years_of_experience">{{ provider.years_of_experience }}+ <span class="text-xs font-medium text-slate-500">years</span></template>
                <template v-else>—</template>
              </dd>
            </div>
          </dl>
        </section>

        <div class="grid grid-cols-1 lg:grid-cols-3 gap-6 items-start">
          <!-- ===== Main ===== -->
          <div class="lg:col-span-2 space-y-6">
            <section v-if="provider.bio" :class="cardClass">
              <h2 :class="[cardTitleClass, 'mb-3']">About</h2>
              <p class="text-sm leading-relaxed text-slate-600 whitespace-pre-wrap">{{ provider.bio }}</p>
            </section>

            <!-- Reviews / work history -->
            <section :class="cardClass">
              <h2 :class="[cardTitleClass, 'mb-4']">Work history</h2>
              <ul v-if="workItems.length" class="-mx-5 md:-mx-6 divide-y divide-slate-100">
                <li v-for="job in workItems" :key="job.contract_id" class="px-5 md:px-6 py-4">
                  <div class="flex items-start justify-between gap-4">
                    <div class="min-w-0">
                      <h3 class="font-semibold text-midnight line-clamp-1">{{ job.job_title || 'Contract' }}</h3>
                      <p class="mt-0.5 text-xs text-slate-500">
                        <template v-if="job.completed_at">{{ formatWorkDate(job.completed_at) }}</template>
                        <template v-else-if="job.started_at">Started {{ formatWorkDate(job.started_at) }}</template>
                      </p>
                    </div>
                    <div class="shrink-0 text-right">
                      <p v-if="job.amount != null" class="text-sm font-semibold text-midnight">{{ formatMoney(job.amount) }}</p>
                      <span class="mt-1 inline-block rounded-md px-2 py-0.5 text-[11px] font-semibold" :class="workStatus(job).cls">
                        {{ workStatus(job).label }}
                      </span>
                    </div>
                  </div>
                  <div v-if="job.review" class="mt-3 rounded-lg bg-slate-50 px-3 py-2.5">
                    <div class="flex items-center gap-1.5">
                      <span class="flex">
                        <span
                          v-for="i in 5"
                          :key="i"
                          class="material-symbols-outlined icon-fill text-sm"
                          :class="i <= job.review.score ? 'text-amber' : 'text-slate-300'"
                        >star</span>
                      </span>
                      <span v-if="job.review.rater_name" class="text-xs text-slate-500">{{ job.review.rater_name }}</span>
                    </div>
                    <p v-if="job.review.comment" class="mt-1 text-sm text-slate-600 leading-relaxed">“{{ job.review.comment }}”</p>
                  </div>
                </li>
              </ul>
              <p v-else class="text-sm text-slate-500">No jobs on SkillSpot yet.</p>
            </section>

            <section :class="cardClass">
              <h2 :class="[cardTitleClass, 'mb-4']">Experience</h2>
              <ol v-if="experiences.length">
                <li v-for="(exp, index) in experiences" :key="exp.id" class="flex gap-4 pb-6 last:pb-0">
                  <div class="flex flex-col items-center">
                    <span class="mt-1 size-9 shrink-0 rounded-lg bg-slate-100 flex items-center justify-center">
                      <span class="material-symbols-outlined text-[18px] text-slate-500">work</span>
                    </span>
                    <span v-if="index < experiences.length - 1" class="w-px flex-1 mt-2 bg-slate-200" />
                  </div>
                  <div class="min-w-0">
                    <h3 class="font-semibold text-midnight leading-snug">{{ exp.title }}</h3>
                    <p v-if="exp.company_name || exp.location" class="text-sm text-slate-600">
                      {{ [exp.company_name, exp.location].filter(Boolean).join(' · ') }}
                    </p>
                    <p class="text-xs text-slate-500 mt-1">
                      {{ formatExpDate(exp.start_date) }} – {{ exp.is_current ? 'Present' : formatExpDate(exp.end_date || '') }}
                    </p>
                    <p v-if="exp.description" class="text-sm text-slate-600 mt-2 leading-relaxed">{{ exp.description }}</p>
                  </div>
                </li>
              </ol>
              <p v-else class="text-sm text-slate-500">No experience listed yet.</p>
            </section>
          </div>

          <!-- ===== Sidebar ===== -->
          <aside class="space-y-6 lg:sticky lg:top-24">
            <section :class="cardClass">
              <h2 :class="[cardTitleClass, 'mb-4']">Skills</h2>
              <div v-if="displaySkills.length" class="flex flex-wrap gap-2">
                <span v-for="s in displaySkills" :key="s.id" class="rounded-lg bg-slate-100 px-3 py-1.5 text-sm font-medium text-midnight">
                  {{ s.name }}
                </span>
              </div>
              <p v-else class="text-sm text-slate-500">No skills listed.</p>
            </section>

            <section v-if="provider.certifications?.length || provider.is_verified" :class="cardClass">
              <h2 :class="[cardTitleClass, 'mb-4']">Verification</h2>
              <ul class="space-y-3 text-sm">
                <li v-if="provider.is_verified" class="flex items-center gap-3">
                  <span class="material-symbols-outlined text-[20px] text-emerald-600">verified_user</span>
                  <span class="text-midnight">Identity verified</span>
                </li>
                <li v-for="c in provider.certifications" :key="c.id" class="flex items-center gap-3">
                  <span class="material-symbols-outlined text-[20px] text-emerald-600">badge</span>
                  <span class="text-midnight">{{ c.name }}</span>
                </li>
              </ul>
            </section>

            <section v-if="provider.languages?.length" :class="cardClass">
              <h2 :class="[cardTitleClass, 'mb-4']">Languages</h2>
              <p class="text-sm text-midnight">{{ provider.languages.map((l) => l.name).join(', ') }}</p>
            </section>
          </aside>
        </div>
      </div>
    </div>
  </AppLayout>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { toast } from 'vue-sonner'
import { useAuthStore } from '@/stores/auth'
import { useMessagingStore } from '@/stores/messaging'
import { formatMoney } from '@/lib/utils'
import {
  profilesService,
  type PublicProviderDetail,
  type ProviderWorkItem,
} from '@/services/profiles'
import AppLayout from '@/components/AppLayout.vue'
import SectionLoader from '@/components/SectionLoader.vue'
import UserAvatar from '@/components/UserAvatar.vue'
import Button from '@/components/ui/Button.vue'

const cardClass = 'rounded-2xl border border-slate-200 bg-white p-5 md:p-6'
const cardTitleClass = 'text-base font-semibold text-midnight'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const messagingStore = useMessagingStore()
const loading = ref(true)
const provider = ref<PublicProviderDetail | null>(null)
const startingChat = ref(false)

const isSelf = computed(() => !!provider.value && provider.value.user_id === authStore.user?.id)

const displaySkills = computed(() => {
  if (!provider.value) return []
  if (provider.value.skills?.length) return provider.value.skills
  return provider.value.headline_skills || []
})

const experiences = computed(() => provider.value?.experiences ?? [])
const inProgressJobs = computed((): ProviderWorkItem[] => provider.value?.work_history?.in_progress ?? [])
const closedJobs = computed((): ProviderWorkItem[] => provider.value?.work_history?.closed ?? [])
/** Active work first, then finished jobs (with their reviews). */
const workItems = computed(() => [...inProgressJobs.value, ...closedJobs.value])

const AVAILABILITY: Record<string, { label: string; dot: string }> = {
  AVAILABLE: { label: 'Available for work', dot: 'bg-emerald-500' },
  BUSY: { label: 'Busy', dot: 'bg-amber' },
  UNAVAILABLE: { label: 'Not taking work', dot: 'bg-slate-400' },
}
const availabilityLabel = computed(() => {
  const a = provider.value?.availability || ''
  return AVAILABILITY[a]?.label ?? a.replace(/_/g, ' ').toLowerCase().replace(/^\w/, (m) => m.toUpperCase())
})
const availabilityDot = computed(() => AVAILABILITY[provider.value?.availability || '']?.dot ?? 'bg-slate-400')

function workStatus(job: ProviderWorkItem) {
  if (inProgressJobs.value.includes(job)) return { label: 'In progress', cls: 'bg-amber/15 text-amber-dark' }
  if (job.status === 'TERMINATED') return { label: 'Terminated', cls: 'bg-slate-100 text-slate-600' }
  return { label: 'Completed', cls: 'bg-emerald-50 text-emerald-700' }
}

function formatMemberSince(raw: string) {
  return new Date(raw).toLocaleDateString('en-US', { month: 'long', year: 'numeric' })
}

function formatExpDate(raw: string) {
  if (!raw) return ''
  return new Date(raw).toLocaleDateString('en-US', { month: 'short', year: 'numeric' })
}

function formatWorkDate(raw?: string | null) {
  if (!raw) return ''
  return new Date(raw).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
}

async function messageProvider() {
  if (!provider.value || startingChat.value) return
  startingChat.value = true
  try {
    const conv = await messagingStore.createConversation({ participant2_id: provider.value.user_id })
    if (conv?.id) await router.push({ name: 'conversation', params: { id: conv.id } })
  } catch (err: any) {
    toast.error(err?.response?.data?.detail || 'Could not start a chat')
  } finally {
    startingChat.value = false
  }
}

async function load() {
  const userId = route.params.userId as string
  if (!userId) return
  loading.value = true
  provider.value = null
  try {
    const res = await profilesService.getPublicProvider(userId)
    provider.value = res.data
  } catch {
    provider.value = null
  } finally {
    loading.value = false
  }
}

onMounted(load)
watch(() => route.params.userId, load)
</script>
