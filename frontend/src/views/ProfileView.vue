<template>
  <AppLayout>
    <div class="mx-auto w-full max-w-[1200px] px-4 md:px-6 lg:px-10 py-6 md:py-10 space-y-6">
      <!-- ===== Header ===== -->
      <section class="rounded-2xl border border-slate-200 bg-white p-5 md:p-8">
        <div v-if="headerLoading" role="status" aria-label="Loading" class="flex flex-col sm:flex-row items-center sm:items-start gap-6">
          <Skeleton shape="circle" class="size-24 md:size-28 shrink-0" />
          <div class="flex-1 w-full space-y-3 pt-2">
            <Skeleton class="h-7 rounded-lg w-1/2 mx-auto sm:mx-0" />
            <Skeleton class="h-4 w-1/3 mx-auto sm:mx-0" />
            <Skeleton class="w-1/4 mx-auto sm:mx-0" />
          </div>
        </div>
        <div v-else class="flex flex-col sm:flex-row items-center sm:items-start gap-5 md:gap-7">
          <!-- Avatar -->
          <div class="relative shrink-0">
            <UserAvatar
              :src="profilePictureUrl"
              :name="fullName"
              size-class="size-24 md:size-28"
              rounded-class="rounded-full"
              fallback-class="bg-slate-100 text-midnight"
              text-class="text-3xl font-bold"
            />
            <input ref="avatarInputRef" type="file" accept="image/*" class="hidden" @change="onAvatarFileChange" />
            <button
              v-if="profilesStore.profile"
              type="button"
              class="absolute bottom-0 right-0 size-9 rounded-full border-2 border-white bg-midnight text-white flex items-center justify-center hover:bg-midnight-light transition-colors"
              aria-label="Change photo"
              title="Change photo"
              @click="triggerAvatarUpload"
            >
              <span class="material-symbols-outlined text-[18px]">photo_camera</span>
            </button>
          </div>

          <!-- Identity -->
          <div class="flex-1 min-w-0 text-center sm:text-left">
            <div class="flex flex-wrap items-center justify-center sm:justify-start gap-x-2.5 gap-y-1">
              <h1 class="text-2xl md:text-3xl font-bold tracking-tight text-midnight">{{ fullName }}</h1>
              <span
                v-if="profilesStore.profile?.is_verified"
                class="material-symbols-outlined icon-fill text-amber text-2xl"
                title="Verified"
              >verified</span>
              <ProviderBadge v-if="isProviderSide" :badge="profilesStore.providerProfile?.badge" size="md" />
            </div>
            <div class="mt-2 flex flex-wrap items-center justify-center sm:justify-start gap-x-4 gap-y-1.5 text-sm text-slate-500">
              <span class="inline-flex items-center rounded-md bg-slate-100 px-2 py-0.5 text-xs font-semibold text-slate-700">
                {{ roleLabel }}
              </span>
              <span v-if="location" class="inline-flex items-center gap-1">
                <span class="material-symbols-outlined text-[18px]">location_on</span>{{ location }}
              </span>
              <span v-if="memberSince" class="inline-flex items-center gap-1">
                <span class="material-symbols-outlined text-[18px]">calendar_today</span>Joined {{ memberSince }}
              </span>
              <span v-if="isProviderSide" class="inline-flex items-center gap-1.5">
                <span class="size-2 rounded-full" :class="availabilityMeta.dot" />{{ availabilityMeta.label }}
              </span>
            </div>
          </div>

          <!-- Actions -->
          <div class="flex w-full sm:w-auto flex-col sm:flex-row gap-2 shrink-0">
            <router-link v-if="isProviderSide && userId" :to="`/providers/${userId}`">
              <Button variant="outline" class="w-full h-10 rounded-lg border-slate-200 text-midnight">
                <span class="material-symbols-outlined text-[18px] mr-1.5">visibility</span>
                View public profile
              </Button>
            </router-link>
            <Button variant="default" class="h-10 rounded-lg" @click="openEdit">
              <span class="material-symbols-outlined text-[18px] mr-1.5">edit</span>
              Edit profile
            </Button>
          </div>
        </div>

        <!-- Stats -->
        <dl class="mt-6 md:mt-8 grid grid-cols-2 md:grid-cols-4 gap-px overflow-hidden rounded-xl border border-slate-200 bg-slate-200">
          <div v-for="stat in stats" :key="stat.label" class="bg-white px-4 py-3.5">
            <dt class="text-xs font-medium text-slate-500">{{ stat.label }}</dt>
            <dd class="mt-1 flex items-baseline gap-1 text-xl font-bold text-midnight">
              <span v-if="stat.icon" class="material-symbols-outlined icon-fill text-amber text-lg self-center">{{ stat.icon }}</span>
              {{ stat.value }}
              <span v-if="stat.suffix" class="text-xs font-medium text-slate-500">{{ stat.suffix }}</span>
            </dd>
          </div>
        </dl>
      </section>

      <div class="grid grid-cols-1 lg:grid-cols-3 gap-6 items-start">
        <!-- ===== Main column ===== -->
        <div class="lg:col-span-2 space-y-6">
          <!-- About -->
          <section :class="cardClass">
            <div :class="cardHeaderClass">
              <h2 :class="cardTitleClass">About</h2>
              <button type="button" :class="linkButtonClass" @click="openEdit">Edit</button>
            </div>
            <p v-if="profilesStore.profile?.bio" class="text-sm leading-relaxed text-slate-600 whitespace-pre-wrap">
              {{ profilesStore.profile.bio }}
            </p>
            <button
              v-else
              type="button"
              class="w-full rounded-xl border border-dashed border-slate-300 px-4 py-6 text-sm text-slate-500 hover:border-slate-400 hover:text-midnight transition-colors"
              @click="openEdit"
            >
              {{ isProviderSide
                ? 'Add a short bio so clients know what you do best.'
                : 'Add a short bio so providers know who they will be working with.' }}
            </button>
          </section>

          <!-- Provider: Services -->
          <section v-if="isProviderSide" :class="cardClass">
            <div :class="cardHeaderClass">
              <div>
                <h2 :class="cardTitleClass">Services</h2>
                <p class="text-xs text-slate-500 mt-0.5">Skills clients can find and hire you for.</p>
              </div>
            </div>
            <div v-if="providerSectionsLoading" role="status" aria-label="Loading" class="flex flex-wrap gap-2 py-1">
              <Skeleton v-for="(w, i) in ['w-20', 'w-28', 'w-16', 'w-24', 'w-20']" :key="i" :class="`h-8 rounded-lg ${w}`" />
            </div>
            <template v-else>
              <div v-if="providerSkills.length" class="flex flex-wrap gap-2 mb-4">
                <span
                  v-for="tag in providerSkills"
                  :key="tag.id"
                  class="group inline-flex items-center gap-1 rounded-lg bg-slate-100 pl-3 pr-1 py-1 text-sm font-medium text-midnight"
                >
                  {{ tag.name }}
                  <button
                    type="button"
                    class="size-6 grid place-items-center rounded-md text-slate-400 hover:bg-white hover:text-red-600 transition-colors"
                    :aria-label="`Remove ${tag.name}`"
                    @click="removeSkill(tag.id)"
                  >
                    <span class="material-symbols-outlined text-base">close</span>
                  </button>
                </span>
              </div>
              <p v-else class="mb-4 text-sm text-slate-500">
                No services yet. Add skills so your profile shows up in the right searches.
              </p>
              <AutocompleteInput
                v-model="skillQuery"
                class="h-10 max-w-md"
                input-wrapper-class="rounded-lg border border-slate-200 px-3 text-sm focus-within:border-slate-400"
                icon="add"
                placeholder="Add a skill, e.g. Plumbing"
                open-on-focus
                :loading="addingNewSkill"
                :suggestions="skillSuggestions"
                @select="onSkillSelect"
              />
            </template>
          </section>

          <!-- Provider: Experience -->
          <section v-if="isProviderSide" :class="cardClass">
            <div :class="cardHeaderClass">
              <div>
                <h2 :class="cardTitleClass">Experience</h2>
                <p class="text-xs text-slate-500 mt-0.5">Roles and projects you have worked on.</p>
              </div>
              <button type="button" :class="linkButtonClass" @click="showAddExperience = true">
                <span class="material-symbols-outlined text-[18px]">add</span>Add
              </button>
            </div>
            <SkeletonList v-if="providerSectionsLoading" :rows="2" avatar="square" :lines="3" :divided="false" row-class="py-2" />
            <ol v-else-if="experienceList.length">
              <li
                v-for="(exp, index) in experienceList"
                :key="exp.id"
                class="group relative flex gap-4 pb-6 last:pb-0"
              >
                <div class="flex flex-col items-center">
                  <span class="mt-1 size-9 shrink-0 rounded-lg bg-slate-100 flex items-center justify-center">
                    <span class="material-symbols-outlined text-[18px] text-slate-500">work</span>
                  </span>
                  <span v-if="index < experienceList.length - 1" class="w-px flex-1 mt-2 bg-slate-200" />
                </div>
                <div class="flex-1 min-w-0">
                  <div class="flex items-start justify-between gap-3">
                    <div class="min-w-0">
                      <h3 class="font-semibold text-midnight leading-snug">{{ exp.title }}</h3>
                      <p v-if="exp.company_name" class="text-sm text-slate-600">{{ exp.company_name }}</p>
                      <p class="text-xs text-slate-500 mt-1">
                        {{ formatDate(exp.start_date) }} – {{ exp.is_current ? 'Present' : formatDate(exp.end_date || '') }}
                        <span v-if="exp.is_current" class="ml-1.5 rounded bg-emerald-50 px-1.5 py-0.5 text-[10px] font-semibold text-emerald-700">Current</span>
                      </p>
                    </div>
                    <button
                      v-if="exp.id"
                      type="button"
                      class="size-8 grid place-items-center rounded-lg text-slate-400 sm:opacity-0 sm:group-hover:opacity-100 focus:opacity-100 hover:bg-red-50 hover:text-red-600 transition-all shrink-0"
                      :aria-label="`Remove ${exp.title}`"
                      @click="deleteExperience(exp.id)"
                    >
                      <span class="material-symbols-outlined text-lg">delete</span>
                    </button>
                  </div>
                  <p v-if="exp.description" class="text-sm text-slate-600 mt-2 leading-relaxed">{{ exp.description }}</p>
                </div>
              </li>
            </ol>
            <button
              v-else
              type="button"
              class="w-full rounded-xl border border-dashed border-slate-300 px-4 py-6 text-sm text-slate-500 hover:border-slate-400 hover:text-midnight transition-colors"
              @click="showAddExperience = true"
            >
              Add your past roles so clients can see your background.
            </button>
          </section>

          <!-- Work / hiring history -->
          <section :class="cardClass">
            <div :class="cardHeaderClass">
              <h2 :class="cardTitleClass">{{ isProviderSide ? 'Work history' : 'Hiring history' }}</h2>
              <router-link to="/contracts" :class="linkButtonClass">All contracts</router-link>
            </div>
            <SkeletonList v-if="profileContractsLoading" :rows="3" avatar="none" trailing row-class="py-3.5" />
            <div v-else-if="profileContractsList.length === 0" class="py-6 text-center">
              <p class="text-sm text-slate-500">
                {{ isProviderSide ? 'No contracts yet. Apply to jobs to get hired.' : 'No contracts yet. Post a job to start hiring.' }}
              </p>
              <router-link :to="isProviderSide ? '/jobs' : '/jobs/create'" class="mt-3 inline-block text-sm font-semibold text-midnight underline underline-offset-4 hover:text-amber">
                {{ isProviderSide ? 'Find jobs' : 'Post a job' }}
              </router-link>
            </div>
            <ul v-else class="-mx-5 md:-mx-6 divide-y divide-slate-100">
              <li v-for="c in profileContractsList" :key="c.id" class="px-5 md:px-6 py-4">
                <div class="flex items-start justify-between gap-4">
                  <div class="min-w-0">
                    <router-link
                      :to="`/contracts/${c.id}`"
                      class="font-semibold text-midnight hover:text-amber transition-colors line-clamp-1"
                    >
                      {{ c.job_title || c.title || 'Contract' }}
                    </router-link>
                    <p class="mt-0.5 text-xs text-slate-500">
                      <template v-if="counterpartName(c)">with {{ counterpartName(c) }} · </template>{{ formatDate(c.start_date || c.created_at) }}
                    </p>
                  </div>
                  <div class="shrink-0 text-right">
                    <p class="text-sm font-semibold text-midnight">{{ c.payment_schedule === 'HOURLY' && c.hourly_rate != null ? `${formatMoney(c.hourly_rate)}/hr` : formatMoney(c.total_amount) }}</p>
                    <span class="mt-1 inline-block rounded-md px-2 py-0.5 text-[11px] font-semibold" :class="contractStatusClass(c.status)">
                      {{ contractStatusLabel(c.status) }}
                    </span>
                  </div>
                </div>
                <div v-if="c.status === 'COMPLETED' && contractReviewByContractId[c.id]" class="mt-3 rounded-lg bg-slate-50 px-3 py-2.5">
                  <div class="flex items-center gap-1.5">
                    <span class="flex text-amber">
                      <span
                        v-for="i in 5"
                        :key="i"
                        class="material-symbols-outlined icon-fill text-sm"
                        :class="i <= (contractReviewByContractId[c.id].score ?? 0) ? 'text-amber' : 'text-slate-300'"
                      >star</span>
                    </span>
                    <span class="text-xs text-slate-500">{{ formatDate(contractReviewByContractId[c.id].created_at) }}</span>
                  </div>
                  <p v-if="contractReviewByContractId[c.id].comment" class="mt-1 text-sm text-slate-600">
                    “{{ contractReviewByContractId[c.id].comment }}”
                  </p>
                </div>
              </li>
            </ul>
          </section>
        </div>

        <!-- ===== Sidebar ===== -->
        <aside class="space-y-6 lg:sticky lg:top-24">
          <!-- Provider: rate & availability -->
          <section v-if="isProviderSide" :class="cardClass">
            <div :class="cardHeaderClass">
              <h2 :class="cardTitleClass">Rate &amp; availability</h2>
              <button type="button" :class="linkButtonClass" @click="openEdit">Edit</button>
            </div>
            <div class="flex items-baseline gap-1">
              <span class="text-3xl font-bold text-midnight">
                {{ profilesStore.providerProfile?.hourly_rate ? formatMoney(profilesStore.providerProfile.hourly_rate) : '—' }}
              </span>
              <span class="text-sm text-slate-500">/ hour</span>
            </div>
            <p v-if="profilesStore.providerProfile?.years_of_experience" class="mt-1 text-sm text-slate-500">
              {{ profilesStore.providerProfile.years_of_experience }}+ years of experience
            </p>
            <p class="mt-5 mb-2 text-xs font-medium text-slate-500">Availability</p>
            <div class="grid grid-cols-3 rounded-lg bg-slate-100 p-1 text-xs font-semibold">
              <button
                v-for="opt in availabilityOptions"
                :key="opt.value"
                type="button"
                class="flex items-center justify-center gap-1.5 rounded-md py-1.5 transition-colors"
                :class="currentAvailability === opt.value ? 'bg-white text-midnight shadow-sm' : 'text-slate-500 hover:text-midnight'"
                :disabled="savingAvailability"
                @click="setAvailability(opt.value)"
              >
                <span class="size-1.5 rounded-full" :class="opt.dot" />{{ opt.label }}
              </button>
            </div>
          </section>

          <!-- Payments -->
          <section :class="cardClass">
            <h2 :class="[cardTitleClass, 'mb-4']">{{ isProviderSide ? 'Payouts' : 'Payments' }}</h2>
            <template v-if="isProviderSide">
              <SkeletonText v-if="stripeConnectLoading" :lines="2" compact />
              <template v-else-if="stripeConnectStatus?.has_account">
                <div class="flex items-start gap-3">
                  <span
                    class="material-symbols-outlined text-2xl"
                    :class="stripeConnectStatus.enabled ? 'text-emerald-600' : 'text-amber'"
                  >{{ stripeConnectStatus.enabled ? 'check_circle' : 'pending' }}</span>
                  <div>
                    <p class="text-sm font-semibold text-midnight">
                      {{ stripeConnectStatus.enabled ? 'Stripe connected' : 'Stripe setup incomplete' }}
                    </p>
                    <p class="text-xs text-slate-500 mt-0.5">
                      {{ stripeConnectStatus.enabled
                        ? 'You can receive payments from clients.'
                        : 'Finish onboarding (or wait for verification) before you can get paid.' }}
                    </p>
                  </div>
                </div>
                <div class="mt-4 flex flex-col gap-2">
                  <Button
                    v-if="!stripeConnectStatus.enabled"
                    variant="default"
                    class="w-full h-10 rounded-lg"
                    :disabled="stripeOnboardLoading"
                    @click="connectStripe"
                  >
                    {{ stripeOnboardLoading ? 'Opening Stripe…' : 'Finish Stripe setup' }}
                  </Button>
                  <Button
                    variant="outline"
                    class="w-full h-10 rounded-lg border-slate-200 text-midnight"
                    :disabled="stripeDashboardLoading"
                    @click="openStripeDashboard"
                  >
                    <span class="material-symbols-outlined mr-1.5 text-[18px]">open_in_new</span>
                    Stripe dashboard
                  </Button>
                </div>
              </template>
              <template v-else>
                <p class="text-sm text-slate-500">Connect a Stripe account to receive payments from clients.</p>
                <Button
                  variant="default"
                  class="mt-4 w-full h-10 rounded-lg"
                  :disabled="stripeConnectLoading || stripeOnboardLoading"
                  @click="connectStripe"
                >
                  {{ stripeOnboardLoading ? 'Opening Stripe…' : 'Connect Stripe' }}
                </Button>
              </template>
            </template>
            <template v-else>
              <p class="text-sm text-slate-500">You pay securely at checkout for each contract milestone.</p>
              <router-link to="/payments">
                <Button variant="outline" class="mt-4 w-full h-10 rounded-lg border-slate-200 text-midnight">
                  Payment history
                </Button>
              </router-link>
            </template>
          </section>

          <!-- Contact -->
          <section :class="cardClass">
            <div :class="cardHeaderClass">
              <h2 :class="cardTitleClass">Contact details</h2>
              <button type="button" :class="linkButtonClass" @click="openEdit">Edit</button>
            </div>
            <dl class="space-y-3 text-sm">
              <div class="flex items-center gap-3">
                <span class="material-symbols-outlined text-[18px] text-slate-400">mail</span>
                <dd class="min-w-0 truncate text-midnight">{{ profilesStore.profile?.email || authStore.user?.email || '—' }}</dd>
              </div>
              <div class="flex items-center gap-3">
                <span class="material-symbols-outlined text-[18px] text-slate-400">call</span>
                <dd :class="profilesStore.profile?.phone_number ? 'text-midnight' : 'text-slate-400'">
                  {{ profilesStore.profile?.phone_number || 'No phone number' }}
                </dd>
              </div>
              <div class="flex items-center gap-3">
                <span class="material-symbols-outlined text-[18px] text-slate-400">location_on</span>
                <dd :class="location ? 'text-midnight' : 'text-slate-400'">{{ location || 'No location' }}</dd>
              </div>
            </dl>
          </section>

          <!-- Credentials -->
          <section :class="cardClass">
            <h2 :class="[cardTitleClass, 'mb-4']">Verification</h2>
            <ul class="space-y-3 text-sm">
              <li class="flex items-center gap-3">
                <span
                  class="material-symbols-outlined text-[20px]"
                  :class="profilesStore.profile?.is_verified ? 'text-emerald-600' : 'text-slate-300'"
                >{{ profilesStore.profile?.is_verified ? 'verified_user' : 'shield' }}</span>
                <span :class="profilesStore.profile?.is_verified ? 'text-midnight' : 'text-slate-500'">
                  {{ profilesStore.profile?.is_verified ? 'Identity verified' : 'Identity not verified yet' }}
                </span>
              </li>
              <li v-for="cert in certifications" :key="cert.id" class="flex items-center gap-3">
                <span class="material-symbols-outlined text-[20px] text-emerald-600">badge</span>
                <span class="text-midnight">{{ cert.name }}</span>
              </li>
            </ul>
          </section>
        </aside>
      </div>
    </div>

    <AvatarCropDialog
      v-model:open="showAvatarCrop"
      :file="avatarSource"
      :saving="uploadingAvatar"
      @confirm="onAvatarCropped"
    />

    <!-- Edit profile -->
    <Dialog v-model:open="showEditProfile">
      <DialogContent class="sm:max-w-[520px] max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle>Edit profile</DialogTitle>
          <DialogDescription>Update how you appear to others on SkillSpot.</DialogDescription>
        </DialogHeader>
        <form id="edit-profile-form" class="space-y-4" @submit.prevent="saveProfile">
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <FormField :error="editErrors.first_name">
              <Label class="text-slate-700">First name</Label>
              <Input v-model="editForm.first_name" :class="inputClass" />
            </FormField>
            <FormField :error="editErrors.last_name">
              <Label class="text-slate-700">Last name</Label>
              <Input v-model="editForm.last_name" :class="inputClass" />
            </FormField>
          </div>
          <FormField :error="editErrors.bio">
            <Label class="text-slate-700">About</Label>
            <textarea
              v-model="editForm.bio"
              rows="4"
              :class="[inputClass, 'w-full rounded-xl px-3 py-2.5 text-sm outline-none focus:border-slate-400']"
              :placeholder="isProviderSide ? 'What do you do, and what are you best at?' : 'Tell providers a bit about you.'"
            />
          </FormField>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <FormField :error="editErrors.phone_number">
              <Label class="text-slate-700">Phone</Label>
              <Input v-model="editForm.phone_number" :class="inputClass" />
            </FormField>
            <FormField :error="editErrors.location">
              <Label class="text-slate-700">Location</Label>
              <Input v-model="editForm.location" :class="inputClass" />
            </FormField>
          </div>
          <div v-if="isProviderSide" class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <FormField :error="editErrors.hourly_rate">
              <Label class="text-slate-700">Hourly rate ($)</Label>
              <input
                v-model="editForm.hourly_rate"
                type="number"
                min="0"
                step="1"
                :class="[inputClass, 'h-10 w-full rounded-xl px-3 text-sm outline-none focus:border-slate-400']"
              />
            </FormField>
            <FormField :error="editErrors.years_of_experience">
              <Label class="text-slate-700">Years of experience</Label>
              <input
                v-model="editForm.years_of_experience"
                type="number"
                min="0"
                max="100"
                step="1"
                :class="[inputClass, 'h-10 w-full rounded-xl px-3 text-sm outline-none focus:border-slate-400']"
              />
            </FormField>
          </div>
        </form>
        <DialogFooter>
          <DialogClose as-child>
            <Button type="button" variant="outline">Cancel</Button>
          </DialogClose>
          <Button type="submit" form="edit-profile-form" :loading="savingProfile" variant="default">Save</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>

    <!-- Add experience -->
    <Dialog v-model:open="showAddExperience" @update:open="(v: boolean) => !v && resetExpForm()">
      <DialogContent class="sm:max-w-[480px]">
        <DialogHeader>
          <DialogTitle>Add experience</DialogTitle>
          <DialogDescription>Add a role or project. Dates help clients see your journey.</DialogDescription>
        </DialogHeader>
        <form id="add-experience-form" class="space-y-4" @submit.prevent="submitExperience">
          <FormField :error="expErrors.title">
            <Label class="text-slate-700">Title</Label>
            <Input v-model="expForm.title" :class="inputClass" placeholder="e.g. Senior Plumber" required />
          </FormField>
          <FormField :error="expErrors.company_name">
            <Label class="text-slate-700">Company</Label>
            <Input v-model="expForm.company_name" :class="inputClass" placeholder="e.g. ABC Services" />
          </FormField>
          <FormField :error="expErrors.description">
            <Label class="text-slate-700">Description</Label>
            <textarea
              v-model="expForm.description"
              :class="[inputClass, 'w-full rounded-xl px-3 py-2.5 min-h-[80px] text-sm outline-none focus:border-slate-400']"
              placeholder="What did you do there?"
            />
          </FormField>
          <div class="grid grid-cols-2 gap-4">
            <FormField :error="expErrors.start_date">
              <Label class="text-slate-700">Start date</Label>
              <DatePicker v-model="expForm.start_date" :max="todayIso" :clearable="false" :error="expErrors.start_date" placeholder="Start date" />
            </FormField>
            <FormField :error="expErrors.end_date">
              <Label class="text-slate-700">End date</Label>
              <DatePicker
                v-model="expForm.end_date"
                :min="expForm.start_date"
                :disabled="expForm.is_current"
                :error="expErrors.end_date"
                :placeholder="expForm.is_current ? 'Present' : 'End date'"
              />
            </FormField>
          </div>
          <label class="flex items-center gap-2 cursor-pointer">
            <input v-model="expForm.is_current" type="checkbox" class="rounded border-slate-300 bg-white text-amber focus:ring-amber" />
            <span class="text-slate-700 text-sm">I currently work here</span>
          </label>
        </form>
        <DialogFooter>
          <DialogClose as-child>
            <Button type="button" variant="outline">Cancel</Button>
          </DialogClose>
          <Button type="submit" form="add-experience-form" :loading="profilesStore.loading" variant="default">
            Add experience
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  </AppLayout>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useProfilesStore } from '@/stores/profiles'
import { ratingsService, type Rating, type RatingStats } from '@/services/ratings'
import { contractsService, type Contract } from '@/services/contracts'
import { paymentsService, type StripeConnectStatus } from '@/services/payments'
import { formatMoney } from '@/lib/utils'
import AppLayout from '@/components/AppLayout.vue'
import ProviderBadge from '@/components/ProviderBadge.vue'
import AvatarCropDialog from '@/components/AvatarCropDialog.vue'
import DatePicker from '@/components/ui/DatePicker.vue'
import Skeleton from '@/components/skeleton/Skeleton.vue'
import SkeletonList from '@/components/skeleton/SkeletonList.vue'
import SkeletonText from '@/components/skeleton/SkeletonText.vue'
import UserAvatar from '@/components/UserAvatar.vue'
import AutocompleteInput, { type Suggestion } from '@/components/AutocompleteInput.vue'
import Button from '@/components/ui/Button.vue'
import FormField from '@/components/ui/FormField.vue'
import Label from '@/components/ui/Label.vue'
import Input from '@/components/ui/Input.vue'
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
  DialogFooter,
  DialogClose,
} from '@/components/ui/dialog'
import { toast } from 'vue-sonner'

