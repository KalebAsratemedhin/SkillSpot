<template>
  <AppLayout>
    <div class="mx-auto w-full max-w-[1200px] px-4 md:px-6 lg:px-10 py-6 md:py-10">
      <router-link
        to="/contracts"
        class="mb-4 inline-flex items-center gap-1 text-sm font-semibold text-slate-500 hover:text-midnight"
      >
        <span class="material-symbols-outlined text-[18px]">arrow_back</span>
        Contracts
      </router-link>

      <!-- Loading -->
      <SkeletonPage v-if="loading && !contract" />

      <!-- Not found -->
      <div v-else-if="!contract" class="rounded-2xl border border-dashed border-slate-300 bg-white py-16 text-center">
        <span class="material-symbols-outlined text-4xl text-slate-300">contract</span>
        <p class="mt-2 font-semibold text-midnight">Contract not found</p>
        <p class="text-sm text-slate-500 mt-1">It may have been deleted, or you don't have access to it.</p>
        <Button variant="outline" class="mt-5 rounded-lg" @click="router.push('/contracts')">Back to contracts</Button>
      </div>

      <div v-else class="space-y-6">
        <!-- ===== Header ===== -->
        <section class="rounded-2xl border border-slate-200 bg-white p-5 md:p-8">
          <div class="flex flex-col lg:flex-row lg:items-start justify-between gap-6">
            <div class="min-w-0">
              <div class="flex flex-wrap items-center gap-2 text-xs">
                <span class="rounded-md px-2 py-0.5 font-semibold" :class="statusMeta.cls">{{ statusMeta.label }}</span>
                <span class="rounded-md bg-slate-100 px-2 py-0.5 font-semibold text-slate-600">{{ isHourly ? 'Hourly' : 'Fixed price' }}</span>
                <span class="font-mono text-slate-400">#SS-{{ contract.id.slice(0, 8).toUpperCase() }}</span>
              </div>
              <h1 class="mt-3 text-2xl md:text-3xl font-bold tracking-tight text-midnight">{{ contractTitle }}</h1>
              <router-link
                v-if="linkedJobId"
                :to="`/jobs/${linkedJobId}`"
                class="mt-1 inline-flex items-center gap-1 text-sm text-slate-500 hover:text-midnight"
              >
                <span class="material-symbols-outlined text-[16px]">work</span>
                {{ contract.job_title || linkedJob?.title || 'View job' }}
              </router-link>

              <!-- Parties -->
              <div class="mt-5 flex flex-wrap gap-x-8 gap-y-3">
                <div v-for="party in parties" :key="party.role" class="flex items-center gap-2.5">
                  <UserAvatar
                    :name="party.name"
                    size-class="size-9"
                    rounded-class="rounded-full"
                    fallback-class="bg-slate-100 text-midnight"
                    text-class="text-xs font-bold"
                  />
                  <div class="leading-tight">
                    <p class="text-[11px] text-slate-500">{{ party.role }}<template v-if="party.isMe"> · You</template></p>
                    <router-link
                      v-if="party.link"
                      :to="party.link"
                      class="text-sm font-semibold text-midnight hover:underline underline-offset-2"
                    >{{ party.name }}</router-link>
                    <p v-else class="text-sm font-semibold text-midnight">{{ party.name }}</p>
                    <ProviderBadge v-if="party.badge" :badge="party.badge" class="mt-1" />
                  </div>
                </div>
              </div>
            </div>

            <!-- Actions -->
            <div class="flex flex-wrap items-center gap-2 lg:justify-end shrink-0">
              <Button
                v-if="canSign"
                class="h-10 rounded-lg"
                :disabled="signLoading"
                @click="handleSign"
              >
                <span class="material-symbols-outlined text-[18px]" :class="signLoading ? 'animate-spin' : ''">{{ signLoading ? 'progress_activity' : 'draw' }}</span>
                Sign contract
              </Button>
              <Button
                v-if="isClient && canPayContract && isFixedPrice && !hasMilestones && !fixedPricePaid"
                class="h-10 rounded-lg"
                @click="openPay({ kind: 'fixed', amount: Number(contract.total_amount) })"
              >
                <span class="material-symbols-outlined text-[18px]">lock</span>
                Pay {{ formatMoney(contract.total_amount) }}
              </Button>
              <Button
                v-if="canCloseContract"
                class="h-10 rounded-lg"
                :disabled="closeContractLoading"
                @click="showCloseContractConfirm = true"
              >
                <span class="material-symbols-outlined text-[18px]">check_circle</span>
                Close contract
              </Button>
              <Button
                variant="outline"
                class="h-10 rounded-lg"
                :disabled="contactLoading"
                @click="openConversation"
              >
                <span class="material-symbols-outlined text-[18px]" :class="contactLoading ? 'animate-spin' : ''">{{ contactLoading ? 'progress_activity' : 'chat' }}</span>
                Message {{ isClient ? 'provider' : 'client' }}
              </Button>
              <div v-if="canEndContract || canDelete" ref="moreMenuRef" class="relative">
                <button
                  type="button"
                  class="size-10 rounded-lg border border-slate-200 flex items-center justify-center text-slate-600 hover:bg-slate-50"
                  aria-label="More actions"
                  aria-haspopup="menu"
                  :aria-expanded="moreMenuOpen"
                  @click="moreMenuOpen = !moreMenuOpen"
                >
                  <span class="material-symbols-outlined">more_horiz</span>
                </button>
                <div
                  v-if="moreMenuOpen"
                  role="menu"
                  class="absolute right-0 top-full mt-1 z-30 w-52 rounded-lg border border-slate-200 bg-white py-1 shadow-lg"
                >
                  <button
                    v-if="canEndContract"
                    type="button"
                    role="menuitem"
                    class="flex w-full items-center gap-2 px-3 py-2 text-sm text-slate-700 hover:bg-slate-50"
                    @click="moreMenuOpen = false; showEndContractConfirm = true"
                  >
                    <span class="material-symbols-outlined text-lg">flag</span>
                    End contract
                  </button>
                  <button
                    v-if="canDelete"
                    type="button"
                    role="menuitem"
                    class="flex w-full items-center gap-2 px-3 py-2 text-sm text-red-600 hover:bg-red-50"
                    @click="moreMenuOpen = false; showDeleteConfirm = true"
                  >
                    <span class="material-symbols-outlined text-lg">delete</span>
                    Delete contract
                  </button>
                </div>
              </div>
            </div>
          </div>

          <!-- Lifecycle -->
          <ol class="mt-8 grid grid-cols-4 gap-2">
            <li v-for="(step, i) in lifecycle" :key="step.label">
              <div
                class="h-1.5 rounded-full"
                :class="step.state === 'done' ? 'bg-midnight' : step.state === 'current' ? (contractEnded ? 'bg-red-400' : 'bg-amber') : 'bg-slate-200'"
              />
              <p
                class="mt-2 text-xs"
                :class="step.state === 'todo' ? 'text-slate-400' : 'font-semibold text-midnight'"
              >
                <span class="hidden sm:inline text-slate-400 font-normal">{{ i + 1 }}. </span>{{ step.label }}
              </p>
            </li>
          </ol>
        </section>

        <!-- ===== Notices ===== -->
        <div
          v-if="signatureNotice"
          class="flex items-start gap-3 rounded-xl border px-4 py-3"
          :class="canSign ? 'border-amber/40 bg-amber/10' : 'border-slate-200 bg-white'"
        >
          <span class="material-symbols-outlined text-[20px]" :class="canSign ? 'text-amber-dark' : 'text-slate-400'">draw</span>
          <p class="text-sm text-slate-700">{{ signatureNotice }}</p>
        </div>
        <div v-if="canConvertToFixed" class="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-amber/40 bg-amber/10 px-4 py-3">
          <div class="flex items-start gap-3 min-w-0">
            <span class="material-symbols-outlined text-[20px] text-amber-dark">warning</span>
            <p class="text-sm text-slate-700">
              This job is fixed price, but the contract was saved as hourly. Switch to fixed price to use milestones.
            </p>
          </div>
          <Button v-if="isClient" size="sm" class="rounded-lg shrink-0" :loading="convertScheduleLoading" @click="convertToFixed">
            Switch to fixed price
          </Button>
        </div>
        <div
          v-if="isFixedPrice && hasMilestones && milestonesSumMismatch && ['DRAFT', 'PENDING_SIGNATURES'].includes(contract.status)"
          class="flex items-start gap-3 rounded-xl border border-amber/40 bg-amber/10 px-4 py-3"
        >
          <span class="material-symbols-outlined text-[20px] text-amber-dark">info</span>
          <p class="text-sm text-slate-700">
            Milestones must add up to {{ formatMoney(contract.total_amount) }} before signing.
            {{ formatMoney(milestonesAllocated) }} allocated, {{ formatMoney(milestonesRemaining) }} remaining.
          </p>
        </div>
        <div
          v-if="(showReviewForClient || showReviewForProvider) && !showReviewModal"
          class="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-200 bg-white px-4 py-3"
        >
          <div class="flex items-start gap-3">
            <span class="material-symbols-outlined icon-fill text-[20px] text-amber">star</span>
            <div>
              <p class="text-sm font-semibold text-midnight">{{ showReviewForClient ? 'Rate the provider' : 'Rate the client' }}</p>
              <p class="text-xs text-slate-500">This contract is complete. How did it go?</p>
            </div>
          </div>
          <Button size="sm" class="rounded-lg" @click="openReviewModal">Leave a review</Button>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-3 gap-6 items-start">
          <!-- ===== Main column ===== -->
          <div class="lg:col-span-2 space-y-6">
            <!-- Milestones / time entries -->
            <section
              class="rounded-2xl border border-slate-200 bg-white"
              :class="openMilestoneMenuId ? 'relative z-20' : 'relative'"
            >
              <header class="flex items-center justify-between gap-3 px-5 md:px-6 pt-5 md:pt-6 pb-4">
                <div>
                  <h2 class="text-base font-semibold text-midnight">{{ isHourly ? 'Time entries' : 'Milestones' }}</h2>
                  <p v-if="isFixedPrice" class="text-xs text-slate-500 mt-0.5">
                    {{ formatMoney(milestonesAllocated) }} of {{ formatMoney(contract.total_amount) }} allocated
                    <span v-if="milestonesRemaining !== 0" class="text-amber-dark font-medium">· {{ formatMoney(milestonesRemaining) }} left</span>
                  </p>
                  <p v-else class="text-xs text-slate-500 mt-0.5">
                    {{ totalHours }}h logged<template v-if="contract.hourly_rate"> at {{ formatMoney(contract.hourly_rate) }}/hr</template>
                  </p>
                </div>
                <Button v-if="canEditMilestones" variant="outline" size="sm" class="rounded-lg" @click="openAddMilestone">
                  <span class="material-symbols-outlined text-base">add</span>
                  Add milestone
                </Button>
                <Button
                  v-else-if="isProvider && isHourly && canLogHours"
                  variant="outline"
                  size="sm"
                  class="rounded-lg"
                  @click="showAddTimeEntry = true"
                >
                  <span class="material-symbols-outlined text-base">add</span>
                  Log hours
                </Button>
              </header>

              <!-- Hourly -->
              <template v-if="isHourly">
                <p v-if="timeEntries.length === 0" class="px-5 md:px-6 pb-6 text-sm text-slate-500">
                  {{ isProvider
                    ? (canLogHours ? 'No hours logged yet. Use “Log hours” after each work session.' : 'You can log hours once both parties have signed.')
                    : 'No hours logged yet. The provider’s time will appear here for you to approve.' }}
                </p>
                <ul v-else class="divide-y divide-slate-100 border-t border-slate-100">
                  <li v-for="entry in timeEntries" :key="entry.id" class="flex flex-wrap items-center justify-between gap-3 px-5 md:px-6 py-4">
                    <div class="min-w-0">
                      <p class="text-sm font-semibold text-midnight">
                        {{ formatDate(entry.date) }} <span class="font-normal text-slate-500">· {{ entry.hours }}h</span>
                      </p>
                      <p v-if="entry.description" class="text-sm text-slate-600 mt-0.5">{{ entry.description }}</p>
                    </div>
                    <div class="flex items-center gap-3">
                      <span v-if="entry.amount != null" class="text-sm font-semibold text-midnight">{{ formatMoney(entry.amount) }}</span>
                      <span class="rounded-md px-2 py-0.5 text-[11px] font-semibold" :class="timeEntryStatusMeta(entry.status).cls">
                        {{ timeEntryStatusMeta(entry.status).label }}
                      </span>
                      <template v-if="isClient && entry.status === 'PENDING_APPROVAL'">
                        <Button variant="outline" size="sm" class="h-8 rounded-lg" @click="approveTimeEntry(entry.id)">Approve</Button>
                        <Button variant="outline" size="sm" class="h-8 rounded-lg text-red-600 hover:bg-red-50" @click="rejectTimeEntry(entry.id)">Reject</Button>
                      </template>
                    </div>
                  </li>
                </ul>
                <div
                  v-if="isClient && canPayContract && approvedUnpaidTimeEntries.length > 0"
                  class="flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 bg-slate-50 px-5 md:px-6 py-4 rounded-b-2xl"
                >
                  <p class="text-sm text-slate-600">
                    {{ approvedUnpaidTimeEntries.length }} approved entr{{ approvedUnpaidTimeEntries.length === 1 ? 'y' : 'ies' }} ready to pay
                  </p>
                  <Button class="rounded-lg" @click="openPay({ kind: 'hours', amount: totalUnpaidAmount, entries: approvedUnpaidTimeEntries })">
                    <span class="material-symbols-outlined text-[18px]">lock</span>
                    Pay {{ formatMoney(totalUnpaidAmount) }}
                  </Button>
                </div>
              </template>

              <!-- Fixed price -->
              <template v-else>
                <p v-if="milestones.length === 0" class="px-5 md:px-6 pb-6 text-sm text-slate-500">
                  <template v-if="canEditMilestones">
                    No milestones yet. Split the price into milestones, or leave it as a single payment of {{ formatMoney(contract.total_amount) }}.
                  </template>
                  <template v-else>Single payment of {{ formatMoney(contract.total_amount) }} when the work is complete.</template>
                </p>
                <ol v-else class="divide-y divide-slate-100 border-t border-slate-100">
                  <li
                    v-for="(m, i) in sortedMilestones"
                    :key="m.id"
                    class="flex items-start gap-4 px-5 md:px-6 py-4"
                    :class="openMilestoneMenuId === m.id ? 'relative z-30' : 'relative'"
                  >
                    <span
                      class="mt-0.5 size-7 shrink-0 rounded-full flex items-center justify-center text-xs font-bold"
                      :class="milestonePaid(m.id) ? 'bg-emerald-500 text-white' : m.status === 'COMPLETED' ? 'bg-midnight text-white' : 'bg-slate-100 text-slate-500'"
                    >
                      <span v-if="milestonePaid(m.id) || m.status === 'COMPLETED'" class="material-symbols-outlined text-[16px]">check</span>
                      <template v-else>{{ i + 1 }}</template>
                    </span>
                    <div class="min-w-0 flex-1">
                      <p class="text-sm font-semibold text-midnight">{{ m.title }}</p>
                      <p v-if="m.description" class="text-sm text-slate-600 mt-0.5">{{ m.description }}</p>
                      <div class="mt-1.5 flex flex-wrap items-center gap-2 text-xs text-slate-500">
                        <span class="rounded-md px-2 py-0.5 font-semibold" :class="milestoneStatusMeta(m).cls">{{ milestoneStatusMeta(m).label }}</span>
                        <span v-if="m.due_date">Due {{ formatDate(m.due_date) }}</span>
                      </div>
                    </div>
                    <div class="flex items-center gap-1 shrink-0">
                      <span class="text-sm font-semibold text-midnight mr-1">{{ formatMoney(m.amount) }}</span>
                      <button
                        v-if="canPayMilestone(m)"
                        type="button"
                        class="hidden sm:inline-flex h-8 items-center gap-1 rounded-lg bg-midnight px-3 text-xs font-semibold text-white hover:bg-midnight-light"
                        @click="openPay({ kind: 'milestone', amount: Number(m.amount), milestone: m })"
                      >
                        <span class="material-symbols-outlined text-[14px]">lock</span>
                        Pay
                      </button>
                      <div v-if="milestoneHasActions(m)" class="relative">
                        <button
                          type="button"
                          class="grid size-8 place-items-center rounded-lg text-slate-500 hover:bg-slate-100 hover:text-midnight transition-colors"
                          :class="openMilestoneMenuId === m.id ? 'bg-slate-100 text-midnight' : ''"
                          :aria-expanded="openMilestoneMenuId === m.id"
                          aria-haspopup="menu"
                          aria-label="Milestone actions"
                          @click.stop="openMilestoneMenuId = openMilestoneMenuId === m.id ? null : m.id"
                        >
                          <span class="material-symbols-outlined text-xl">more_vert</span>
                        </button>
                        <div
                          v-if="openMilestoneMenuId === m.id"
                          role="menu"
                          class="absolute right-0 top-full mt-1 z-50 min-w-[11rem] rounded-lg border border-slate-200 bg-white py-1 shadow-lg"
                          @click.stop
                        >
                          <button v-if="canEditMilestones" type="button" role="menuitem" :class="menuItemClass" @click="openEditMilestone(m); openMilestoneMenuId = null">
                            <span class="material-symbols-outlined text-lg">edit</span>Edit
                          </button>
                          <button
                            v-if="canUpdateMilestoneStatus && !milestonePaid(m.id) && m.status === 'PENDING'"
                            type="button"
                            role="menuitem"
                            :class="menuItemClass"
                            :disabled="milestoneStatusLoadingId === m.id"
                            @click="setMilestoneStatus(m.id, 'IN_PROGRESS'); openMilestoneMenuId = null"
                          >
                            <span class="material-symbols-outlined text-lg">play_arrow</span>Start
                          </button>
                          <button
                            v-if="canUpdateMilestoneStatus && !milestonePaid(m.id) && m.status !== 'CANCELLED' && m.status !== 'COMPLETED'"
                            type="button"
                            role="menuitem"
                            :class="menuItemClass"
                            :disabled="milestoneStatusLoadingId === m.id"
                            @click="setMilestoneStatus(m.id, 'COMPLETED'); openMilestoneMenuId = null"
                          >
                            <span class="material-symbols-outlined text-lg">check_circle</span>Mark complete
                          </button>
                          <button
                            v-if="canPayMilestone(m)"
                            type="button"
                            role="menuitem"
                            :class="[menuItemClass, 'sm:hidden']"
                            @click="openPay({ kind: 'milestone', amount: Number(m.amount), milestone: m }); openMilestoneMenuId = null"
                          >
                            <span class="material-symbols-outlined text-lg">payments</span>Pay
                          </button>
                          <button
                            v-if="canEditMilestones"
                            type="button"
                            role="menuitem"
                            class="flex w-full items-center gap-2 px-3 py-2 text-sm text-red-600 hover:bg-red-50"
                            @click="deleteMilestone(m.id); openMilestoneMenuId = null"
                          >
                            <span class="material-symbols-outlined text-lg">delete</span>Delete
                          </button>
                        </div>
                      </div>
                    </div>
                  </li>
                </ol>
              </template>
            </section>

            <!-- Scope & terms -->
            <section class="rounded-2xl border border-slate-200 bg-white p-5 md:p-6 space-y-5">
              <div>
                <h2 class="text-base font-semibold text-midnight mb-2">Scope of work</h2>
                <p class="text-sm leading-relaxed text-slate-600 whitespace-pre-wrap">{{ contract.description || 'No description provided.' }}</p>
              </div>
              <div class="border-t border-slate-100 pt-5">
                <h2 class="text-base font-semibold text-midnight mb-2">Terms</h2>
                <p class="text-sm leading-relaxed text-slate-600 whitespace-pre-wrap">{{ contract.terms || 'No additional terms.' }}</p>
              </div>
            </section>

            <!-- Reviews -->
            <section v-if="contractRatingsList.length" class="rounded-2xl border border-slate-200 bg-white p-5 md:p-6">
              <h2 class="text-base font-semibold text-midnight mb-4">Reviews</h2>
              <ul class="space-y-4">
                <li v-for="r in contractRatingsList" :key="r.id">
                  <div class="flex items-center gap-2">
                    <span class="flex">
                      <span
                        v-for="i in 5"
                        :key="i"
                        class="material-symbols-outlined icon-fill text-sm"
                        :class="i <= r.score ? 'text-amber' : 'text-slate-300'"
                      >star</span>
                    </span>
                    <span class="text-xs text-slate-500">
                      {{ r.rating_type === 'CLIENT_TO_PROVIDER' ? 'Client → provider' : 'Provider → client' }} · {{ formatDate(r.created_at) }}
                    </span>
                  </div>
                  <p v-if="r.comment" class="mt-1 text-sm text-slate-600">“{{ r.comment }}”</p>
                </li>
              </ul>
            </section>
          </div>

          <!-- ===== Sidebar ===== -->
          <aside class="space-y-6 lg:sticky lg:top-24">
            <!-- Summary -->
            <section class="rounded-2xl border border-slate-200 bg-white p-5 md:p-6">
              <template v-if="isHourly">
                <p class="text-xs font-medium text-slate-500">Paid so far</p>
                <p class="mt-1 text-3xl font-bold text-midnight">{{ formatMoney(paidTotal) }}</p>
              </template>
              <template v-else>
                <p class="text-xs font-medium text-slate-500">Contract value</p>
                <p class="mt-1 text-3xl font-bold text-midnight">{{ formatMoney(contract.total_amount) }}</p>
                <div class="mt-4 h-2 w-full overflow-hidden rounded-full bg-slate-100">
                  <div class="h-full rounded-full bg-emerald-500 transition-all" :style="{ width: `${paidPercent}%` }" />
                </div>
                <div class="mt-2 flex justify-between text-xs">
                  <span class="text-slate-600"><span class="font-semibold text-midnight">{{ formatMoney(paidTotal) }}</span> paid</span>
                  <span class="text-slate-500">{{ formatMoney(Math.max(0, Number(contract.total_amount) - paidTotal)) }} left</span>
                </div>
              </template>
              <dl class="mt-5 space-y-2.5 border-t border-slate-100 pt-4 text-sm">
                <div v-if="isHourly && contract.hourly_rate" class="flex justify-between gap-3">
                  <dt class="text-slate-500">Hourly rate</dt>
                  <dd class="font-medium text-midnight">{{ formatMoney(contract.hourly_rate) }}/hr</dd>
                </div>
                <div class="flex justify-between gap-3">
                  <dt class="text-slate-500">Start date</dt>
                  <dd class="font-medium text-midnight">{{ formatDate(contract.start_date || contract.created_at) }}</dd>
                </div>
                <div class="flex justify-between gap-3">
                  <dt class="text-slate-500">End date</dt>
                  <dd class="font-medium text-midnight">{{ contract.end_date ? formatDate(contract.end_date) : 'Open-ended' }}</dd>
                </div>
                <div class="flex justify-between gap-3">
                  <dt class="text-slate-500">Created</dt>
                  <dd class="font-medium text-midnight">{{ formatDate(contract.created_at) }}</dd>
                </div>
              </dl>
            </section>

            <!-- Due now -->
            <section v-if="isClient && dueItems.length" class="overflow-hidden rounded-2xl border border-slate-200 bg-white">
              <div class="px-5 pb-4 pt-5 md:px-6">
                <p class="text-sm text-slate-500">Due now</p>
                <p class="mt-0.5 text-2xl font-bold tracking-tight tabular-nums text-midnight">{{ formatMoney(dueTotal) }}</p>
                <p v-if="upcomingMilestoneCount" class="mt-1 text-xs text-slate-500">
                  {{ upcomingMilestoneCount }} more milestone{{ upcomingMilestoneCount === 1 ? '' : 's' }} due once the work is marked complete
                </p>
              </div>
              <ul class="divide-y divide-slate-100 border-t border-slate-100">
                <li v-for="d in dueItems" :key="d.key" class="flex items-center gap-3 px-5 py-3 md:px-6">
                  <div class="min-w-0 flex-1 leading-tight">
                    <p class="truncate text-sm font-medium text-midnight">{{ d.title }}</p>
                    <p class="text-xs text-slate-500">{{ d.sub }}</p>
                  </div>
                  <Button size="sm" class="h-8 shrink-0 rounded-lg px-3 text-xs" @click="openPay(d.item)">
                    Pay {{ formatMoney(d.item.amount) }}
                  </Button>
                </li>
              </ul>
            </section>

            <!-- Signatures -->
            <section class="rounded-2xl border border-slate-200 bg-white p-5 md:p-6">
              <h2 class="text-base font-semibold text-midnight mb-4">Signatures</h2>
              <ul class="space-y-3">
                <li v-for="sig in signatureRows" :key="sig.role" class="flex items-center gap-3">
                  <span
                    class="size-8 shrink-0 rounded-full flex items-center justify-center"
                    :class="sig.signed ? 'bg-emerald-50 text-emerald-600' : 'bg-slate-100 text-slate-400'"
                  >
                    <span class="material-symbols-outlined text-[18px]">{{ sig.signed ? 'check' : 'schedule' }}</span>
                  </span>
                  <div class="min-w-0 leading-tight">
                    <p class="text-sm font-medium text-midnight truncate">{{ sig.name }}</p>
                    <p class="text-xs text-slate-500">
                      {{ sig.role }} · {{ sig.signed ? (sig.signedAt ? `Signed ${formatDate(sig.signedAt)}` : 'Signed') : 'Not signed yet' }}
                    </p>
                  </div>
                </li>
              </ul>
            </section>

            <!-- Payment history -->
            <section class="rounded-2xl border border-slate-200 bg-white p-5 md:p-6">
              <h2 class="text-base font-semibold text-midnight mb-4">Payment history</h2>
              <p v-if="payments.length === 0" class="text-sm text-slate-500">No payments yet.</p>
              <ul v-else class="space-y-3">
                <li v-for="payment in payments" :key="payment.id" class="flex items-center gap-3">
                  <span
                    class="size-2 shrink-0 rounded-full"
                    :class="isPaymentComplete(payment) ? 'bg-emerald-500' : 'bg-amber'"
                  />
                  <div class="min-w-0 flex-1 leading-tight">
                    <p class="text-sm font-medium text-midnight truncate">{{ paymentLabel(payment) }}</p>
                    <p class="text-xs text-slate-500">
                      {{ formatDate(payment.created_at) }} · {{ isPaymentComplete(payment) ? 'Paid' : 'Pending' }}
                    </p>
                  </div>
                  <span class="text-sm font-semibold text-midnight">{{ formatMoney(payment.amount) }}</span>
                </li>
              </ul>
            </section>
          </aside>
        </div>
      </div>
    </div>

    <!-- Dialogs -->
    <PayDialog
      v-if="contract"
      v-model:open="payOpen"
      :contract="contract"
      :item="payItem"
    />

    <Dialog v-model:open="showCloseContractConfirm">
      <DialogContent class="sm:max-w-[425px]">
        <DialogHeader>
          <DialogTitle>Close contract</DialogTitle>
          <DialogDescription>
            Mark this contract as complete? You'll be asked to leave a review for the provider. This action cannot be undone.
          </DialogDescription>
        </DialogHeader>
          <!-- Approved work must be paid before closing -->
          <div v-if="isBlockedByUnpaid" class="rounded-xl border border-amber/30 bg-amber/5 p-4">
            <p class="flex items-start gap-2 text-sm font-semibold text-midnight">
              <span class="material-symbols-outlined text-[18px] text-amber-dark">{{ outstanding?.processing ? 'hourglass_top' : 'payments' }}</span>
              {{ outstanding?.processing ? 'A payment is still processing' : 'Settle approved work first' }}
            </p>
            <ul class="mt-3 divide-y divide-amber/15 text-sm">
              <li v-for="m in outstanding?.milestones" :key="m.id" class="flex items-center justify-between gap-3 py-2">
                <span class="min-w-0 truncate text-slate-700">{{ m.title }}</span>
                <span class="shrink-0 font-semibold tabular-nums text-midnight">{{ formatMoney(m.amount) }}</span>
              </li>
              <li v-if="outstanding?.time_entries" class="flex items-center justify-between gap-3 py-2">
                <span class="text-slate-700">{{ Number(outstanding.hours) }} approved hour{{ Number(outstanding.hours) === 1 ? '' : 's' }}</span>
              </li>
            </ul>
            <p class="mt-2 flex items-center justify-between border-t border-amber/20 pt-2 text-sm">
              <span class="text-slate-500">Owed</span>
              <span class="font-bold tabular-nums text-midnight">{{ formatMoney(outstanding?.amount ?? 0) }}</span>
            </p>
            <p class="mt-3 text-xs leading-relaxed text-slate-500">
              <template v-if="outstanding?.processing">You can close the contract once the payment clears.</template>
              <template v-else-if="isClient">Approved milestones and hours must be paid before the contract can close. Work that isn't approved doesn't need to be paid.</template>
              <template v-else>The client needs to pay for approved milestones and hours before the contract can close.</template>
            </p>
          </div>
        <DialogFooter>
          <DialogClose as-child>
            <Button type="button" variant="outline">Cancel</Button>
          </DialogClose>
          <Button
            v-if="isBlockedByUnpaid && isClient && !outstanding?.processing && dueItems.length"
            type="button"
            @click="payOutstandingFrom('close')"
          >
            <span class="material-symbols-outlined text-[18px]">lock</span>
            Pay {{ formatMoney(dueItems[0].item.amount) }}{{ dueItems.length > 1 ? ' first' : '' }}
          </Button>
          <Button
            v-else
            type="button"
            variant="default"
            :disabled="isBlockedByUnpaid"
            :loading="closeContractLoading"
            @click="confirmCloseContract"
          >
            Close contract
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
    <Dialog v-model:open="showEndContractConfirm">
      <DialogContent class="sm:max-w-[425px]">
        <DialogHeader>
          <DialogTitle>End contract</DialogTitle>
          <DialogDescription>
            Terminate this contract? No further work will be required. This action cannot be undone.
          </DialogDescription>
        </DialogHeader>
          <!-- Approved work must be paid before closing -->
          <div v-if="isBlockedByUnpaid" class="rounded-xl border border-amber/30 bg-amber/5 p-4">
            <p class="flex items-start gap-2 text-sm font-semibold text-midnight">
              <span class="material-symbols-outlined text-[18px] text-amber-dark">{{ outstanding?.processing ? 'hourglass_top' : 'payments' }}</span>
              {{ outstanding?.processing ? 'A payment is still processing' : 'Settle approved work first' }}
            </p>
            <ul class="mt-3 divide-y divide-amber/15 text-sm">
              <li v-for="m in outstanding?.milestones" :key="m.id" class="flex items-center justify-between gap-3 py-2">
                <span class="min-w-0 truncate text-slate-700">{{ m.title }}</span>
                <span class="shrink-0 font-semibold tabular-nums text-midnight">{{ formatMoney(m.amount) }}</span>
              </li>
              <li v-if="outstanding?.time_entries" class="flex items-center justify-between gap-3 py-2">
                <span class="text-slate-700">{{ Number(outstanding.hours) }} approved hour{{ Number(outstanding.hours) === 1 ? '' : 's' }}</span>
              </li>
            </ul>
            <p class="mt-2 flex items-center justify-between border-t border-amber/20 pt-2 text-sm">
              <span class="text-slate-500">Owed</span>
              <span class="font-bold tabular-nums text-midnight">{{ formatMoney(outstanding?.amount ?? 0) }}</span>
            </p>
            <p class="mt-3 text-xs leading-relaxed text-slate-500">
              <template v-if="outstanding?.processing">You can close the contract once the payment clears.</template>
              <template v-else-if="isClient">Approved milestones and hours must be paid before the contract can close. Work that isn't approved doesn't need to be paid.</template>
              <template v-else>The client needs to pay for approved milestones and hours before the contract can close.</template>
            </p>
          </div>
        <DialogFooter>
          <DialogClose as-child>
            <Button type="button" variant="outline">Cancel</Button>
          </DialogClose>
          <Button
            v-if="isBlockedByUnpaid && isClient && !outstanding?.processing && dueItems.length"
            type="button"
            @click="payOutstandingFrom('end')"
          >
            <span class="material-symbols-outlined text-[18px]">lock</span>
            Pay {{ formatMoney(dueItems[0].item.amount) }}{{ dueItems.length > 1 ? ' first' : '' }}
          </Button>
          <Button
            v-else
            type="button"
            variant="default"
            :disabled="isBlockedByUnpaid"
            :loading="endContractLoading"
            @click="confirmEndContract"
          >
            End contract
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
    <ReviewDialog
      v-if="contract && reviewTypeRef"
      v-model:open="showReviewModal"
      :type="reviewTypeRef"
      :counterpart-name="reviewCounterpartName"
      :contract-title="contract.title || contract.job_title || 'Contract'"
      :submitting="reviewSubmitting"
      @submit="submitReview"
    />
    <Dialog v-model:open="showDeleteConfirm">
      <DialogContent class="sm:max-w-[425px]">
        <DialogHeader>
          <DialogTitle>Delete contract</DialogTitle>
          <DialogDescription>
            Are you sure you want to delete this contract? This action cannot be undone.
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
            @click="confirmDelete"
          >
            Delete
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
    <Dialog v-model:open="showAddTimeEntry">
      <DialogContent class="sm:max-w-[425px]">
        <DialogHeader>
          <DialogTitle>Log hours</DialogTitle>
          <DialogDescription>
            Enter the date and hours worked for this contract.
          </DialogDescription>
        </DialogHeader>
        <div class="grid gap-4 py-4">
          <div class="grid gap-2">
            <label class="text-sm font-medium text-slate-700">Date</label>
            <DatePicker v-model="newTimeEntry.date" :min="timeEntryMinDate" :clearable="false" />
          </div>
          <div class="grid gap-2">
            <label class="text-sm font-medium text-slate-700">Hours</label>
            <input
              v-model.number="newTimeEntry.hours"
              type="number"
              step="0.25"
              min="0.25"
              class="w-full px-3 py-2 rounded-lg bg-white border border-slate-200 text-midnight"
            />
          </div>
          <div class="grid gap-2">
            <label class="text-sm font-medium text-slate-700">Description (optional)</label>
            <textarea
              v-model="newTimeEntry.description"
              rows="2"
              class="w-full px-3 py-2 rounded-lg bg-white border border-slate-200 text-midnight"
              placeholder="What did you work on?"
            />
          </div>
        </div>
        <DialogFooter>
          <DialogClose as-child>
            <Button type="button" variant="outline">Cancel</Button>
          </DialogClose>
          <Button
            type="button"
            variant="default"
            :loading="addTimeEntryLoading"
            @click="submitTimeEntry"
          >
            Log hours
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
    <Dialog v-model:open="showMilestoneDialog" @update:open="(v: boolean) => !v && resetMilestoneForm()">
      <DialogContent class="sm:max-w-[425px]">
        <DialogHeader>
          <DialogTitle>{{ editingMilestoneId ? 'Edit milestone' : 'Add milestone' }}</DialogTitle>
          <DialogDescription>
            Split the fixed price into milestones. Amounts must sum to ${{ contract?.total_amount?.toLocaleString() }} before signing.
          </DialogDescription>
        </DialogHeader>
        <div class="grid gap-4 py-4">
          <div class="grid gap-2">
            <label class="text-sm font-medium text-slate-700">Title</label>
            <input
              v-model="milestoneForm.title"
              type="text"
              class="w-full px-3 py-2 rounded-lg bg-white border border-slate-200 text-midnight"
              placeholder="e.g. Design mockups"
            />
          </div>
          <div class="grid gap-2">
            <label class="text-sm font-medium text-slate-700">Amount ($)</label>
            <input
              v-model.number="milestoneForm.amount"
              type="number"
              min="0"
              step="0.01"
              class="w-full px-3 py-2 rounded-lg bg-white border border-slate-200 text-midnight"
            />
          </div>
          <div class="grid gap-2">
            <label class="text-sm font-medium text-slate-700">Due date (optional)</label>
            <DatePicker v-model="milestoneForm.due_date" placeholder="No due date" />
          </div>
          <div class="grid gap-2">
            <label class="text-sm font-medium text-slate-700">Description (optional)</label>
            <textarea
              v-model="milestoneForm.description"
              rows="2"
              class="w-full px-3 py-2 rounded-lg bg-white border border-slate-200 text-midnight"
              placeholder="What is included in this milestone?"
            />
          </div>
        </div>
        <DialogFooter>
          <DialogClose as-child>
            <Button type="button" variant="outline">Cancel</Button>
          </DialogClose>
          <Button
            type="button"
            variant="default"
            :loading="milestoneSaving"
            @click="submitMilestone"
          >
            {{ editingMilestoneId ? 'Save' : 'Add milestone' }}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  </AppLayout>
