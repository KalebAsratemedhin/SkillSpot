<template>
  <AppLayout>
    <div v-if="pageLoading" class="mx-auto w-full max-w-[1200px] px-4 md:px-6 lg:px-10 py-8 space-y-6">
      <div class="h-4 w-32 rounded bg-slate-200 animate-pulse" />
      <div class="h-9 w-2/3 rounded bg-slate-200 animate-pulse" />
      <div class="h-20 rounded-2xl bg-slate-100 animate-pulse" />
      <div class="grid gap-6 lg:grid-cols-[minmax(0,1fr)_360px]">
        <div class="rounded-2xl border border-slate-200 bg-white px-6"><SectionLoader :lines="8" /></div>
        <div class="hidden lg:block rounded-2xl border border-slate-200 bg-white px-6"><SectionLoader :lines="5" /></div>
      </div>
    </div>

    <div v-else-if="!jobsStore.currentJob" class="mx-auto max-w-md px-4 py-24 text-center">
      <span class="material-symbols-outlined text-4xl text-slate-300">work_off</span>
      <p class="mt-2 font-semibold text-midnight">This job isn't available</p>
      <p class="mt-1 text-sm text-slate-500">It may have been removed, or you don't have access.</p>
      <Button class="mt-5" @click="router.push('/jobs')">Browse jobs</Button>
    </div>

    <template v-else>
      <!-- ================= Header band ================= -->
      <div class="border-b border-slate-200 bg-white">
        <div class="mx-auto w-full max-w-[1200px] px-4 md:px-6 lg:px-10 pt-6">
          <nav class="flex items-center gap-1.5 text-sm text-slate-500" aria-label="Breadcrumb">
            <router-link to="/jobs" class="text-slate-500 no-underline hover:text-midnight">Jobs</router-link>
            <template v-if="isJobOwner">
              <span class="text-slate-300">/</span>
              <router-link :to="{ name: 'jobs', query: { tab: 'mine' } }" class="text-slate-500 no-underline hover:text-midnight">My jobs</router-link>
            </template>
            <span class="text-slate-300">/</span>
            <span class="truncate text-slate-400">{{ jobsStore.currentJob.title }}</span>
          </nav>

          <div class="mt-4 flex flex-col gap-5 md:flex-row md:items-start md:justify-between">
            <div class="min-w-0">
              <div class="flex flex-wrap items-center gap-2.5 text-sm text-slate-500">
                <span class="inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-xs font-semibold" :class="jobStatusMeta.chip">
                  <span class="size-1.5 rounded-full" :class="jobStatusMeta.dot" />
                  {{ jobStatusMeta.label }}
                </span>
                <span>Posted {{ postedAgo }}</span>
              </div>
              <h1 class="mt-2.5 max-w-3xl text-[1.75rem] md:text-[2.125rem] font-bold leading-[1.15] tracking-tight text-midnight">
                {{ jobsStore.currentJob.title }}
              </h1>
              <div v-if="!isJobOwner && showClientProfileCard" class="mt-3 flex items-center gap-2 text-sm text-slate-600">
                <UserAvatar
                  :src="clientAvatarUrl"
                  :name="clientDisplayName"
                  size-class="size-6"
                  rounded-class="rounded-full"
                  fallback-class="bg-slate-200 text-midnight"
                  text-class="text-[9px] font-bold"
                />
                <span class="font-medium text-midnight">{{ clientDisplayName }}</span>
                <span v-if="clientRatingDisplay" class="inline-flex items-center gap-0.5 text-slate-500">
                  <span class="material-symbols-outlined icon-fill text-[14px] text-amber">star</span>
                  {{ clientRatingDisplay.average }} ({{ clientRatingDisplay.count }})
                </span>
              </div>
            </div>

            <div v-if="isJobOwner" class="flex shrink-0 items-center gap-2">
              <Select v-model="jobStatusValue">
                <SelectTrigger class="!h-10 !w-auto min-w-[9.5rem] !rounded-lg !border-slate-200 !bg-white !text-sm !text-midnight">
                  <SelectValue placeholder="Status" />
                </SelectTrigger>
                <SelectContent class="rounded-xl border border-slate-200 bg-white text-slate-900">
                  <SelectItem
                    v-for="opt in STATUS_OPTIONS"
                    :key="opt.value"
                    :value="opt.value"
                    class="focus:bg-slate-100 focus:text-slate-900 data-[highlighted]:bg-slate-100 data-[highlighted]:text-slate-900"
                  >
                    {{ opt.label }}
                  </SelectItem>
                </SelectContent>
              </Select>
              <Button variant="outline" class="h-10" @click="goEditJob">
                <span class="material-symbols-outlined text-[18px]">edit</span>
                Edit
              </Button>
              <div ref="ownerMenuRef" class="relative">
                <button
                  type="button"
                  class="grid size-10 place-items-center rounded-lg border border-slate-200 bg-white text-slate-500 hover:border-slate-300 hover:text-midnight"
                  :aria-expanded="ownerMenuOpen"
                  aria-haspopup="menu"
                  aria-label="More actions"
                  @click="ownerMenuOpen = !ownerMenuOpen"
                >
                  <span class="material-symbols-outlined text-xl">more_horiz</span>
                </button>
                <div
                  v-if="ownerMenuOpen"
                  role="menu"
                  class="absolute right-0 top-full z-30 mt-1 min-w-[11rem] rounded-xl border border-slate-200 bg-white p-1 shadow-lg"
                >
                  <button
                    type="button"
                    role="menuitem"
                    class="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm text-rose-600 hover:bg-rose-50"
                    @click="openDeleteFromMenu"
                  >
                    <span class="material-symbols-outlined text-lg">delete</span>
                    Delete job
                  </button>
                </div>
              </div>
            </div>
          </div>

          <!-- Spec strip -->
          <dl class="mt-6 grid grid-cols-2 overflow-hidden rounded-xl border border-slate-200 sm:grid-cols-4">
            <div v-for="(fact, i) in specFacts" :key="fact.label" :class="specCellClass(i)">
              <dt class="flex items-center gap-1.5 text-xs text-slate-500">
                <span class="material-symbols-outlined text-[15px] text-slate-400">{{ fact.icon }}</span>
                {{ fact.label }}
              </dt>
              <dd class="mt-1 truncate font-semibold tabular-nums text-midnight" :title="fact.value">{{ fact.value }}</dd>
            </div>
          </dl>

          <!-- Owner workspace tabs -->
          <div v-if="isJobOwner" class="mt-4 flex gap-6 overflow-x-auto" role="tablist">
            <button
              v-for="t in ownerViews"
              :key="t.id"
              type="button"
              role="tab"
              :aria-selected="view === t.id"
              class="-mb-px flex shrink-0 items-center gap-2 border-b-2 pb-3 pt-1 text-sm font-semibold transition-colors"
              :class="view === t.id ? 'border-midnight text-midnight' : 'border-transparent text-slate-500 hover:text-midnight'"
              @click="setView(t.id)"
            >
              {{ t.label }}
              <span
                v-if="t.badge"
                class="rounded-full px-1.5 text-[11px] font-semibold tabular-nums"
                :class="t.badgeTone"
              >{{ t.badge }}</span>
            </button>
          </div>
          <div v-else class="h-6" />
        </div>
      </div>

      <div class="mx-auto w-full max-w-[1200px] px-4 md:px-6 lg:px-10 py-6 md:py-8">
        <!-- ================= Overview ================= -->
        <div v-if="view === 'overview'" class="grid items-start gap-6 lg:grid-cols-[minmax(0,1fr)_360px] lg:gap-8">
          <div class="min-w-0 space-y-6">
            <section :class="cardClass">
              <div class="p-5 md:p-8">
                <h2 class="text-xs font-semibold uppercase tracking-wider text-slate-400">The job</h2>
                <p class="mt-3 whitespace-pre-line break-words text-[15px] leading-7 text-slate-700 md:text-base md:leading-8">
                  {{ jobsStore.currentJob.description }}
                </p>
              </div>
              <div v-if="jobTags.length" class="border-t border-slate-100 px-5 py-5 md:px-8">
                <h3 class="text-xs font-semibold uppercase tracking-wider text-slate-400">Skills needed</h3>
                <div class="mt-3 flex flex-wrap gap-2">
                  <span
                    v-for="tag in jobTags"
                    :key="tag"
                    class="inline-flex items-center gap-1.5 rounded-lg bg-slate-100 px-3 py-1.5 text-sm font-medium text-midnight"
                  >
                    <span
                      v-if="authStore.isProvider && !isJobOwner"
                      class="material-symbols-outlined text-[15px]"
                      :class="mySkillNames.has(tag.toLowerCase()) ? 'text-emerald-600' : 'text-slate-300'"
                      :title="mySkillNames.has(tag.toLowerCase()) ? 'On your profile' : 'Not on your profile'"
                    >{{ mySkillNames.has(tag.toLowerCase()) ? 'check_circle' : 'radio_button_unchecked' }}</span>
                    {{ tag }}
                  </span>
                </div>
                <p v-if="authStore.isProvider && !isJobOwner && mySkillNames.size" class="mt-2.5 text-xs text-slate-500">
                  You have {{ matchedSkillCount }} of {{ jobTags.length }} skills on your profile.
                </p>
              </div>
            </section>

            <!-- Provider's own proposal (main column so it reads in full) -->
            <section v-if="showProposalInMain && myApplication" :class="cardClass">
              <header class="flex flex-wrap items-center gap-3 border-b border-slate-100 px-5 py-4 md:px-8">
                <h2 class="text-base font-semibold text-midnight">Your proposal</h2>
                <span class="inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold" :class="applicationStatusClass(myApplication.status)">
                  {{ formatApplicationStatus(myApplication.status) }}
                </span>
                <span class="ml-auto text-xs text-slate-500">Sent {{ formatAppliedAt(myApplication.applied_at) }}</span>
              </header>

              <div class="px-5 py-6 md:px-8">
                <!-- Progress -->
                <ol class="flex items-start">
                  <li v-for="(step, i) in proposalSteps" :key="step.label" class="flex flex-1 items-start last:flex-none">
                    <div class="flex min-w-0 flex-col items-start gap-1.5">
                      <span
                        class="grid size-6 shrink-0 place-items-center rounded-full"
                        :class="step.state === 'done' ? 'bg-midnight text-white' : step.state === 'stop' ? 'bg-slate-200 text-slate-500' : 'border border-slate-300 bg-white'"
                      >
                        <span v-if="step.state !== 'todo'" class="material-symbols-outlined text-[14px]">{{ step.state === 'stop' ? 'close' : 'check' }}</span>
                      </span>
                      <p class="text-sm" :class="step.state === 'todo' ? 'text-slate-400' : 'font-medium text-midnight'">{{ step.label }}</p>
                      <p v-if="step.hint" class="max-w-[12rem] text-xs text-slate-500">{{ step.hint }}</p>
                    </div>
                    <span
                      v-if="i < proposalSteps.length - 1"
                      class="mx-3 mt-3 h-px flex-1"
                      :class="proposalSteps[i + 1].state === 'todo' ? 'bg-slate-200' : 'bg-midnight'"
                    />
                  </li>
                </ol>

                <!-- Numbers -->
                <dl class="mt-6 grid grid-cols-2 divide-x divide-slate-100 rounded-xl border border-slate-200">
                  <div class="px-4 py-3">
                    <dt class="text-xs text-slate-500">You offered</dt>
                    <dd class="mt-0.5 font-semibold tabular-nums text-midnight">
                      <template v-if="myApplication.proposed_rate != null && myApplication.proposed_rate !== ''">
                        ${{ Number(myApplication.proposed_rate).toLocaleString() }}{{ isHourlyJob ? '/hr' : '' }}
                      </template>
                      <template v-else>—</template>
                    </dd>
                  </div>
                  <div class="px-4 py-3">
                    <dt class="text-xs text-slate-500">Client's budget</dt>
                    <dd class="mt-0.5 font-semibold tabular-nums text-midnight">{{ jobBudgetAmount }}{{ isHourlyJob ? '/hr' : '' }}</dd>
                  </div>
                </dl>

                <!-- Letter -->
                <h3 class="mt-6 text-xs font-semibold uppercase tracking-wider text-slate-400">Your message</h3>
                <p
                  v-if="myApplication.cover_letter"
                  class="mt-2.5 whitespace-pre-line break-words text-[15px] leading-7 text-slate-700"
                >{{ myApplication.cover_letter }}</p>
                <p v-else class="mt-2.5 text-sm italic text-slate-400">You sent this proposal without a message.</p>
              </div>

              <footer
                v-if="myApplication.status === 'ACCEPTED' || myApplication.status === 'PENDING'"
                class="flex flex-wrap items-center gap-2 border-t border-slate-100 px-5 py-4 md:px-8"
              >
                <Button v-if="myApplication.status === 'ACCEPTED'" :disabled="messageLoading === 'client'" @click="messageClient">
                  Message {{ clientFirstName }}
                </Button>
                <p v-else class="flex-1 text-sm text-slate-500">{{ clientFirstName }} hasn't replied yet. You'll get a notification when they do.</p>
                <Button
                  v-if="myApplication.status === 'PENDING'"
                  variant="ghost"
                  class="text-slate-500 hover:bg-rose-50 hover:text-rose-600"
                  :loading="withdrawing"
                  @click="withdrawApplication"
                >
                  Withdraw proposal
                </Button>
              </footer>
            </section>

            <section v-if="!showProposalInMain && (jobAddressDisplay || hasJobLocation)" :class="[cardClass, 'overflow-hidden']">
              <div v-if="hasJobLocation" class="relative h-64 md:h-80">
                <LocationMap
                  :key="`job-map-${jobMapLat}-${jobMapLng}`"
                  :lat="jobMapLat"
                  :lng="jobMapLng"
                  :pinned="true"
                  :interactive="false"
                  :zoom="15"
                  :focus-zoom="15"
                  :tooltip="jobMapTooltip"
                />
              </div>
              <div class="flex items-center gap-3 px-5 py-4 md:px-8" :class="hasJobLocation ? 'border-t border-slate-100' : ''">
                <span class="grid size-9 shrink-0 place-items-center rounded-full bg-slate-100">
                  <span class="material-symbols-outlined text-[18px] text-midnight">location_on</span>
                </span>
                <div class="min-w-0 flex-1">
                  <p class="text-xs text-slate-500">Where the work is</p>
                  <p class="truncate text-sm font-semibold text-midnight">{{ jobAddressDisplay || 'Pinned on the map' }}</p>
                </div>
                <a
                  v-if="hasJobLocation"
                  :href="directionsUrl"
                  target="_blank"
                  rel="noopener noreferrer"
                  class="inline-flex h-9 shrink-0 items-center gap-1 rounded-lg border border-slate-200 px-3 text-sm font-semibold text-midnight no-underline hover:border-slate-300 hover:bg-slate-50"
                >
                  Directions
                  <span class="material-symbols-outlined text-[16px]">arrow_outward</span>
                </a>
              </div>
            </section>
          </div>

          <!-- ---------- Sidebar ---------- -->
          <aside class="space-y-4 lg:sticky lg:top-24">
            <!-- Owner: hiring snapshot -->
            <div v-if="isJobOwner" :class="[cardClass, 'p-5']">
              <p class="text-sm font-semibold text-midnight">Hiring</p>
              <div class="mt-4 grid grid-cols-3 gap-2 text-center">
                <button
                  v-for="stat in hiringStats"
                  :key="stat.label"
                  type="button"
                  class="rounded-xl bg-slate-50 px-2 py-3 transition-colors hover:bg-slate-100"
                  @click="openActivity(stat.filter)"
                >
                  <p class="text-xl font-bold tabular-nums text-midnight">{{ stat.value }}</p>
                  <p class="text-[11px] text-slate-500">{{ stat.label }}</p>
                </button>
              </div>
              <div class="mt-4 space-y-2">
                <Button v-if="activityCount" class="w-full" @click="openActivity('all')">See all activity</Button>
                <Button :variant="activityCount ? 'outline' : 'default'" class="w-full" @click="openInviteDrawer">
                  Invite providers
                </Button>
              </div>
            </div>

            <!-- Provider: invited -->
            <div v-else-if="authStore.isProvider && myInvitation" :class="[cardClass, 'overflow-hidden']">
              <div class="bg-midnight px-5 py-4 text-white">
                <p class="flex items-center gap-1.5 text-sm font-semibold">
                  <span class="material-symbols-outlined text-[18px]">mail</span>
                  {{ providerInvitationAccepted ? 'Interview' : `${clientFirstName} invited you` }}
                </p>
                <p class="mt-1 text-xs text-white/60">{{ formatDate(myInvitation.invited_at || myInvitation.created_at || '') }}</p>
              </div>
              <div class="p-5">
                <p v-if="myInvitation.message" class="whitespace-pre-line text-sm leading-relaxed text-slate-700">“{{ myInvitation.message }}”</p>
                <p class="text-sm text-slate-500" :class="myInvitation.message ? 'mt-3' : ''">
                  <template v-if="providerInvitationAccepted">You accepted, so you're in the interview stage. Talk details through in messages. The job starts once you both sign a contract.</template>
                  <template v-else-if="myInvitation.status === 'DECLINED'">You declined this invitation.</template>
                  <template v-else>Accepting opens a conversation with the client. It doesn't commit you to the job.</template>
                </p>
                <div class="mt-4 flex gap-2">
                  <template v-if="myInvitation.status === 'PENDING'">
                    <Button class="flex-1" :loading="inviteResponding === 'ACCEPTED'" :disabled="!!inviteResponding" @click="respondToInvitation('ACCEPTED')">Accept</Button>
                    <Button variant="outline" class="flex-1" :loading="inviteResponding === 'DECLINED'" :disabled="!!inviteResponding" @click="respondToInvitation('DECLINED')">Decline</Button>
                  </template>
                  <Button v-else-if="providerInvitationAccepted" class="flex-1" :disabled="messageLoading === 'client'" @click="messageClient">
                    Message {{ clientFirstName }}
                  </Button>
                </div>
              </div>
            </div>

            <!-- Provider who applied: the map moves here, the proposal takes the main column -->
            <section
              v-else-if="showProposalInMain && (jobAddressDisplay || hasJobLocation)"
              :class="[cardClass, 'overflow-hidden']"
            >
              <div v-if="hasJobLocation" class="relative h-48">
                <LocationMap
                  :key="`job-map-side-${jobMapLat}-${jobMapLng}`"
                  :lat="jobMapLat"
                  :lng="jobMapLng"
                  :pinned="true"
                  :interactive="false"
                  :zoom="14"
                  :focus-zoom="14"
                  :tooltip="jobMapTooltip"
                />
              </div>
              <div class="p-4" :class="hasJobLocation ? 'border-t border-slate-100' : ''">
                <p class="text-xs text-slate-500">Where the work is</p>
                <p class="mt-0.5 text-sm font-semibold text-midnight">{{ jobAddressDisplay || 'Pinned on the map' }}</p>
                <a
                  v-if="hasJobLocation"
                  :href="directionsUrl"
                  target="_blank"
                  rel="noopener noreferrer"
                  class="mt-2 inline-flex items-center gap-1 text-sm font-semibold text-slate-600 no-underline hover:text-midnight"
                >
                  Directions
                  <span class="material-symbols-outlined text-[16px]">arrow_outward</span>
                </a>
              </div>
            </section>

            <!-- Provider: apply -->
            <form
              v-else-if="providerCanApply"
              id="apply-form"
              :class="[cardClass, 'p-5']"
              @submit.prevent="handleApply"
            >
              <p class="text-sm font-semibold text-midnight">Send a proposal</p>
              <p class="mt-0.5 text-xs text-slate-500">The client sees your profile with it.</p>

              <label for="apply-rate" class="mt-4 mb-1.5 block text-xs font-semibold text-slate-600">
                {{ isHourlyJob ? 'Your hourly rate' : 'Your price for the job' }}
              </label>
              <div
                class="flex h-12 items-center rounded-xl border px-3.5 focus-within:border-midnight focus-within:ring-2 focus-within:ring-midnight/10"
                :class="applicationErrors.proposed_rate ? 'border-rose-400' : 'border-slate-200'"
              >
                <span class="text-slate-400">$</span>
                <input
                  id="apply-rate"
                  v-model="applicationForm.proposed_rate"
                  type="number"
                  inputmode="decimal"
                  step="0.01"
                  min="0"
                  :max="jobBudgetCeiling ?? undefined"
                  class="w-full min-w-0 bg-transparent px-1.5 text-lg font-semibold tabular-nums text-midnight outline-none placeholder:font-normal placeholder:text-slate-300 [appearance:textfield] [&::-webkit-inner-spin-button]:appearance-none [&::-webkit-outer-spin-button]:appearance-none"
                  :placeholder="jobBudgetCeiling != null ? String(jobBudgetCeiling) : '0'"
                  @blur="validateProposedRateField"
                />
                <span v-if="isHourlyJob" class="shrink-0 text-sm text-slate-400">/ hr</span>
              </div>
              <p v-if="applicationErrors.proposed_rate" class="mt-1 text-xs text-rose-600">{{ applicationErrors.proposed_rate }}</p>
              <p v-else-if="jobBudgetCeiling != null" class="mt-1 text-xs text-slate-500">
                Budget: up to ${{ jobBudgetCeiling.toLocaleString() }}{{ isHourlyJob ? '/hr' : '' }}
              </p>

              <label for="apply-message" class="mt-4 mb-1.5 block text-xs font-semibold text-slate-600">Message</label>
              <textarea
                id="apply-message"
                v-model="applicationForm.message"
                rows="6"
                class="w-full resize-y rounded-xl border px-3.5 py-3 text-sm leading-relaxed text-midnight outline-none placeholder:text-slate-400 focus:border-midnight focus:ring-2 focus:ring-midnight/10"
                :class="applicationErrors.message ? 'border-rose-400' : 'border-slate-200'"
                placeholder="Relevant experience, how you'd do it, and when you could start."
              />
              <p v-if="applicationErrors.message" class="mt-1 text-xs text-rose-600">{{ applicationErrors.message }}</p>

              <Button type="submit" :loading="jobsStore.loading" size="lg" class="mt-4 w-full">Send proposal</Button>
            </form>

            <!-- Signed out -->
            <div v-else-if="!authStore.isAuthenticated" :class="[cardClass, 'p-5']">
              <p class="text-sm font-semibold text-midnight">Interested in this job?</p>
              <p class="mt-1 text-sm text-slate-500">Sign in as a service provider to send a proposal.</p>
              <router-link :to="{ name: 'login', query: { redirect: route.fullPath } }" class="mt-4 block">
                <Button size="lg" class="w-full">Sign in to apply</Button>
              </router-link>
            </div>

            <!-- Activity on this job (what providers see) -->
            <div v-if="!isJobOwner" :class="[cardClass, 'p-5']">
              <p class="text-xs font-semibold uppercase tracking-wider text-slate-400">Activity on this job</p>
              <dl class="mt-3 grid grid-cols-2 gap-2">
                <div v-for="stat in publicActivity" :key="stat.label" class="rounded-xl bg-slate-50 px-3.5 py-3">
                  <dt class="flex items-center gap-1.5 text-xs text-slate-500">
                    <span class="material-symbols-outlined text-[15px] text-slate-400">{{ stat.icon }}</span>
                    {{ stat.label }}
                  </dt>
                  <dd class="mt-1 text-xl font-bold tabular-nums text-midnight">{{ stat.value }}</dd>
                </div>
              </dl>
              <p v-if="activityHint" class="mt-3 text-xs text-slate-500">{{ activityHint }}</p>
            </div>

            <!-- Client -->
            <div v-if="!isJobOwner && showClientProfileCard" :class="[cardClass, 'p-5']">
              <p class="text-xs font-semibold uppercase tracking-wider text-slate-400">About the client</p>
              <div class="mt-3 flex items-center gap-3">
                <UserAvatar
                  :src="clientAvatarUrl"
                  :name="clientDisplayName"
                  size-class="size-11"
                  rounded-class="rounded-full"
                  fallback-class="bg-slate-100 text-midnight"
                  text-class="text-sm font-bold"
                />
                <div class="min-w-0">
                  <p class="truncate font-semibold text-midnight">{{ clientDisplayName }}</p>
                  <p v-if="clientMemberSinceLabel" class="text-xs text-slate-500">Member since {{ clientMemberSinceLabel }}</p>
                </div>
              </div>
              <dl class="mt-4 space-y-2.5 border-t border-slate-100 pt-4 text-sm">
                <div v-if="clientProfileLocation" class="flex justify-between gap-3">
                  <dt class="text-slate-500">Location</dt>
                  <dd class="truncate text-right font-medium text-midnight">{{ clientProfileLocation }}</dd>
                </div>
                <div class="flex justify-between gap-3">
                  <dt class="text-slate-500">Rating</dt>
                  <dd v-if="clientRatingDisplay" class="inline-flex items-center gap-1 font-medium text-midnight">
                    <span class="material-symbols-outlined icon-fill text-[15px] text-amber">star</span>
                    {{ clientRatingDisplay.average }}
                    <span class="font-normal text-slate-500">({{ clientRatingDisplay.count }})</span>
                  </dd>
                  <dd v-else class="text-slate-500">No reviews yet</dd>
                </div>
              </dl>
            </div>
          </aside>
        </div>

        <!-- ================= Activity (owner) ================= -->
        <section v-else :class="[cardClass, 'overflow-hidden']">
          <HiringActivity
            v-model:filter="activityFilter"
            :job-id="jobsStore.currentJob.id"
            :applications="applicationsForThisJob"
            :invitations="invitationsForThisJob"
            :hourly="isHourlyJob"
            @changed="refreshApplications"
          >
            <template #actions>
              <Button size="sm" class="h-8" @click="openInviteDrawer">
                <span class="material-symbols-outlined text-[16px]">person_add</span>
                Invite providers
              </Button>
            </template>
            <template #empty>
              Invite providers who match this job to get things moving.
              <button type="button" class="ml-1 font-semibold text-midnight underline-offset-4 hover:underline" @click="openInviteDrawer">
                Find providers
              </button>
            </template>
          </HiringActivity>
        </section>
      </div>

      <!-- ================= Invite drawer (owner) ================= -->
      <Teleport to="body">
        <Transition
          enter-from-class="opacity-0"
          leave-to-class="opacity-0"
          enter-active-class="transition-opacity duration-200"
          leave-active-class="transition-opacity duration-150"
        >
          <div v-if="inviteDrawerOpen" class="fixed inset-0 z-50 bg-midnight/30" @click="inviteDrawerOpen = false" />
        </Transition>
        <Transition
          enter-from-class="translate-x-full"
          leave-to-class="translate-x-full"
          enter-active-class="transition-transform duration-300 ease-out"
          leave-active-class="transition-transform duration-200 ease-in"
        >
          <aside
            v-if="inviteDrawerOpen"
            class="fixed inset-y-0 right-0 z-50 flex w-full max-w-xl flex-col bg-white shadow-2xl"
            role="dialog"
            aria-modal="true"
            aria-label="Invite providers"
          >
            <header class="flex items-start justify-between gap-4 border-b border-slate-100 px-5 py-4">
              <div>
                <h2 class="text-lg font-semibold text-midnight">Invite providers</h2>
                <p class="mt-0.5 text-xs text-slate-500">When someone accepts, they move straight to Interview.</p>
              </div>
              <button
                type="button"
                class="grid size-9 place-items-center rounded-lg text-slate-500 hover:bg-slate-100 hover:text-midnight"
                aria-label="Close"
                @click="inviteDrawerOpen = false"
              >
                <span class="material-symbols-outlined">close</span>
              </button>
            </header>
            <div class="min-h-0 flex-1 overflow-y-auto">
            <div class="space-y-3 border-b border-slate-100 p-4 md:p-5">
              <div class="flex flex-col gap-2 sm:flex-row">
                <label class="flex h-10 flex-1 items-center gap-2 rounded-lg border border-slate-200 px-3 focus-within:border-slate-400">
                  <span class="material-symbols-outlined text-[18px] text-slate-400">search</span>
                  <input
                    v-model="inviteQuery"
                    type="search"
                    class="w-full bg-transparent text-sm text-midnight outline-none placeholder:text-slate-400"
                    placeholder="Search providers by name, skill or location"
                    @keydown.enter.prevent="runInviteSearch"
                  />
                </label>
                <Select :model-value="inviteOrdering" @update:model-value="onInviteOrderingChange">
                  <SelectTrigger class="!h-10 !w-full sm:!w-44 !rounded-lg !border-slate-200 !bg-white !text-sm !text-midnight">
                    <SelectValue placeholder="Top rated" />
                  </SelectTrigger>
                  <SelectContent class="rounded-xl border border-slate-200 bg-white text-slate-900">
                    <SelectItem value="-rating">Top rated</SelectItem>
                    <SelectItem value="hourly_rate">Rate: low to high</SelectItem>
                    <SelectItem value="-hourly_rate">Rate: high to low</SelectItem>
                  </SelectContent>
                </Select>
                <Button type="button" class="h-10" :disabled="inviteProvidersLoading" @click="runInviteSearch">Search</Button>
              </div>
              <div class="flex flex-wrap gap-1.5">
                <button
                  v-for="chip in inviteFilterChips"
                  :key="chip.id"
                  type="button"
                  class="rounded-full border px-3 py-1 text-xs font-medium transition-colors"
                  :class="inviteSkillFilter === chip.id ? 'border-midnight bg-midnight text-white' : 'border-slate-200 bg-white text-slate-600 hover:border-slate-300'"
                  @click="setInviteSkillFilter(chip.id)"
                >
                  {{ chip.label }}
                </button>
              </div>
            </div>

            <p class="px-4 pt-3 text-xs text-slate-500 md:px-5">
              {{ inviteProvidersLoading ? 'Loading…' : `${inviteProvidersTotal} provider${inviteProvidersTotal === 1 ? '' : 's'}` }}
            </p>
            <div v-if="inviteProvidersLoading && !inviteProviders.length" class="flex justify-center py-14">
              <span class="material-symbols-outlined animate-spin text-2xl text-slate-300">progress_activity</span>
            </div>
            <div v-else-if="!inviteProviders.length" class="px-5 py-14 text-center text-sm text-slate-500">
              No providers found. Try another search or skill.
            </div>
            <ul v-else class="divide-y divide-slate-100" :class="inviteProvidersLoading ? 'opacity-60' : ''">
              <li v-for="p in inviteProviders" :key="p.user_id" class="flex items-center gap-3.5 px-4 py-4 md:px-5">
                <UserAvatar
                  :src="p.avatar"
                  :name="p.full_name || 'Provider'"
                  size-class="size-11"
                  rounded-class="rounded-full"
                  fallback-class="bg-slate-100 text-midnight"
                  text-class="text-xs font-bold"
                />
                <div class="min-w-0 flex-1">
                  <p class="flex items-center gap-1 text-sm font-semibold text-midnight">
                    <router-link :to="`/providers/${p.user_id}`" class="truncate text-midnight no-underline hover:underline underline-offset-4">
                      {{ p.full_name || 'Provider' }}
                    </router-link>
                    <span v-if="p.is_verified" class="material-symbols-outlined icon-fill text-[15px] text-sky-500" title="Verified">verified</span>
                  </p>
                  <p class="mt-0.5 flex flex-wrap items-center gap-x-2 text-xs text-slate-500">
                    <span v-if="p.location">{{ p.location }}</span>
                    <span v-if="p.rating?.count > 0" class="inline-flex items-center gap-0.5">
                      <span class="material-symbols-outlined icon-fill text-[12px] text-amber">star</span>
                      {{ Number(p.rating.average).toFixed(1) }} ({{ p.rating.count }})
                    </span>
                    <span v-if="p.hourly_rate" class="font-medium text-midnight">${{ Number(p.hourly_rate).toLocaleString() }}/hr</span>
                  </p>
                  <div v-if="p.headline_skills?.length" class="mt-1.5 flex flex-wrap gap-1">
                    <span
                      v-for="s in p.headline_skills.slice(0, 4)"
                      :key="s.id"
                      class="rounded-md px-1.5 py-0.5 text-[11px]"
                      :class="jobSkillIds.has(s.id) ? 'bg-emerald-50 font-medium text-emerald-700' : 'bg-slate-100 text-slate-600'"
                    >{{ s.name }}</span>
                  </div>
                </div>
                <span v-if="isProviderInvited(p.user_id)" class="inline-flex shrink-0 items-center gap-1 text-xs font-semibold text-slate-500">
                  <span class="material-symbols-outlined text-[16px]">check</span>Invited
                </span>
                <span v-else-if="isProviderApplied(p.user_id)" class="shrink-0 text-xs font-semibold text-emerald-700">Applied</span>
                <Button
                  v-else
                  size="sm"
                  variant="outline"
                  class="shrink-0"
                  :loading="inviteLoadingId === p.user_id"
                  :disabled="!!inviteLoadingId"
                  @click="inviteProviderById(p.user_id)"
                >
                  Invite
                </Button>
              </li>
            </ul>
            <div v-if="inviteProvidersTotal > 0" class="border-t border-slate-100 p-4 md:px-5">
              <PaginationBar
                :current-page="invitePage"
                :total-pages="inviteTotalPages"
                :total-count="inviteProvidersTotal"
                :page-size="invitePageSize"
                :loading="inviteProvidersLoading"
                @go-to-page="goInvitePage"
                @update-page-size="onInvitePageSizeChange"
              />
            </div>
            </div>
            <footer class="border-t border-slate-100 p-4 md:px-5">
              <label for="invite-message" class="text-xs font-semibold text-slate-600">Note with your invites (optional)</label>
              <textarea
                id="invite-message"
                v-model="inviteMessage"
                rows="2"
                class="mt-1.5 w-full resize-none rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm text-midnight outline-none placeholder:text-slate-400 focus:border-midnight focus:ring-2 focus:ring-midnight/10"
                placeholder="Hi! Your profile looks like a great fit for this job."
                :disabled="!!inviteLoadingId"
              />
              <p v-if="inviteError" class="mt-1 text-xs text-rose-600">{{ inviteError }}</p>
            </footer>
          </aside>
        </Transition>
      </Teleport>
    </template>

    <Dialog v-model:open="showDeleteConfirm">
      <DialogContent class="sm:max-w-[425px]">
        <DialogHeader>
          <DialogTitle>Delete job post</DialogTitle>
          <DialogDescription>
            Are you sure you want to delete this job? This cannot be undone.
          </DialogDescription>
        </DialogHeader>
        <DialogFooter>
          <DialogClose as-child>
            <Button type="button" variant="outline">Cancel</Button>
          </DialogClose>
          <Button
            type="button"
            variant="default"
            class="bg-red-600 hover:bg-red-700 text-white"
            :loading="deleteLoading"
            @click="confirmDeleteJob"
          >
            Delete
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  </AppLayout>
</template>
<script setup lang="ts">
import { ref, onMounted, onBeforeUnmount, computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { onClickOutside } from '@vueuse/core'
import { useAuthStore } from '@/stores/auth'
import { useJobsStore } from '@/stores/jobs'
import { useMessagingStore } from '@/stores/messaging'
import AppLayout from '@/components/AppLayout.vue'
import SectionLoader from '@/components/SectionLoader.vue'
import UserAvatar from '@/components/UserAvatar.vue'
import LocationMap from '@/components/LocationMap.vue'
import Button from '@/components/ui/Button.vue'
import PaginationBar from '@/components/PaginationBar.vue'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogClose,
} from '@/components/ui/dialog'
import { toast } from 'vue-sonner'
import type { JobApplication } from '@/services/jobs'
import { jobAddressText, jobCoordinates, jobsService } from '@/services/jobs'
import { useProfilesStore } from '@/stores/profiles'
import HiringActivity, { type ActivityFilter } from '@/components/jobs/HiringActivity.vue'
import { profilesService, type PublicProvider } from '@/services/profiles'