const cardClass = 'rounded-2xl border border-slate-200 bg-white p-5 md:p-6'
const cardHeaderClass = 'flex items-start justify-between gap-3 mb-4'
const cardTitleClass = 'text-base font-semibold text-midnight'
const linkButtonClass =
  'inline-flex items-center gap-0.5 text-sm font-semibold text-slate-500 hover:text-midnight transition-colors'
const inputClass = 'bg-white border border-slate-200 text-midnight placeholder:text-slate-400'

const authStore = useAuthStore()
const profilesStore = useProfilesStore()

/** BOTH accounts get the provider sections too. */
const todayIso = new Date().toLocaleDateString('en-CA') // YYYY-MM-DD in local time
const isProviderSide = computed(() => authStore.isProvider || authStore.user?.user_type === 'BOTH')

const roleLabel = computed(() => {
  const t = authStore.user?.user_type
  if (t === 'BOTH') return 'Client & provider'
  return t === 'provider' ? 'Service provider' : 'Client'
})

const ratingStats = ref<RatingStats | null>(null)
const showEditProfile = ref(false)
const savingProfile = ref(false)
const avatarInputRef = ref<HTMLInputElement | null>(null)

const editForm = ref({
  first_name: '',
  last_name: '',
  phone_number: '',
  location: '',
  bio: '',
  hourly_rate: '' as string | number,
  years_of_experience: '' as string | number,
})
const editErrors = ref<Record<string, string>>({})
const expForm = ref({
  title: '',
  company_name: '',
  description: '',
  start_date: '',
  end_date: '',
  is_current: false,
})
const expErrors = ref<Record<string, string>>({})
const showAddExperience = ref(false)
const skillQuery = ref('')
const addingNewSkill = ref(false)
const savingAvailability = ref(false)
const profileContracts = ref<Contract[]>([])
const profileContractsList = computed(() => (Array.isArray(profileContracts.value) ? profileContracts.value : []))
const profileContractsLoading = ref(false)
const providerSectionsLoading = ref(false)
const headerLoading = computed(() => !profilesStore.profile && profilesStore.loading)
const contractReviewByContractId = ref<Record<string, Rating>>({})
const providerSkills = computed(() => profilesStore.providerProfile?.skills || [])
const certifications = computed(() => profilesStore.providerProfile?.certifications || [])
const experienceList = computed(() => {
  const fromProfile = profilesStore.providerProfile?.experiences
  if (fromProfile?.length) return fromProfile
  return profilesStore.experiences || []
})

