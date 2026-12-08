<template>
  <AuthShell tag="Account access">
    <template #headline>
      Back on<br />
      the <span class="font-serif-accent font-normal italic tracking-[-0.02em] text-amber">job.</span>
    </template>
    <template #lede>
      Your open jobs, contracts and conversations are right where you left them.
    </template>

    <template #visual>
      <!-- Work ticket -->
      <div class="relative max-w-sm -rotate-[1.5deg]">
        <div class="absolute inset-0 translate-x-3 translate-y-3 rotate-[3deg] rounded-2xl border border-white/10 bg-white/[0.03]" />
        <div class="relative rounded-2xl bg-[#f4f3ef] text-midnight shadow-[0_30px_60px_-20px_rgba(0,0,0,0.7)]">
          <div class="flex items-center justify-between px-5 pt-4 font-mono text-[11px] uppercase tracking-[0.18em] text-slate-500">
            <span>Work ticket</span>
            <span>No. 2041</span>
          </div>
          <div class="px-5 pb-4 pt-3">
            <p class="font-display text-xl font-bold leading-tight tracking-[-0.02em]">Kitchen panel upgrade</p>
            <dl class="mt-3 grid grid-cols-2 gap-y-2 text-xs">
              <dt class="text-slate-500">Pro</dt>
              <dd class="font-semibold">Licensed electrician</dd>
              <dt class="text-slate-500">Contract</dt>
              <dd class="font-semibold">Signed by both</dd>
              <dt class="text-slate-500">Status</dt>
              <dd class="flex items-center gap-1.5 font-semibold">
                <span class="size-1.5 rounded-full bg-emerald-500" /> In progress
              </dd>
            </dl>
          </div>
          <!-- perforation -->
          <div class="relative h-0 border-t-2 border-dashed border-slate-300">
            <span class="absolute -left-2.5 -top-2.5 size-5 rounded-full bg-ink" />
            <span class="absolute -right-2.5 -top-2.5 size-5 rounded-full bg-ink" />
          </div>
          <div class="flex items-center justify-between px-5 py-3.5">
            <span class="font-mono text-[11px] uppercase tracking-[0.18em] text-slate-500">Next step</span>
            <span class="rounded-md bg-midnight px-2.5 py-1 text-xs font-bold text-amber">Sign in to view</span>
          </div>
        </div>
      </div>
    </template>

    <template #switch>
      New here?
      <router-link to="/register" class="ml-1.5 font-semibold text-midnight underline decoration-amber decoration-2 underline-offset-4 hover:decoration-midnight">
        Create an account
      </router-link>
    </template>

    <div>
      <p class="font-mono text-[11px] uppercase tracking-[0.2em] text-amber-dark">Sign in</p>
      <h1 class="mt-3 font-display text-4xl font-bold tracking-[-0.03em] text-midnight">Welcome back.</h1>
      <p class="mt-2 text-slate-600">Use the email you registered with.</p>
    </div>

    <form class="mt-10 space-y-6" novalidate @submit.prevent="handleSubmit">
      <FormField :error="errors.email">
        <Label for="email" :class="labelClass">Email</Label>
        <Input
          id="email"
          v-model="form.email"
          type="email"
          placeholder="you@example.com"
          :error="errors.email"
          :class="inputClass(errors.email)"
        />
      </FormField>

      <FormField :error="errors.password">
        <div class="flex items-baseline justify-between">
          <Label for="password" :class="labelClass">Password</Label>
          <a href="#" class="text-xs font-semibold text-slate-500 hover:text-midnight">Forgot it?</a>
        </div>
        <div class="relative">
          <Input
            id="password"
            v-model="form.password"
            :type="showPassword ? 'text' : 'password'"
            placeholder="••••••••"
            :error="errors.password"
            :class="inputClass(errors.password, 'pr-12')"
          />
          <button
            type="button"
            class="absolute right-3 top-1/2 z-10 flex size-8 -translate-y-1/2 items-center justify-center rounded-md text-slate-400 hover:bg-slate-100 hover:text-midnight"
            :aria-label="showPassword ? 'Hide password' : 'Show password'"
            @click.stop="showPassword = !showPassword"
          >
            <span class="material-symbols-outlined text-[20px]">{{ showPassword ? 'visibility_off' : 'visibility' }}</span>
          </button>
        </div>
      </FormField>

      <Button type="submit" :loading="authStore.loading" :class="submitClass">
        Sign in
        <span class="material-symbols-outlined text-[20px] transition-transform duration-300 group-hover:translate-x-1">arrow_forward</span>
      </Button>
    </form>
  </AuthShell>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { loginSchema, type LoginFormData } from '@/lib/validations/auth'
import AuthShell from '@/components/auth/AuthShell.vue'
import { inputClass, labelClass, submitClass } from '@/components/auth/styles'
import Input from '@/components/ui/Input.vue'
import Button from '@/components/ui/Button.vue'
import Label from '@/components/ui/Label.vue'
import FormField from '@/components/ui/FormField.vue'

const router = useRouter()
const authStore = useAuthStore()
const showPassword = ref(false)

const form = reactive<LoginFormData>({
  email: '',
  password: '',
})

const errors = reactive({
  email: '',
  password: '',
})

async function handleSubmit() {
  errors.email = ''
  errors.password = ''

  try {
    const validated = loginSchema.parse(form)
    await authStore.login(validated)
    const redirect = router.currentRoute.value.query.redirect as string
    await router.push(redirect || '/jobs')
  } catch (err: any) {
    if (err.name === 'ZodError') {
      err.errors?.forEach((error: any) => {
        const field = error.path?.[0] as keyof typeof errors
        if (field in errors) {
          errors[field] = error.message
        }
      })
    } else if (err.response?.data) {
      const data = err.response.data
      if (data.email) errors.email = Array.isArray(data.email) ? data.email[0] : data.email
      if (data.password) errors.password = Array.isArray(data.password) ? data.password[0] : data.password
      if (data.detail) errors.email = data.detail
      if (data.error) errors.email = data.error
    }
  }
}
</script>