import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const jobsStore = useJobsStore()
const messagingStore = useMessagingStore()
const messageLoading = ref<string | null>(null)
const showDeleteConfirm = ref(false)
const deleteLoading = ref(false)
const ownerMenuOpen = ref(false)
const ownerMenuRef = ref<HTMLElement | null>(null)

onClickOutside(ownerMenuRef, () => {
  ownerMenuOpen.value = false
})

function goEditJob() {
  ownerMenuOpen.value = false
  const id = jobsStore.currentJob?.id
  if (id) void router.push(`/jobs/${id}/edit`)
}

function openDeleteFromMenu() {
  ownerMenuOpen.value = false
  showDeleteConfirm.value = true
}

const jobStatusValue = computed({
  get: () => jobsStore.currentJob?.status ?? '',
  set: (value: string) => {
    if (value && jobsStore.currentJob) handleStatusChange(value)
  },
})

const applicationForm = ref({
  message: '',
  proposed_rate: '',
})

const applicationErrors = ref({
  message: '',
  proposed_rate: '',
})

watch(() => applicationForm.value.message, () => {
  applicationErrors.value.message = ''
})
watch(() => applicationForm.value.proposed_rate, () => {
  applicationErrors.value.proposed_rate = ''
})

const jobTags = computed(() => {
  const job = jobsStore.currentJob
  if (!job) return []
  if (job.tags?.length) return job.tags
  if (job.required_skills?.length) return job.required_skills.map((s: { name: string }) => s.name)
  return []
})