const stripeConnectStatus = ref<StripeConnectStatus | null>(null)
const stripeConnectLoading = ref(false)
const stripeOnboardLoading = ref(false)
const stripeDashboardLoading = ref(false)

const userId = computed(() => {
  const u = profilesStore.profile?.user as unknown
  if (typeof u === 'string') return u
  return (u as { id?: string } | undefined)?.id ?? authStore.user?.id
})

const fullName = computed(() => {
  const p = profilesStore.profile
  if (p?.first_name || p?.last_name) return `${p.first_name || ''} ${p.last_name || ''}`.trim()
  return authStore.user?.email || 'User'
})

const profilePictureUrl = computed(() => {
  const raw = profilesStore.profile?.avatar || (authStore.user as { avatar?: string })?.avatar || null
  if (!raw) return null
  if (raw.startsWith('http')) return raw
  const apiBase = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'
  const origin = apiBase.replace(/\/api\/v1\/?$/, '')
  return origin + (raw.startsWith('/') ? raw : '/' + raw)
})

const location = computed(() => profilesStore.profile?.location?.trim() || null)

const memberSince = computed(() => {
  const raw = profilesStore.profile?.created_at || authStore.user?.date_joined
  if (!raw) return null
  return new Date(raw).toLocaleDateString('en-US', { month: 'long', year: 'numeric' })
})