</template>

<script setup lang="ts">
import { ref, computed, reactive, onMounted, onUnmounted, watch } from 'vue'
import ProviderBadge from '@/components/ProviderBadge.vue'
import { useRoute, useRouter } from 'vue-router'
import { onClickOutside } from '@vueuse/core'
import { formatMoney } from '@/lib/utils'
import UserAvatar from '@/components/UserAvatar.vue'
import { useAuthStore } from '@/stores/auth'
import { useMessagingStore } from '@/stores/messaging'
import { contractsService, type Contract, type ContractMilestone, type TimeEntry } from '@/services/contracts'
import { jobsService, type Job } from '@/services/jobs'
import { paymentsService, type Payment } from '@/services/payments'
import { ratingsService, type Rating, type RatingType } from '@/services/ratings'
import AppLayout from '@/components/AppLayout.vue'
import SkeletonPage from '@/components/skeleton/SkeletonPage.vue'
import DatePicker from '@/components/ui/DatePicker.vue'
import Button from '@/components/ui/Button.vue'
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
import PayDialog, { type PayItem } from '@/components/contracts/PayDialog.vue'
import ReviewDialog from '@/components/contracts/ReviewDialog.vue'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const messagingStore = useMessagingStore()
const contract = ref<Contract | null>(null)
const milestones = ref<ContractMilestone[]>([])
const timeEntries = ref<TimeEntry[]>([])
const payments = ref<Payment[]>([])
const loading = ref(false)
const contactLoading = ref(false)
const signLoading = ref(false)
const deleteLoading = ref(false)
const endContractLoading = ref(false)
const closeContractLoading = ref(false)
const showCloseContractConfirm = ref(false)
const showDeleteConfirm = ref(false)
const showEndContractConfirm = ref(false)
const showAddTimeEntry = ref(false)
const showMilestoneDialog = ref(false)
const editingMilestoneId = ref<string | null>(null)
const openMilestoneMenuId = ref<string | null>(null)
const milestoneSaving = ref(false)
const milestoneStatusLoadingId = ref<string | null>(null)
const milestoneForm = reactive({ title: '', amount: 0, due_date: '', description: '' })
const contractRatings = ref<Rating[]>([])
const showReviewModal = ref(false)
const reviewSubmitting = ref(false)
const reviewTypeRef = ref<RatingType | null>(null)
const addTimeEntryLoading = ref(false)
const convertScheduleLoading = ref(false)
const linkedJob = ref<Job | null>(null)
const newTimeEntry = reactive({ date: '', hours: 0, description: '' })