const jobAddressDisplay = computed(() => jobAddressText(jobsStore.currentJob))

const isHourlyJob = computed(() => {
  const job = jobsStore.currentJob
  return job?.payment_schedule === 'HOURLY' || job?.budget_type === 'hourly'
})

/** Max amount/rate the client set — providers must not propose above this. */
const jobBudgetCeiling = computed(() => {
  const job = jobsStore.currentJob
  if (!job) return null
  const raw = job.budget_max ?? job.budget_min
  if (raw == null) return null
  const max = Number(raw)
  if (!Number.isFinite(max)) return null
  return max
})

function proposedRateError(raw: string): string {
  const trimmed = String(raw ?? '').trim()
  if (!trimmed) return 'Proposed rate is required'
  const proposedRate = Number(trimmed)
  if (!Number.isFinite(proposedRate) || proposedRate < 0) {
    return 'Enter a valid proposed rate'
  }
  const ceiling = jobBudgetCeiling.value
  if (ceiling != null && proposedRate > ceiling) {
    const unit = isHourlyJob.value ? '/hr' : ''
    return `Must be $${ceiling.toLocaleString()}${unit} or less`
  }
  return ''
}

function validateProposedRateField() {
  applicationErrors.value.proposed_rate = proposedRateError(applicationForm.value.proposed_rate)
}
const myApplication = computed(() => jobsStore.currentJob?.my_application ?? null)