/* ---------- Availability ---------- */
const availabilityOptions = [
  { value: 'AVAILABLE', label: 'Available', dot: 'bg-emerald-500' },
  { value: 'BUSY', label: 'Busy', dot: 'bg-amber' },
  { value: 'UNAVAILABLE', label: 'Away', dot: 'bg-slate-400' },
]
const currentAvailability = computed(() => profilesStore.providerProfile?.availability_status || 'AVAILABLE')
const availabilityMeta = computed(
  () => availabilityOptions.find((o) => o.value === currentAvailability.value) ?? availabilityOptions[0],
)

async function setAvailability(value: string) {
  if (value === currentAvailability.value || savingAvailability.value) return
  savingAvailability.value = true
  try {
    await profilesStore.updateProviderProfile({ availability_status: value })
    await profilesStore.fetchProviderProfile()
  } catch {
    toast.error('Could not update availability')
  } finally {
    savingAvailability.value = false
  }
}

/* ---------- Stats ---------- */
const ratingValue = computed(() => {
  const s = ratingStats.value
  if (!s?.total_ratings) return '—'
  return (s.average_rating ?? 0).toFixed(1)
})

type Stat = { label: string; value: string; icon?: string; suffix?: string }

const stats = computed((): Stat[] => {
  const reviews = ratingStats.value?.total_ratings ?? 0
  const rating: Stat = {
    label: 'Rating',
    value: ratingValue.value,
    icon: reviews ? 'star' : undefined,
    suffix: reviews ? `(${reviews})` : undefined,
  }
  const contracts = profileContractsList.value
  const active = contracts.filter((c) => c.status === 'ACTIVE').length
  const completed = contracts.filter((c) => c.status === 'COMPLETED').length
  if (isProviderSide.value) {
    const pp = profilesStore.providerProfile
    return [
      rating,
      { label: 'Jobs completed', value: String(pp?.total_jobs_completed ?? completed) },
      { label: 'Active contracts', value: String(active) },
      { label: 'Total earned', value: formatMoney(pp?.total_earnings ?? 0) },
    ]
  }
  const spent = contracts
    .filter((c) => c.status === 'COMPLETED')
    .reduce((sum, c) => sum + Number(c.total_amount || 0), 0)
  return [
    rating,
    { label: 'Contracts', value: String(contracts.length) },
    { label: 'Active', value: String(active) },
    { label: 'Completed spend', value: formatMoney(spent) },
  ]
})