const menuItemClass =
  'flex w-full items-center gap-2 px-3 py-2 text-sm text-slate-700 hover:bg-slate-50 disabled:opacity-50'

/* ---------- Header helpers ---------- */
const moreMenuOpen = ref(false)
const moreMenuRef = ref<HTMLElement | null>(null)
onClickOutside(moreMenuRef, () => {
  moreMenuOpen.value = false
})

const CONTRACT_STATUS: Record<string, { label: string; cls: string }> = {
  DRAFT: { label: 'Draft', cls: 'bg-slate-100 text-slate-600' },
  PENDING_SIGNATURES: { label: 'Awaiting signatures', cls: 'bg-amber/15 text-amber-dark' },
  ACTIVE: { label: 'Active', cls: 'bg-emerald-50 text-emerald-700' },
  COMPLETED: { label: 'Completed', cls: 'bg-slate-100 text-slate-700' },
  TERMINATED: { label: 'Terminated', cls: 'bg-red-50 text-red-700' },
  CANCELLED: { label: 'Cancelled', cls: 'bg-red-50 text-red-700' },
}
const statusMeta = computed(() => {
  const st = contract.value?.status ?? ''
  return CONTRACT_STATUS[st] ?? { label: st.replace(/_/g, ' ').toLowerCase(), cls: 'bg-slate-100 text-slate-600' }
})
const contractEnded = computed(() => ['TERMINATED', 'CANCELLED'].includes(contract.value?.status ?? ''))