// ---- Presentation helpers ----
const cardClass = 'rounded-2xl border border-slate-200 bg-white'
const STATUS_OPTIONS = [
  { value: 'DRAFT', label: 'Draft' },
  { value: 'OPEN', label: 'Open' },
  { value: 'IN_PROGRESS', label: 'In progress' },
  { value: 'COMPLETED', label: 'Completed' },
  { value: 'CANCELLED', label: 'Cancelled' },
]
const STATUS_TONES: Record<string, { chip: string; dot: string }> = {
  OPEN: { chip: 'bg-emerald-50 text-emerald-700', dot: 'bg-emerald-500' },
  DRAFT: { chip: 'bg-slate-100 text-slate-600', dot: 'bg-slate-400' },
  IN_PROGRESS: { chip: 'bg-sky-50 text-sky-700', dot: 'bg-sky-500' },
  COMPLETED: { chip: 'bg-slate-100 text-slate-700', dot: 'bg-midnight' },
  CANCELLED: { chip: 'bg-rose-50 text-rose-700', dot: 'bg-rose-500' },
}
const jobStatusMeta = computed(() => {
  const status = jobsStore.currentJob?.status ?? ''
  return {
    label: STATUS_OPTIONS.find((o) => o.value === status)?.label ?? (status || 'Unknown'),
    ...(STATUS_TONES[status] ?? { chip: 'bg-slate-100 text-slate-600', dot: 'bg-slate-400' }),
  }
})