/* ---------- Contracts / history ---------- */
const CONTRACT_STATUS: Record<string, { label: string; cls: string }> = {
  ACTIVE: { label: 'Active', cls: 'bg-amber/15 text-amber-dark' },
  COMPLETED: { label: 'Completed', cls: 'bg-emerald-50 text-emerald-700' },
  PENDING: { label: 'Pending', cls: 'bg-slate-100 text-slate-600' },
  DRAFT: { label: 'Draft', cls: 'bg-slate-100 text-slate-600' },
  TERMINATED: { label: 'Terminated', cls: 'bg-red-50 text-red-700' },
  CANCELLED: { label: 'Cancelled', cls: 'bg-red-50 text-red-700' },
}
function contractStatusLabel(status: string) {
  return CONTRACT_STATUS[status]?.label ?? status.replace(/_/g, ' ').toLowerCase().replace(/^\w/, (m) => m.toUpperCase())
}
function contractStatusClass(status: string) {
  return CONTRACT_STATUS[status]?.cls ?? 'bg-slate-100 text-slate-600'
}
function counterpartName(c: Contract) {
  const me = authStore.user?.id
  if (c.client === me) return c.provider_name || c.provider_email
  if (c.provider === me) return c.client_name || c.client_email
  return isProviderSide.value ? c.client_name : c.provider_name
}