/** Draft → Signatures → Active → Completed (or Ended). */
const lifecycle = computed(() => {
  const order = ['DRAFT', 'PENDING_SIGNATURES', 'ACTIVE', 'COMPLETED']
  const st = contract.value?.status ?? 'DRAFT'
  // An ended contract stopped while active.
  const idx = contractEnded.value ? 3 : Math.max(0, order.indexOf(st))
  const labels = ['Draft', 'Signatures', 'Active', contractEnded.value ? statusMeta.value.label : 'Completed']
  return labels.map((label, i) => ({
    label,
    state: i < idx || (i === idx && st === 'COMPLETED') ? 'done' : i === idx ? 'current' : 'todo',
  }))
})

const linkedJobId = computed(() => (contract.value ? getJobId(contract.value) : undefined))

const parties = computed(() => {
  const c = contract.value
  if (!c) return []
  const me = String(authStore.user?.id ?? '')
  return [
    { role: 'Client', name: c.client_name || c.client_email || 'Client', isMe: String(c.client) === me, link: null as string | null, badge: null },
    {
      role: 'Provider',
      name: c.provider_name || c.provider_email || 'Provider',
      badge: c.provider_badge ?? null,
      isMe: String(c.provider) === me,
      link: String(c.provider) === me ? null : `/providers/${c.provider}`,
    },
  ]
})