const postedAgo = computed(() => {
  const t = new Date(jobsStore.currentJob?.created_at ?? '').getTime()
  if (Number.isNaN(t)) return ''
  const mins = Math.max(0, Math.round((Date.now() - t) / 60000))
  if (mins < 1) return 'just now'
  if (mins < 60) return `${mins} min ago`
  const hrs = Math.round(mins / 60)
  if (hrs < 24) return `${hrs} hr${hrs === 1 ? '' : 's'} ago`
  const days = Math.round(hrs / 24)
  if (days < 30) return `${days} day${days === 1 ? '' : 's'} ago`
  return `on ${new Date(t).toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' })}`
})

/** Amount without the "/hr" or "fixed" suffix, for the big sidebar figure. */
const jobBudgetAmount = computed(() => {
  const job = jobsStore.currentJob
  if (!job) return ''
  const min = job.budget_min ?? 0
  const max = job.budget_max ?? min
  return min && max && min !== max
    ? `$${min.toLocaleString()}–${max.toLocaleString()}`
    : `$${(max || min).toLocaleString()}`
})

const directionsUrl = computed(() => {
  const c = jobCoordinates(jobsStore.currentJob)
  return c ? `https://www.openstreetmap.org/directions?to=${c.lat}%2C${c.lng}` : '#'
})