async function loadProfileContracts() {
  profileContractsLoading.value = true
  try {
    const params = authStore.isClient ? { my_contracts: 'true' } : undefined
    const res = await contractsService.list(params)
    const list = res.data.results ?? []
    profileContracts.value = list
    const completedIds = list.filter((c: Contract) => c.status === 'COMPLETED').map((c: Contract) => c.id)
    if (completedIds.length > 0) {
      const ratingType = authStore.isClient ? 'PROVIDER_TO_CLIENT' : 'CLIENT_TO_PROVIDER'
      const map: Record<string, Rating> = {}
      await Promise.all(
        completedIds.map(async (id: string) => {
          try {
            const r = await ratingsService.list({ contract: id, rating_type: ratingType })
            const data = r.data as { results?: Rating[] } | Rating[]
            const arr = Array.isArray(data) ? data : (data?.results ?? [])
            if (arr.length > 0) map[id] = arr[0]
          } catch {
            /* review is optional */
          }
        }),
      )
      contractReviewByContractId.value = map
    } else {
      contractReviewByContractId.value = {}
    }
  } catch (err) {
    console.error('Failed to load contracts:', err)
    profileContracts.value = []
  } finally {
    profileContractsLoading.value = false
  }
}

/* ---------- Skills ---------- */
const skillTags = computed(() => {
  const tags = profilesStore.tags
  if (!Array.isArray(tags)) return []
  return tags.filter((tag) => (tag.category || '').toUpperCase() === 'SKILL')
})