const signatureRows = computed(() => {
  const c = contract.value
  if (!c) return []
  const sigFor = (userId: string) => (c.signatures ?? []).find((s) => String(s.signer) === String(userId))
  const clientSig = sigFor(c.client)
  const providerSig = sigFor(c.provider)
  return [
    { role: 'Client', name: parties.value[0]?.name ?? 'Client', signed: !!(c.signed_by_client || clientSig?.is_signed), signedAt: clientSig?.signed_at },
    { role: 'Provider', name: parties.value[1]?.name ?? 'Provider', signed: !!(c.signed_by_provider || providerSig?.is_signed), signedAt: providerSig?.signed_at },
  ]
})

const signatureNotice = computed(() => {
  const c = contract.value
  if (!c || !['DRAFT', 'PENDING_SIGNATURES'].includes(c.status)) return ''
  const [client, provider] = signatureRows.value
  if (canSign.value) {
    const other = isClient.value ? provider : client
    return other?.signed
      ? `${other.name} has signed. Sign to make this contract active.`
      : 'Review the details below, then sign. The contract becomes active once both of you sign.'
  }
  const waitingOn = !client?.signed ? client : !provider?.signed ? provider : null
  return waitingOn ? `Waiting for ${waitingOn.name} to sign.` : ''
})