const providerCanApply = computed(() => {
  return (
    authStore.isAuthenticated &&
    authStore.isProvider &&
    !isJobOwner.value &&
    !providerHasInvitationForThisJob.value &&
    !myApplication.value
  )
})


function providerProfileId(app: JobApplication): string | null {
  return app.provider_summary?.user_id || (typeof app.provider === 'string' ? app.provider : null) || null
}

const clientProfile = computed(() => jobsStore.currentJob?.client_profile ?? null)

const clientDisplayName = computed(() => {
  const job = jobsStore.currentJob
  return (
    clientProfile.value?.full_name ||
    job?.client_name ||
    clientProfile.value?.email ||
    job?.client_email ||
    'Client'
  )
})

const clientAvatarUrl = computed(() => clientProfile.value?.avatar ?? null)

const clientProfileLocation = computed(() => {
  const loc = clientProfile.value?.location?.trim()
  return loc || null
})

const clientMemberSinceLabel = computed(() => {
  const raw = clientProfile.value?.member_since
  if (!raw) return null
  return new Date(raw).toLocaleDateString('en-US', { month: 'long', year: 'numeric' })
})

const clientRatingDisplay = computed(() => {
  const rating = jobsStore.currentJob?.client_rating
  if (!rating || rating.count <= 0 || rating.average == null) return null
  return {
    average: Number(rating.average).toFixed(1),
    count: rating.count,
  }
})

const showClientProfileCard = computed(() => {
  if (isJobOwner.value) return false
  const job = jobsStore.currentJob
  return !!(job?.client_profile || job?.client_name || job?.client_email)
})

const isJobOwner = computed(() => {
  const job = jobsStore.currentJob
  const user = authStore.user
  if (!job || !user) return false
  return job.client === user.id
})

const applicationsForThisJob = computed(() => {
  const jobId = jobsStore.currentJob?.id
  if (!jobId) return []
  const apps = jobsStore.applications
  if (!Array.isArray(apps)) return []
  return apps.filter((a: JobApplication) => {
    const appJob = a.job
    const appJobId = typeof appJob === 'object' && appJob != null ? (appJob as { id?: string }).id : appJob
    return String(appJobId) === String(jobId)
  })
})

const applicationsCountForJob = computed(() => {
  const job = jobsStore.currentJob
  if (job?.applications_count != null) return job.applications_count
  return applicationsForThisJob.value.length
})

const jobCoords = computed(() => jobCoordinates(jobsStore.currentJob))

const hasJobLocation = computed(() => jobCoords.value != null)

const jobMapLat = computed(() => jobCoords.value?.lat ?? null)

const jobMapLng = computed(() => jobCoords.value?.lng ?? null)

const jobMapTooltip = computed(() => jobAddressText(jobsStore.currentJob) || 'Job location')

const invitationsForThisJob = computed(() => {
  const jobId = jobsStore.currentJob?.id
  if (!jobId) return []
  const list = Array.isArray(jobsStore.invitations) ? jobsStore.invitations : []
  return list.filter((inv: { job: string | { id?: string }; id?: string }) => {
    const invJobId = typeof inv.job === 'object' && inv.job != null ? inv.job.id : inv.job
    return String(invJobId) === String(jobId)
  })
})

/** True when current user (provider) has received an invitation for this job — they should not apply. */
const providerHasInvitationForThisJob = computed(() => invitationsForThisJob.value.length > 0)

const providerInvitationAccepted = computed(() =>
  invitationsForThisJob.value.some((inv: { status?: string }) => inv.status === 'ACCEPTED')
)

// ================= Workspace views (owner) =================
type View = 'overview' | 'activity'
const view = computed<View>(() => {
  if (!isJobOwner.value) return 'overview'
  // Older links used separate proposals / invite views; both live in Activity now.
  const v = route.query.view
  return v === 'activity' || v === 'proposals' || v === 'invite' ? 'activity' : 'overview'
})

const activityFilter = ref<ActivityFilter>('all')
const inviteDrawerOpen = ref(false)

function openActivity(filter: ActivityFilter) {
  activityFilter.value = filter
  setView('activity')
}

function openInviteDrawer() {
  inviteDrawerOpen.value = true
  if (!inviteProviders.value.length && !inviteProvidersLoading.value) void fetchInviteProviders()
}