const skillSuggestions = computed((): Suggestion[] => {
  const current = new Set(providerSkills.value.map((s: { id: string }) => s.id))
  const q = skillQuery.value.trim()
  const lower = q.toLowerCase()
  const matches = skillTags.value
    .filter((t) => !current.has(t.id) && (!lower || t.name.toLowerCase().includes(lower)))
    .map((t) => ({ id: t.id, label: t.name }))
  const exact = skillTags.value.some((t) => t.name.toLowerCase() === lower)
  if (q && !exact) matches.push({ id: '__create__', label: `Create "${q}"`, icon: 'add' } as Suggestion)
  return matches
})

async function setSkillIds(ids: string[], message: string) {
  await profilesStore.updateProviderProfile({ skill_ids: ids })
  await profilesStore.fetchProviderProfile()
  toast.success(message)
}

async function onSkillSelect(s: Suggestion) {
  const currentIds = providerSkills.value.map((t: { id: string }) => t.id)
  if (s.id === '__create__') {
    await addNewSkill(skillQuery.value.trim(), currentIds)
    return
  }
  if (currentIds.includes(s.id)) return
  try {
    await setSkillIds([...currentIds, s.id], `${s.label} added`)
    skillQuery.value = ''
  } catch {
    toast.error('Failed to add skill')
  }
}

async function removeSkill(tagId: string) {
  const ids = providerSkills.value.map((s: { id: string }) => s.id).filter((id: string) => id !== tagId)
  try {
    await setSkillIds(ids, 'Skill removed')
  } catch {
    toast.error('Failed to remove skill')
  }
}

async function addNewSkill(name: string, currentIds: string[]) {
  if (!name) return
  addingNewSkill.value = true
  try {
    let tagId: string
    try {
      const created = await profilesStore.createTag({ name, category: 'SKILL' })
      tagId = created.id
    } catch (err: any) {
      if (err.response?.status !== 400) throw err
      await profilesStore.fetchTags({ category: 'SKILL' })
      const existing = (profilesStore.tags || []).find((t: { name: string }) => t.name.toLowerCase() === name.toLowerCase())
      if (!existing) throw err
      tagId = existing.id
    }
    if (!currentIds.includes(tagId)) await setSkillIds([...currentIds, tagId], `${name} added`)
    skillQuery.value = ''
    await profilesStore.fetchTags({ category: 'SKILL' })
  } catch (err: any) {
    toast.error(err.response?.data?.name?.[0] || err.response?.data?.detail || 'Failed to add skill')
  } finally {
    addingNewSkill.value = false
  }
}

/* ---------- Experience ---------- */
function resetExpForm() {
  expForm.value = { title: '', company_name: '', description: '', start_date: '', end_date: '', is_current: false }
  expErrors.value = {}
}

async function submitExperience() {
  expErrors.value = {}
  if (!expForm.value.title || !expForm.value.start_date) {
    expErrors.value.title = 'Title and start date are required'
    return
  }
  try {
    await profilesStore.createExperience({
      title: expForm.value.title,
      company_name: expForm.value.company_name || undefined,
      description: expForm.value.description || undefined,
      start_date: expForm.value.start_date,
      end_date: expForm.value.end_date || undefined,
      is_current: expForm.value.is_current,
    })
    toast.success('Experience added')
    showAddExperience.value = false
    resetExpForm()
    await profilesStore.fetchProviderProfile()
    await profilesStore.fetchExperiences()
  } catch (err: any) {
    const data = err.response?.data
    if (data && typeof data === 'object') {
      Object.keys(data).forEach((key) => {
        const val = data[key]
        expErrors.value[key] = Array.isArray(val) ? val[0] : val
      })
    } else {
      toast.error('Failed to add experience')
    }
  }
}