/* ---------- Work & money helpers ---------- */
const totalHours = computed(() =>
  Math.round(timeEntries.value.reduce((sum, e) => sum + Number(e.hours || 0), 0) * 100) / 100,
)

const TIME_ENTRY_STATUS: Record<string, { label: string; cls: string }> = {
  PAID: { label: 'Paid', cls: 'bg-emerald-50 text-emerald-700' },
  APPROVED: { label: 'Approved', cls: 'bg-sky-50 text-sky-700' },
  PENDING_APPROVAL: { label: 'Pending approval', cls: 'bg-amber/15 text-amber-dark' },
  REJECTED: { label: 'Rejected', cls: 'bg-red-50 text-red-700' },
}
function timeEntryStatusMeta(st: string) {
  return TIME_ENTRY_STATUS[st] ?? { label: st, cls: 'bg-slate-100 text-slate-600' }
}

function milestoneStatusMeta(m: ContractMilestone) {
  if (milestonePaid(m.id)) return { label: 'Paid', cls: 'bg-emerald-50 text-emerald-700' }
  const map: Record<string, string> = {
    PENDING: 'bg-slate-100 text-slate-600',
    IN_PROGRESS: 'bg-sky-50 text-sky-700',
    COMPLETED: 'bg-amber/15 text-amber-dark',
    CANCELLED: 'bg-red-50 text-red-700',
  }
  return { label: milestoneStatusLabel(m.status), cls: map[m.status] ?? 'bg-slate-100 text-slate-600' }
}

function isPaymentComplete(p: Payment) {
  return String(p.status).toUpperCase() === 'COMPLETED'
}

function paymentLabel(p: Payment) {
  const msId = p.milestone_id || p.milestone
  if (msId) return milestones.value.find((m) => m.id === msId)?.title || 'Milestone payment'
  if (p.time_entry_id || p.time_entry) return 'Hours payment'
  return p.description || 'Payment'
}

// ---------------- Closing needs approved work paid ----------------
const outstanding = computed(() => contract.value?.outstanding ?? null)
const isBlockedByUnpaid = computed(
  () => !!outstanding.value && (outstanding.value.milestones.length > 0 || outstanding.value.time_entries > 0),
)
/** From the close/end dialog: pay the first thing owed (the dialog reopens with what's left). */
function payOutstandingFrom(which: 'close' | 'end') {
  if (which === 'close') showCloseContractConfirm.value = false
  else showEndContractConfirm.value = false
  const first = dueItems.value[0]
  if (first) openPay(first.item)
}

// ---------------- Paying ----------------
const payOpen = ref(false)
const payItem = ref<PayItem | null>(null)
function openPay(item: PayItem) {
  payItem.value = item
  payOpen.value = true
}

/** Everything the client can pay right now, one row each. */
const dueItems = computed(() => {
  const c = contract.value
  if (!c || !isClient.value || !canPayContract.value) return []
  const rows: { key: string; title: string; sub: string; item: PayItem }[] = []
  if (isFixedPrice.value && !hasMilestones.value && !fixedPricePaid.value) {
    rows.push({ key: 'fixed', title: 'Full contract amount', sub: 'Single payment', item: { kind: 'fixed', amount: Number(c.total_amount) } })
  }
  for (const m of unpaidMilestones.value) {
    rows.push({ key: m.id, title: m.title, sub: 'Milestone complete', item: { kind: 'milestone', amount: Number(m.amount), milestone: m } })
  }
  if (!isFixedPrice.value && approvedUnpaidTimeEntries.value.length) {
    const hours = approvedUnpaidTimeEntries.value.reduce((t, e) => t + Number(e.hours ?? 0), 0)
    rows.push({
      key: 'hours',
      title: `${hours.toLocaleString()} approved hour${hours === 1 ? '' : 's'}`,
      sub: `${approvedUnpaidTimeEntries.value.length} time entr${approvedUnpaidTimeEntries.value.length === 1 ? 'y' : 'ies'}`,
      item: { kind: 'hours', amount: totalUnpaidAmount.value, entries: approvedUnpaidTimeEntries.value },
    })
  }
  return rows
})
const dueTotal = computed(() => dueItems.value.reduce((t, d) => t + d.item.amount, 0))
const upcomingMilestoneCount = computed(() =>
  milestones.value.filter((m) => !milestonePaid(m.id) && m.status !== 'COMPLETED' && m.status !== 'CANCELLED').length,
)

/** Back from Stripe checkout. */
function handlePaymentReturn() {
  const flag = route.query.payment
  if (!flag) return
  if (flag === 'success') {
    toast.success('Payment received. It may take a moment to show as completed.')
    // Stripe's webhook can land a few seconds after the redirect.
    window.setTimeout(() => void loadContract(), 4000)
  }
  else if (flag === 'cancelled') toast('Checkout cancelled. You have not been charged.')
  const { payment: _drop, ...rest } = route.query
  router.replace({ query: rest })
}

const paidTotal = computed(() =>
  payments.value.filter(isPaymentComplete).reduce((sum, p) => sum + Number(p.amount || 0), 0),
)
const paidPercent = computed(() => {
  const total = Number(contract.value?.total_amount || 0)
  if (!total) return 0
  return Math.min(100, Math.round((paidTotal.value / total) * 100))
})

const approvedUnpaidTimeEntries = computed(() => {
  return timeEntries.value.filter(
    (e: TimeEntry) => e.status === 'APPROVED' && !timeEntryPaid(e.id)
  )
})
const totalUnpaidAmount = computed(() => {
  return approvedUnpaidTimeEntries.value.reduce(
    (sum: number, e: TimeEntry) => sum + Number(e.amount ?? 0),
    0
  )
})

const timeEntryMinDate = computed(() => {
  const d = new Date()
  return d.toISOString().slice(0, 10)
})

const paymentSchedule = computed(() =>
  String(contract.value?.payment_schedule ?? 'FIXED').toUpperCase()
)
const isFixedPrice = computed(() => paymentSchedule.value === 'FIXED')
const isHourly = computed(() => paymentSchedule.value === 'HOURLY')
const hasMilestones = computed(() => milestones.value.length > 0)

const linkedJobIsFixed = computed(() => {
  const j = linkedJob.value
  if (!j) return false
  if (j.payment_schedule === 'FIXED' || j.budget_type === 'fixed') return true
  if (j.payment_schedule === 'HOURLY' || j.budget_type === 'hourly') return false
  return false
})

const canConvertToFixed = computed(() => {
  const c = contract.value
  if (!c || !isHourly.value || !linkedJobIsFixed.value) return false
  if (['COMPLETED', 'TERMINATED', 'CANCELLED'].includes(c.status)) return false
  return timeEntries.value.length === 0
})

const sortedMilestones = computed(() =>
  [...milestones.value].sort((a, b) => (a.order ?? 0) - (b.order ?? 0) || a.title.localeCompare(b.title))
)

const milestonesAllocated = computed(() => {
  const c = contract.value
  if (c?.milestones_allocated != null) return Number(c.milestones_allocated)
  return milestones.value.reduce((sum, m) => sum + Number(m.amount ?? 0), 0)
})

const milestonesRemaining = computed(() => {
  const c = contract.value
  if (c?.milestones_remaining != null) return Number(c.milestones_remaining)
  if (!c) return 0
  return Number(c.total_amount) - milestonesAllocated.value
})

const milestonesSumMismatch = computed(() => {
  if (!hasMilestones.value || !contract.value) return false
  return Math.abs(milestonesAllocated.value - Number(contract.value.total_amount)) > 0.009
})

const fixedPricePaid = computed(() => {
  if (!isFixedPrice.value) return false
  return payments.value.some(
    (p: Payment) =>
      !p.milestone && !p.milestone_id && (p.status === 'COMPLETED' || p.status === 'completed')
  )
})

async function convertToFixed() {
  const c = contract.value
  if (!c?.id || !canConvertToFixed.value || !isClient.value) return
  convertScheduleLoading.value = true
  try {
    await contractsService.update(c.id, {
      payment_schedule: 'FIXED',
      hourly_rate: null,
    })
    toast.success('Contract switched to fixed price. You can add milestones now.')
    await loadContract()
  } catch (err: any) {
    const data = err.response?.data
    const msg =
      data?.payment_schedule?.[0] ??
      data?.detail ??
      data?.error ??
      'Failed to switch payment schedule.'
    toast.error(String(msg))
  } finally {
    convertScheduleLoading.value = false
  }
}

const unpaidMilestones = computed(() =>
  sortedMilestones.value.filter((m) => canPayMilestone(m))
)