function onDrawerKey(e: KeyboardEvent) {
  if (e.key === 'Escape') inviteDrawerOpen.value = false
}
watch(inviteDrawerOpen, (open) => {
  document.body.style.overflow = open ? 'hidden' : ''
  if (open) window.addEventListener('keydown', onDrawerKey)
  else window.removeEventListener('keydown', onDrawerKey)
})
onBeforeUnmount(() => {
  document.body.style.overflow = ''
  window.removeEventListener('keydown', onDrawerKey)
})
function setView(v: View) {
  router.replace({ query: { ...route.query, view: v === 'overview' ? undefined : v } })
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

const newProposalCount = computed(() => applicationsForThisJob.value.filter((a) => a.status === 'PENDING').length)
/** Interview = accepted proposals + accepted invites (same stage, different way in). */
const interviewCount = computed(
  () =>
    applicationsForThisJob.value.filter((a) => a.status === 'ACCEPTED').length +
    invitationsForThisJob.value.filter((i) => i.status === 'ACCEPTED').length,
)
const pendingInviteCount = computed(() => invitationsForThisJob.value.filter((i) => i.status === 'PENDING').length)
const activityCount = computed(() => applicationsForThisJob.value.length + invitationsForThisJob.value.length)

const ownerViews = computed(() => [
  { id: 'overview' as const, label: 'Overview', badge: 0, badgeTone: '' },
  {
    id: 'activity' as const,
    label: 'Activity',
    badge: newProposalCount.value || activityCount.value,
    badgeTone: newProposalCount.value ? 'bg-sky-500 text-white' : 'bg-slate-100 text-slate-600',
  },
])

const hiringStats = computed(() => [
  { label: 'New', value: newProposalCount.value, filter: 'new' as ActivityFilter },
  { label: 'Invited', value: pendingInviteCount.value, filter: 'invited' as ActivityFilter },
  { label: 'Interview', value: interviewCount.value, filter: 'interview' as ActivityFilter },
])

const specFacts = computed(() => {
  const facts = [
    { icon: 'payments', label: isHourlyJob.value ? 'Hourly rate' : 'Fixed price', value: `${jobBudgetAmount.value}${isHourlyJob.value ? '/hr' : ''}` },
    { icon: 'location_on', label: 'Location', value: jobAddressDisplay.value?.split(',').slice(0, 2).join(',') || 'Not specified' },
    { icon: 'handyman', label: 'Skills', value: jobTags.value.length ? `${jobTags.value.length} required` : 'Any' },
    { icon: 'group', label: 'Proposals', value: String(applicationsCountForJob.value) },
  ]
  return facts
})
function specCellClass(i: number) {
  return [
    'min-w-0 bg-white px-4 py-3.5',
    i % 2 === 1 ? 'border-l border-slate-200' : '',
    i >= 2 ? 'border-t border-slate-200 sm:border-t-0' : '',
    i === 2 ? 'sm:border-l' : '',
  ].join(' ')
}

const jobSkillIds = computed(() => new Set((jobsStore.currentJob?.required_skills ?? []).map((s) => s.id)))

async function refreshApplications() {
  const id = jobsStore.currentJob?.id
  if (id) await jobsStore.fetchApplications(id)
}

/** Refetch without blanking the page (store.fetchJob clears currentJob first). */
async function reloadJob() {
  const id = jobsStore.currentJob?.id
  if (!id) return
  const { data } = await jobsService.get(id)
  jobsStore.currentJob = data
}

// ================= Provider side =================
const profilesStore = useProfilesStore()
const mySkillNames = computed(
  () => new Set((profilesStore.providerProfile?.skills ?? []).map((s: { name: string }) => s.name.toLowerCase())),
)
const matchedSkillCount = computed(() => jobTags.value.filter((t) => mySkillNames.value.has(t.toLowerCase())).length)

const clientFirstName = computed(() => clientDisplayName.value.split(' ')[0] || 'the client')

const myInvitation = computed(() => (isJobOwner.value ? null : invitationsForThisJob.value[0] ?? null))
const inviteResponding = ref<'ACCEPTED' | 'DECLINED' | null>(null)

async function respondToInvitation(status: 'ACCEPTED' | 'DECLINED') {
  const inv = myInvitation.value
  if (!inv) return
  inviteResponding.value = status
  try {
    await jobsStore.updateInvitation(inv.id, { status })
    await jobsStore.fetchInvitations({ job: jobsStore.currentJob!.id })
    toast.success(status === 'ACCEPTED' ? `You're in the interview stage. Message ${clientFirstName.value} to talk it through.` : 'Invitation declined.')
  } catch (err: any) {
    toast.error(err.response?.data?.error ?? 'Could not respond to the invitation.')
  } finally {
    inviteResponding.value = null
  }
}

async function messageClient() {
  const clientId = jobsStore.currentJob?.client
  if (!clientId) return
  messageLoading.value = 'client'
  try {
    const conv = await messagingStore.createConversation({ participant2_id: clientId, initial_message: '' })
    if (conv?.id) router.push(`/messages/${conv.id}`)
  } catch (err: any) {
    toast.error(err.response?.data?.detail ?? 'Could not open the conversation.')
  } finally {
    messageLoading.value = null
  }
}

// ---- Public activity counts (provider / visitor view) ----
const publicActivity = computed(() => {
  const job = jobsStore.currentJob
  const a = job?.activity_summary
  const fmt = (n: number | null | undefined) => (n == null ? '—' : String(n))
  return [
    { label: 'Proposals', icon: 'description', value: fmt(a?.proposals ?? job?.applications_count) },
    { label: 'Interviewing', icon: 'forum', value: fmt(a?.interviews ?? job?.accepted_applications_count) },
    { label: 'Invites sent', icon: 'send', value: fmt(a?.invites) },
    { label: 'Hired', icon: 'handshake', value: fmt(a?.hires) },
  ]
})

/** One line of context so the numbers mean something to a provider deciding whether to apply. */
const activityHint = computed(() => {
  const a = jobsStore.currentJob?.activity_summary
  if (!a) return ''
  if (a.hires > 0) return a.hires === 1 ? 'The client has already hired someone for this job.' : `The client has hired ${a.hires} providers for this job.`
  if (a.interviews > 0) return 'The client is actively interviewing.'
  if (!providerCanApply.value) return ''
  if (a.proposals === 0) return 'No one has applied yet. Be the first.'
  if (a.proposals < 5) return 'Few proposals so far, so yours will stand out.'
  return ''
})

/** Applied (not invited): the proposal gets the wide column so it reads in full; the map moves to the sidebar. */
const showProposalInMain = computed(
  () => authStore.isProvider && !isJobOwner.value && !!myApplication.value && !myInvitation.value,
)
const withdrawing = ref(false)

async function withdrawApplication() {
  const app = myApplication.value
  if (!app) return
  withdrawing.value = true
  try {
    await jobsStore.updateApplication(app.id, { status: 'WITHDRAWN' })
    await reloadJob()
    toast.success('Proposal withdrawn.')
  } catch (err: any) {
    toast.error(err.response?.data?.error ?? 'Could not withdraw the proposal.')
  } finally {
    withdrawing.value = false
  }
}

const proposalSteps = computed(() => {
  const status = myApplication.value?.status
  type Step = { label: string; hint?: string; state: 'done' | 'todo' | 'stop' }
  const steps: Step[] = [{ label: 'Proposal sent', hint: myApplication.value ? formatAppliedAt(myApplication.value.applied_at) : '', state: 'done' }]
  if (status === 'REJECTED') steps.push({ label: 'Not selected', hint: 'The client went with someone else.', state: 'stop' })
  else if (status === 'WITHDRAWN') steps.push({ label: 'Withdrawn', state: 'stop' })
  else {
    steps.push({
      label: 'Interview',
      hint: status === 'ACCEPTED' ? 'The client wants to talk. Message them.' : 'Waiting for the client to review',
      state: status === 'ACCEPTED' ? 'done' : 'todo',
    })
    steps.push({ label: 'Hired', hint: 'When you both sign a contract', state: 'todo' })
  }
  return steps
})

const jobSkillOptions = computed(() => {
  const skills = jobsStore.currentJob?.required_skills || []
  return skills.filter((s): s is { id: string; name: string } => !!s?.id && !!s?.name)
})

const inviteFilterChips = computed(() => [
  { id: '__all__', label: 'All providers' },
  ...(jobSkillOptions.value.length ? [{ id: '__job__', label: 'Match all job skills' }] : []),
  ...jobSkillOptions.value.map((s) => ({ id: s.id, label: s.name })),
])

const inviteQuery = ref('')
const inviteOrdering = ref('-rating')
/** __all__ = no skill filter; __job__ = any of job skills; else a skill id */
const inviteSkillFilter = ref<string>('__all__')
const inviteMessage = ref('')
const inviteError = ref('')
const inviteLoadingId = ref<string | null>(null)
const inviteProvidersLoading = ref(false)
const inviteProviders = ref<PublicProvider[]>([])
const inviteProvidersTotal = ref(0)
const invitePage = ref(1)
const invitePageSize = ref(10)

const inviteTotalPages = computed(() =>
  Math.max(1, Math.ceil(inviteProvidersTotal.value / invitePageSize.value))
)

const invitedProviderIds = computed(() => {
  const ids = new Set<string>()
  for (const inv of invitationsForThisJob.value) {
    const p = (inv as { provider?: string | { id?: string } }).provider
    if (typeof p === 'string' && p) ids.add(p)
    else if (p && typeof p === 'object' && p.id) ids.add(p.id)
  }
  return ids
})

const appliedProviderIds = computed(() => {
  const ids = new Set<string>()
  for (const app of applicationsForThisJob.value) {
    const id = providerProfileId(app)
    if (id) ids.add(id)
  }
  return ids
})

function isProviderInvited(userId: string) {
  return invitedProviderIds.value.has(userId)
}

function isProviderApplied(userId: string) {
  return appliedProviderIds.value.has(userId)
}

function inviteSkillsParam(): string[] | undefined {
  if (inviteSkillFilter.value === '__all__') return undefined
  if (inviteSkillFilter.value === '__job__') {
    const ids = jobSkillOptions.value.map((s) => s.id)
    return ids.length ? ids : undefined
  }
  return [inviteSkillFilter.value]
}

function setInviteSkillFilter(id: string) {
  if (inviteSkillFilter.value === id) return
  inviteSkillFilter.value = id
  invitePage.value = 1
  void fetchInviteProviders()
}

function runInviteSearch() {
  invitePage.value = 1
  void fetchInviteProviders()
}

function onInviteOrderingChange(value: string) {
  if (!value || value === inviteOrdering.value) return
  inviteOrdering.value = value
  invitePage.value = 1
  void fetchInviteProviders()
}

function goInvitePage(page: number) {
  invitePage.value = page
  void fetchInviteProviders()
}

function onInvitePageSizeChange(size: number) {
  invitePageSize.value = size
  invitePage.value = 1
  void fetchInviteProviders()
}

async function fetchInviteProviders() {
  if (!isJobOwner.value || !jobsStore.currentJob) {
    inviteProviders.value = []
    inviteProvidersTotal.value = 0
    return
  }
  inviteProvidersLoading.value = true
  inviteError.value = ''
  try {
    const q = inviteQuery.value.trim() || undefined
    const res = await profilesService.listPublicProviders({
      q,
      search: q,
      skills: inviteSkillsParam(),
      ordering: inviteOrdering.value,
      page: invitePage.value,
      page_size: invitePageSize.value,
    })
    const data = res.data
    if (Array.isArray(data)) {
      inviteProviders.value = data
      inviteProvidersTotal.value = data.length
    } else {
      inviteProviders.value = data.results || []
      inviteProvidersTotal.value = data.count ?? inviteProviders.value.length
    }
  } catch (err: any) {
    console.error('Invite provider search failed', err)
    inviteProviders.value = []
    inviteProvidersTotal.value = 0
    inviteError.value = err.response?.data?.detail || 'Failed to load providers.'
  } finally {
    inviteProvidersLoading.value = false
  }
}

function formatDate(dateString: string) {
  const date = new Date(dateString)
  const now = new Date()
  const diff = now.getTime() - date.getTime()
  const hours = Math.floor(diff / (1000 * 60 * 60))
  if (hours < 1) return 'just now'
  if (hours < 24) return `${hours} hour${hours > 1 ? 's' : ''} ago`
  const days = Math.floor(hours / 24)
  return `${days} day${days > 1 ? 's' : ''} ago`
}

function formatApplicationStatus(status: string) {
  // ACCEPTED = interview step; job stays OPEN until a contract is created.
  if (status === 'ACCEPTED') return 'Interview'
  const normalized = status.replace(/_/g, ' ').toLowerCase()
  return normalized.charAt(0).toUpperCase() + normalized.slice(1)
}

function applicationStatusClass(status: string) {
  if (status === 'ACCEPTED') return 'bg-emerald-50 text-emerald-700'
  if (status === 'REJECTED') return 'bg-rose-50 text-rose-700'
  if (status === 'WITHDRAWN') return 'bg-slate-100 text-slate-600'
  return 'bg-sky-50 text-sky-700'
}

function formatAppliedAt(dateString: string) {
  if (!dateString) return ''
  return new Date(dateString).toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  })
}