async function deleteExperience(id: string) {
  try {
    await profilesStore.deleteExperience(id)
    toast.success('Experience removed')
    await profilesStore.fetchProviderProfile()
    await profilesStore.fetchExperiences()
  } catch {
    toast.error('Failed to remove experience')
  }
}

function formatDate(dateString: string) {
  if (!dateString) return ''
  return new Date(dateString).toLocaleDateString('en-US', { month: 'short', year: 'numeric' })
}

/* ---------- Edit profile ---------- */
function openEdit() {
  const p = profilesStore.profile
  const pp = profilesStore.providerProfile
  editForm.value = {
    first_name: p?.first_name || '',
    last_name: p?.last_name || '',
    phone_number: p?.phone_number || '',
    location: p?.location || '',
    bio: p?.bio || '',
    hourly_rate: pp?.hourly_rate ?? '',
    years_of_experience: pp?.years_of_experience ?? '',
  }
  editErrors.value = {}
  showEditProfile.value = true
}

function collectErrors(err: any) {
  const data = err.response?.data
  if (data && typeof data === 'object') {
    Object.keys(data).forEach((key) => {
      const val = data[key]
      editErrors.value[key] = Array.isArray(val) ? val[0] : val
    })
    return true
  }
  return false
}

function numOrNull(v: string | number) {
  if (v === '' || v == null) return null
  const n = Number(v)
  return Number.isFinite(n) ? n : null
}

async function saveProfile() {
  editErrors.value = {}
  savingProfile.value = true
  const { hourly_rate, years_of_experience, ...base } = editForm.value
  try {
    await profilesStore.updateProfile(base)
    if (isProviderSide.value) {
      await profilesStore.updateProviderProfile({
        hourly_rate: numOrNull(hourly_rate) as number | undefined,
        years_of_experience: numOrNull(years_of_experience) as number | undefined,
      })
      await profilesStore.fetchProviderProfile()
    }
    showEditProfile.value = false
    toast.success('Profile updated')
  } catch (err: any) {
    if (!collectErrors(err)) toast.error('Failed to update profile')
  } finally {
    savingProfile.value = false
  }
}

function triggerAvatarUpload() {
  avatarInputRef.value?.click()
}

const MAX_AVATAR_SOURCE_BYTES = 20 * 1024 * 1024 // the cropped upload itself is ~100 KB
const avatarSource = ref<File | null>(null)
const showAvatarCrop = ref(false)
const uploadingAvatar = ref(false)

/** Picking a file opens the cropper; the cropped result is what gets uploaded. */
function onAvatarFileChange(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = '' // allow re-picking the same file
  if (!file) return
  if (!file.type.startsWith('image/')) {
    toast.error('Please select an image file')
    return
  }
  if (file.size > MAX_AVATAR_SOURCE_BYTES) {
    toast.error('That image is over 20 MB. Please pick a smaller one.')
    return
  }
  avatarSource.value = file
  showAvatarCrop.value = true
}

async function onAvatarCropped(file: File) {
  uploadingAvatar.value = true
  try {
    await profilesStore.uploadAvatar(file)
    toast.success('Profile picture updated')
    showAvatarCrop.value = false
  } catch {
    toast.error('Failed to upload photo')
  } finally {
    uploadingAvatar.value = false
  }
}

/* ---------- Stripe ---------- */
async function fetchStripeStatus() {
  stripeConnectLoading.value = true
  try {
    const res = await paymentsService.getStripeConnectStatus()
    stripeConnectStatus.value = res.data
  } catch {
    stripeConnectStatus.value = null
  } finally {
    stripeConnectLoading.value = false
  }
}

async function connectStripe() {
  stripeOnboardLoading.value = true
  try {
    const res = await paymentsService.onboardStripeConnect()
    const url = res.data.onboarding_url
    if (url) window.location.href = url
    else toast.error('Could not get Stripe onboarding link')
  } catch (err: any) {
    toast.error(err.response?.data?.error ?? 'Failed to start Stripe connection')
  } finally {
    stripeOnboardLoading.value = false
  }
}

async function openStripeDashboard() {
  stripeDashboardLoading.value = true
  try {
    const res = await paymentsService.loginStripeConnect()
    const url = res.data.login_url
    if (url) window.location.href = url
    else toast.error('Could not get Stripe dashboard link')
  } catch (err: any) {
    toast.error(err.response?.data?.error ?? 'Failed to open Stripe dashboard')
  } finally {
    stripeDashboardLoading.value = false
  }
}

async function loadRatingStats(id: string) {
  try {
    const { data: stats } = await ratingsService.getStats(id)
    const total = stats.total_ratings ?? 0
    const countP = stats.rating_count_as_provider ?? 0
    const countC = stats.rating_count_as_client ?? 0
    const avgP = stats.average_rating_as_provider ?? 0
    const avgC = stats.average_rating_as_client ?? 0
    ratingStats.value = {
      ...stats,
      average_rating: total > 0 ? (avgP * countP + avgC * countC) / total : 0,
      total_ratings: total,
    }
  } catch (err) {
    console.error('Failed to fetch rating stats:', err)
  }
}

onMounted(async () => {
  await profilesStore.fetchProfile()

  const tasks: Promise<unknown>[] = [loadProfileContracts()]

  if (isProviderSide.value) {
    tasks.push(fetchStripeStatus())
    providerSectionsLoading.value = true
    tasks.push(
      Promise.all([
        profilesStore.fetchProviderProfile(),
        profilesStore.fetchTags({ category: 'SKILL' }),
        profilesStore.fetchExperiences(),
      ]).finally(() => {
        providerSectionsLoading.value = false
      }),
    )
  }

  if (userId.value) tasks.push(loadRatingStats(userId.value))

  await Promise.all(tasks)
})
</script>