const canEditMilestones = computed(() => {
  const c = contract.value
  if (!c || !isClient.value || !isFixedPrice.value) return false
  if (!['DRAFT', 'PENDING_SIGNATURES'].includes(c.status)) return false
  return !payments.value.some(
    (p: Payment) =>
      (p.milestone || p.milestone_id) && (p.status === 'COMPLETED' || p.status === 'completed')
  )
})

const canUpdateMilestoneStatus = computed(() => {
  const c = contract.value
  if (!c || !isFixedPrice.value) return false
  if (!(isClient.value || isProvider.value)) return false
  return ['ACTIVE', 'PENDING_SIGNATURES', 'DRAFT'].includes(c.status)
})

const isProvider = computed(() => {
  const c = contract.value
  if (!c || !authStore.user) return false
  const providerId = typeof c.provider === 'object' && c.provider !== null && 'id' in c.provider ? (c.provider as { id: string }).id : c.provider
  return providerId === authStore.user?.id
})

function timeEntryPaid(entryId: string): boolean {
  return payments.value.some(
    (p: Payment) => (p.time_entry === entryId || p.time_entry_id === entryId) && (p.status === 'COMPLETED' || p.status === 'completed')
  )
}

function milestonePaid(milestoneId: string): boolean {
  return payments.value.some(
    (p: Payment) =>
      (p.milestone === milestoneId || p.milestone_id === milestoneId) &&
      (p.status === 'COMPLETED' || p.status === 'completed')
  )
}

function milestoneStatusLabel(status: ContractMilestone['status']): string {
  if (status === 'IN_PROGRESS') return 'In progress'
  if (status === 'COMPLETED') return 'Completed'
  if (status === 'CANCELLED') return 'Cancelled'
  return 'Pending'
}

function canPayMilestone(m: ContractMilestone): boolean {
  if (!isClient.value || !canPayContract.value) return false
  if (milestonePaid(m.id) || m.status === 'CANCELLED') return false
  // Pay only after the milestone is marked complete
  return m.status === 'COMPLETED'
}

function milestoneHasActions(m: ContractMilestone): boolean {
  if (canEditMilestones.value) return true
  if (canUpdateMilestoneStatus.value && !milestonePaid(m.id) && m.status !== 'CANCELLED' && m.status !== 'COMPLETED') {
    return true
  }
  if (canPayMilestone(m)) return true
  return false
}

function resetMilestoneForm() {
  editingMilestoneId.value = null
  milestoneForm.title = ''
  milestoneForm.amount = 0
  milestoneForm.due_date = ''
  milestoneForm.description = ''
}

function openAddMilestone() {
  resetMilestoneForm()
  const remaining = Math.max(0, milestonesRemaining.value)
  milestoneForm.amount = remaining > 0 ? Number(remaining.toFixed(2)) : 0
  showMilestoneDialog.value = true
}

function openEditMilestone(m: ContractMilestone) {
  editingMilestoneId.value = m.id
  milestoneForm.title = m.title
  milestoneForm.amount = Number(m.amount)
  milestoneForm.due_date = m.due_date ? String(m.due_date).slice(0, 10) : ''
  milestoneForm.description = m.description ?? ''
  showMilestoneDialog.value = true
}

async function submitMilestone() {
  const c = contract.value
  if (!c?.id || !canEditMilestones.value) return
  if (!milestoneForm.title.trim() || !milestoneForm.amount || milestoneForm.amount <= 0) {
    toast.error('Enter a title and a valid amount.')
    return
  }
  milestoneSaving.value = true
  try {
    const payload = {
      title: milestoneForm.title.trim(),
      amount: milestoneForm.amount,
      description: milestoneForm.description.trim() || undefined,
      due_date: milestoneForm.due_date || undefined,
      order: editingMilestoneId.value
        ? undefined
        : milestones.value.length,
    }
    if (editingMilestoneId.value) {
      await contractsService.updateMilestone(editingMilestoneId.value, payload)
      toast.success('Milestone updated.')
    } else {
      await contractsService.createMilestone(c.id, payload)
      toast.success('Milestone added.')
    }
    showMilestoneDialog.value = false
    resetMilestoneForm()
    await loadContract()
  } catch (err: any) {
    const data = err.response?.data
    const msg =
      data?.amount?.[0] ??
      data?.detail ??
      data?.error ??
      (typeof data === 'object' ? Object.values(data).flat()?.[0] : null) ??
      'Failed to save milestone.'
    toast.error(String(msg))
  } finally {
    milestoneSaving.value = false
  }
}

async function deleteMilestone(id: string) {
  if (!canEditMilestones.value) return
  try {
    await contractsService.deleteMilestone(id)
    toast.success('Milestone deleted.')
    await loadContract()
  } catch (err: any) {
    toast.error(err.response?.data?.detail ?? err.response?.data?.error ?? 'Failed to delete milestone.')
  }
}

async function setMilestoneStatus(id: string, status: ContractMilestone['status']) {
  if (!canUpdateMilestoneStatus.value) return
  milestoneStatusLoadingId.value = id
  try {
    await contractsService.updateMilestone(id, { status })
    toast.success(status === 'COMPLETED' ? 'Milestone marked complete.' : 'Milestone updated.')
    await loadContract()
  } catch (err: any) {
    toast.error(err.response?.data?.detail ?? err.response?.data?.error ?? 'Failed to update status.')
  } finally {
    milestoneStatusLoadingId.value = null
  }
}

const contractTitle = computed(() => {
  if (contract.value?.job && typeof contract.value.job === 'object') {
    return (contract.value.job as { title?: string }).title || 'Contract Details'
  }
  return 'Contract Details'
})

const canSign = computed(() => {
  const c = contract.value
  if (!c || !authStore.user) return false
  if (!['DRAFT', 'PENDING_SIGNATURES'].includes(c.status)) return false
  if (isFixedPrice.value && hasMilestones.value && milestonesSumMismatch.value) return false
  const mySignature = c.signatures?.find((s: { signer: string }) => s.signer === authStore.user?.id)
  return mySignature && !mySignature.is_signed
})

const canDelete = computed(() => {
  const c = contract.value
  if (!c || !authStore.user) return false
  if (c.client !== authStore.user.id) return false
  return ['DRAFT', 'CANCELLED'].includes(c.status)
})

const canCloseContract = computed(() => {
  const c = contract.value
  if (!c || !authStore.user) return false
  return isClient.value && c.status === 'ACTIVE'
})

const canEndContract = computed(() => {
  const c = contract.value
  if (!c || !authStore.user) return false
  const clientId = typeof c.client === 'object' && c.client !== null && 'id' in c.client ? (c.client as { id: string }).id : c.client
  const providerId = typeof c.provider === 'object' && c.provider !== null && 'id' in c.provider ? (c.provider as { id: string }).id : c.provider
  const isParty = authStore.user.id === clientId || authStore.user.id === providerId
  return isParty && c.status === 'ACTIVE'
})

const contractRatingsList = computed(() =>
  Array.isArray(contractRatings.value) ? contractRatings.value : []
)
const hasClientRatedProvider = computed(() =>
  contractRatingsList.value.some((r: Rating) => r.rating_type === 'CLIENT_TO_PROVIDER')
)
const hasProviderRatedClient = computed(() =>
  contractRatingsList.value.some((r: Rating) => r.rating_type === 'PROVIDER_TO_CLIENT')
)
const showReviewForClient = computed(() => {
  const c = contract.value
  if (!c || c.status !== 'COMPLETED' || !isClient.value) return false
  return !hasClientRatedProvider.value
})
const showReviewForProvider = computed(() => {
  const c = contract.value
  if (!c || c.status !== 'COMPLETED' || !isProvider.value) return false
  return !hasProviderRatedClient.value
})
const reviewCounterpartName = computed(() => {
  const c = contract.value
  if (!c) return ''
  return reviewTypeRef.value === 'CLIENT_TO_PROVIDER'
    ? c.provider_name || c.provider_email || 'Provider'
    : c.client_name || c.client_email || 'Client'
})

const isClient = computed(() => {
  const c = contract.value
  if (!c || !authStore.user) return false
  const clientId = typeof c.client === 'object' && c.client !== null && 'id' in c.client ? (c.client as { id: string }).id : c.client
  return String(clientId) === String(authStore.user.id)
})

/** Client can pay on ACTIVE contracts, or settle unpaid completed milestones if already CLOSED early. */
const canPayContract = computed(() => {
  const c = contract.value
  if (!c || !isClient.value) return false
  if (c.status === 'ACTIVE') return true
  if (c.status === 'COMPLETED' && isFixedPrice.value) {
    return milestones.value.some(
      (m) => m.status === 'COMPLETED' && !milestonePaid(m.id)
    )
  }
  return false
})

/** Provider may log hours only after both parties have signed (ACTIVE). */
const canLogHours = computed(() => {
  const c = contract.value
  if (!c || !isProvider.value || !isHourly.value) return false
  return c.status === 'ACTIVE'
})