async function handleApply() {
  if (!jobsStore.currentJob) return

  applicationErrors.value.message = ''
  applicationErrors.value.proposed_rate = ''

  const message = (applicationForm.value.message ?? '').trim()
  const rawRate = String(applicationForm.value.proposed_rate ?? '').trim()
  let valid = true

  if (!message) {
    applicationErrors.value.message = 'Message is required'
    valid = false
  }

  if (!rawRate) {
    applicationErrors.value.proposed_rate = 'Proposed rate is required'
    valid = false
  } else {
    const rateErr = proposedRateError(rawRate)
    if (rateErr) {
      applicationErrors.value.proposed_rate = rateErr
      valid = false
    }
  }

  if (!valid) return

  const proposedRate = Number(rawRate)
  try {
    const jobId = jobsStore.currentJob.id
    await jobsStore.createApplication(jobId, {
      cover_letter: message,
      proposed_rate: proposedRate,
    })
    await reloadJob()
    toast.success('Proposal sent.')
    applicationForm.value = { message: '', proposed_rate: '' }
  } catch (err: any) {
    const data = err.response?.data
    if (data && typeof data === 'object') {
      if (data.cover_letter || data.message) {
        const val = data.cover_letter ?? data.message
        applicationErrors.value.message = Array.isArray(val) ? val[0] : String(val)
      }
      if (data.proposed_rate) {
        const val = data.proposed_rate
        applicationErrors.value.proposed_rate = Array.isArray(val) ? val[0] : String(val)
      }
      if (!applicationErrors.value.message && !applicationErrors.value.proposed_rate) {
        toast.error(data.error || 'Failed to apply for this job. Please try again.')
      }
    } else {
      toast.error('Failed to apply for this job. Please try again.')
    }
  }
}

async function handleStatusChange(newStatus: string) {
  if (!jobsStore.currentJob) return
  try {
    await jobsStore.updateJob(jobsStore.currentJob.id, { status: newStatus })
    toast.success('Job status updated.')
  } catch (err: any) {
    const msg = err.response?.data?.error ?? 'Failed to update status.'
    toast.error(msg)
  }
}

async function confirmDeleteJob() {
  const job = jobsStore.currentJob
  if (!job?.id || !isJobOwner.value) return
  deleteLoading.value = true
  try {
    await jobsStore.deleteJob(job.id)
    showDeleteConfirm.value = false
    toast.success('Job deleted.')
    await router.push({ name: 'jobs', query: { tab: 'mine' } })
  } catch (err: any) {
    const msg =
      err.response?.data?.error ??
      err.response?.data?.detail ??
      'Failed to delete job.'
    toast.error(msg)
  } finally {
    deleteLoading.value = false
  }
}

async function inviteProviderById(providerUserId: string) {
  if (!jobsStore.currentJob) return
  inviteError.value = ''
  inviteLoadingId.value = providerUserId
  try {
    await jobsStore.createInvitation({
      job: jobsStore.currentJob.id,
      provider: providerUserId,
      message: inviteMessage.value.trim() || undefined,
    })
    toast.success('Invitation sent successfully.')
    const jobId = jobsStore.currentJob?.id
    await jobsStore.fetchInvitations(jobId ? { job: jobId } : undefined)
  } catch (err: any) {
    inviteError.value =
      jobsStore.error ||
      err.response?.data?.provider?.[0] ||
      err.response?.data?.provider_email?.[0] ||
      err.response?.data?.detail ||
      'Failed to send invitation.'
    toast.error(inviteError.value)
  } finally {
    inviteLoadingId.value = null
  }
}

const pageLoading = ref(false)

async function loadJob() {
  const jobId = route.params.id as string
  if (!jobId) return
  pageLoading.value = true
  jobsStore.currentJob = null
  inviteProviders.value = []
  inviteProvidersTotal.value = 0
  inviteSkillFilter.value = '__all__'
  inviteQuery.value = ''
  invitePage.value = 1
  try {
    await jobsStore.fetchJob(jobId)
    if (isJobOwner.value) {
      await jobsStore.fetchApplications(jobId)
      await jobsStore.fetchInvitations({ job: jobId })
      await fetchInviteProviders()
    } else if (authStore.isProvider) {
      await jobsStore.fetchInvitations({ job: jobId })
      // Skills on the provider's profile power the "you have N of M skills" hint.
      if (!profilesStore.providerProfile) void profilesStore.fetchProviderProfile().catch(() => {})
    }
  } finally {
    pageLoading.value = false
  }
}

onMounted(loadJob)

watch(() => route.params.id, () => {
  if (route.name === 'job-detail') loadJob()
})
</script>