async function approveTimeEntry(entryId: string) {
  try {
    await contractsService.updateTimeEntry(entryId, { status: 'APPROVED' })
    toast.success('Time entry approved.')
    await loadContract()
  } catch (err: any) {
    toast.error(err.response?.data?.error ?? 'Failed to approve.')
  }
}

async function rejectTimeEntry(entryId: string) {
  try {
    await contractsService.updateTimeEntry(entryId, { status: 'REJECTED' })
    toast.success('Time entry rejected.')
    await loadContract()
  } catch (err: any) {
    toast.error(err.response?.data?.error ?? 'Failed to reject.')
  }
}

async function submitTimeEntry() {
  const c = contract.value
  if (!canLogHours.value) {
    toast.error('Sign the contract before logging hours.')
    return
  }
  if (!c?.id || !newTimeEntry.date || !newTimeEntry.hours || newTimeEntry.hours <= 0) {
    toast.error('Enter a valid date and hours.')
    return
  }
  addTimeEntryLoading.value = true
  try {
    await contractsService.createTimeEntry(c.id, {
      date: newTimeEntry.date,
      hours: newTimeEntry.hours,
      description: newTimeEntry.description || undefined,
    })
    toast.success('Time entry added.')
    showAddTimeEntry.value = false
    newTimeEntry.date = ''
    newTimeEntry.hours = 0
    newTimeEntry.description = ''
    await loadContract()
  } catch (err: any) {
    toast.error(err.response?.data?.error ?? err.response?.data?.detail ?? 'Failed to add time entry.')
  } finally {
    addTimeEntryLoading.value = false
  }
}

async function openConversation() {
  const c = contract.value
  if (!c || !authStore.user) return
  const otherId = authStore.user.id === c.client ? c.provider : c.client
  contactLoading.value = true
  try {
    const conv = await messagingStore.createConversation({
      participant2_id: otherId,
      initial_message: '',
    })
    if (conv?.id && conv.id !== 'undefined') {
      router.push(`/messages/${conv.id}`)
    } else {
      console.log('Conversation created but could not open it.', conv)
      toast.error('Conversation created but could not open it.')
    }
  } catch (err: any) {
    const msg = err.response?.data?.detail ?? 'Failed to open conversation'
    toast.error(msg)
  } finally {
    contactLoading.value = false
  }
}

async function handleSign() {
  const c = contract.value
  if (!c?.id || !authStore.user) return
  signLoading.value = true
  try {
    const name = authStore.user.email ?? 'User'
    await contractsService.sign(c.id, {
      signature_data: `Signed by ${name} at ${new Date().toISOString()}`,
      signature_type: 'TEXT',
    })
    toast.success('Contract signed.')
    const res = await contractsService.get(c.id)
    contract.value = res.data
  } catch (err: any) {
    const data = err.response?.data
    const msg =
      data?.detail ??
      data?.signature_data?.[0] ??
      (typeof data === 'object' ? Object.values(data).flat()?.[0] : null) ??
      'Failed to sign contract'
    toast.error(String(msg))
  } finally {
    signLoading.value = false
  }
}

async function confirmDelete() {
  const c = contract.value
  if (!c?.id || !canDelete.value) return
  deleteLoading.value = true
  try {
    await contractsService.delete(c.id)
    showDeleteConfirm.value = false
    toast.success('Contract deleted.')
    router.push('/contracts')
  } catch (err: any) {
    const msg = err.response?.data?.error ?? err.response?.data?.detail ?? 'Failed to delete contract'
    toast.error(msg)
  } finally {
    deleteLoading.value = false
  }
}

async function confirmCloseContract() {
  const c = contract.value
  if (!c?.id || !canCloseContract.value) return
  closeContractLoading.value = true
  try {
    await contractsService.update(c.id, { status: 'COMPLETED' })
    showCloseContractConfirm.value = false
    toast.success('Contract closed. Please leave a review for the provider.')
    await loadContract()
    reviewTypeRef.value = 'CLIENT_TO_PROVIDER'
    showReviewModal.value = true
  } catch (err: any) {
    const msg = err.response?.data?.status?.[0] ?? err.response?.data?.error ?? err.response?.data?.detail ?? 'Failed to close contract'
    toast.error(msg)
  } finally {
    closeContractLoading.value = false
  }
}

async function confirmEndContract() {
  const c = contract.value
  if (!c?.id || !canEndContract.value) return
  endContractLoading.value = true
  try {
    await contractsService.update(c.id, { status: 'TERMINATED' })
    showEndContractConfirm.value = false
    toast.success('Contract ended.')
    await loadContract()
  } catch (err: any) {
    const msg = err.response?.data?.status?.[0] ?? err.response?.data?.error ?? err.response?.data?.detail ?? 'Failed to end contract'
    toast.error(msg)
  } finally {
    endContractLoading.value = false
  }
}

async function loadContractRatings() {
  const c = contract.value
  if (!c?.id || c.status !== 'COMPLETED') return
  try {
    const res = await ratingsService.list({ contract: c.id })
    const data = res.data as { results?: Rating[] } | Rating[]
    contractRatings.value = Array.isArray(data) ? data : (data.results ?? [])
  } catch {
    contractRatings.value = []
  }
}

function openReviewModal() {
  reviewTypeRef.value = showReviewForClient.value ? 'CLIENT_TO_PROVIDER' : 'PROVIDER_TO_CLIENT'
  showReviewModal.value = true
}

async function submitReview(review: { score: number; comment: string }) {
  const c = contract.value
  const type = reviewTypeRef.value
  if (!c?.id || !type || review.score < 1 || review.score > 5) return
  reviewSubmitting.value = true
  try {
    await ratingsService.create({
      contract_id: c.id,
      rating_type: type,
      score: review.score,
      comment: review.comment || undefined,
    })
    toast.success('Thanks — your review is posted.')
    showReviewModal.value = false
    await loadContractRatings()
  } catch (err: any) {
    const msg = err.response?.data?.error ?? err.response?.data?.detail ?? 'Failed to submit review'
    toast.error(msg)
  } finally {
    reviewSubmitting.value = false
  }
}

function formatDate(dateString: string) {
  if (!dateString) return 'N/A'
  const date = new Date(dateString)
  return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
}

function getContractIdFromRoute(): string | undefined {
  const p = route.params.id
  const id = Array.isArray(p) ? p[0] : p
  return typeof id === 'string' ? id : undefined
}

function getJobId(c: Contract): string | undefined {
  if (!c.job) return undefined
  if (typeof c.job === 'string') return c.job
  if (typeof c.job === 'object' && c.job !== null && 'id' in c.job) {
    return String((c.job as { id: string }).id)
  }
  return undefined
}

async function loadContract() {
  const contractId = getContractIdFromRoute()
  if (!contractId) return
  loading.value = true
  linkedJob.value = null
  try {
    const [contractResponse, paymentsResponse] = await Promise.all([
      contractsService.get(contractId),
      paymentsService.list({ contract: contractId }),
    ])
    contract.value = contractResponse.data
    milestones.value = contractResponse.data.milestones ?? []
    timeEntries.value = contractResponse.data.time_entries ?? []
    const paymentsList = paymentsResponse.data.results || []
    payments.value = Array.isArray(paymentsList) ? paymentsList : []

    const schedule = String(contractResponse.data.payment_schedule ?? 'FIXED').toUpperCase()
    const jobId = getJobId(contractResponse.data)
    if (jobId) {
      try {
        linkedJob.value = (await jobsService.get(jobId)).data
      } catch {
        linkedJob.value = null
      }
    }

    if (schedule === 'FIXED' && milestones.value.length === 0) {
      const mRes = await contractsService.getMilestones(contractId)
      milestones.value = mRes.data.results ?? []
    }
    if (schedule === 'HOURLY' && timeEntries.value.length === 0) {
      const teRes = await contractsService.getTimeEntries(contractId)
      timeEntries.value = teRes.data.results ?? []
    }
    if (contractResponse.data.status === 'COMPLETED') {
      await loadContractRatings()
    }
  } catch (err) {
    console.error('Failed to fetch contract data:', err)
  } finally {
    loading.value = false
  }
}

function closeMilestoneMenusOnOutsideClick() {
  openMilestoneMenuId.value = null
}

onMounted(() => {
  handlePaymentReturn()
  loadContract()
  document.addEventListener('click', closeMilestoneMenusOnOutsideClick)
})
onUnmounted(() => {
  document.removeEventListener('click', closeMilestoneMenusOnOutsideClick)
})
watch(() => getContractIdFromRoute(), (id) => {
  if (id) loadContract()
})
</script>

<style scoped>
.milestone-gradient-active {
  background: linear-gradient(180deg, #F59E0B 0%, #D97706 100%);
}
</style>
