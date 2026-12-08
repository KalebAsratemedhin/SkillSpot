<template>
  <AuthShell tag="New account">
    <template #headline>
      Every trade<br />
      needs a <span class="font-serif-accent font-normal italic tracking-[-0.02em] text-amber">spot.</span>
    </template>
    <template #lede>
      {{ isProvider
        ? 'Build a profile once, get matched with local jobs, and get paid when the work is done.'
        : 'Describe the job, compare local pros, and keep the contract, chat and payment in one place.' }}
    </template>

    <template #visual>
      <p class="mb-5 font-mono text-[11px] uppercase tracking-[0.2em] text-slate-500">
        How it goes · {{ isProvider ? 'for pros' : 'for clients' }}
      </p>
      <ol class="relative max-w-sm space-y-5 border-l border-dashed border-white/15 pl-7">
        <li v-for="(step, i) in steps" :key="step.title + form.user_type" class="relative">
          <span
            class="absolute -left-[42px] flex size-7 items-center justify-center rounded-full font-mono text-[11px] font-bold"
            :class="i === 0 ? 'bg-amber text-midnight' : 'border border-white/15 bg-ink text-slate-400'"
          >{{ String(i + 1).padStart(2, '0') }}</span>
          <p class="font-semibold" :class="i === 0 ? 'text-white' : 'text-slate-300'">{{ step.title }}</p>
          <p class="mt-0.5 text-sm text-slate-500">{{ step.body }}</p>
        </li>
      </ol>
    </template>

    <template #switch>
      Have an account?
      <router-link to="/login" class="ml-1.5 font-semibold text-midnight underline decoration-amber decoration-2 underline-offset-4 hover:decoration-midnight">
        Sign in
      </router-link>
    </template>

    <div>
      <p class="font-mono text-[11px] uppercase tracking-[0.2em] text-amber-dark">Create account</p>
      <h1 class="mt-3 font-display text-4xl font-bold tracking-[-0.03em] text-midnight">Join SkillSpot.</h1>
      <p class="mt-2 text-slate-600">Free to join. Takes about a minute.</p>
    </div>

    <form class="mt-10 space-y-6" novalidate @submit.prevent="handleSubmit">
      <fieldset>
        <legend :class="labelClass">I'm here to</legend>
        <div class="mt-2 grid grid-cols-2 gap-3">
          <label
            v-for="role in roles"
            :key="role.value"
            class="group relative flex cursor-pointer flex-col rounded-xl border p-4 transition-all has-[:focus-visible]:ring-4 has-[:focus-visible]:ring-amber/25"
            :class="form.user_type === role.value
              ? 'border-midnight bg-midnight text-white shadow-[0_12px_30px_-14px_rgba(10,17,40,0.8)]'
              : 'border-slate-300 bg-white text-midnight hover:border-slate-400'"
          >
            <input v-model="form.user_type" :value="role.value" type="radio" name="role" class="sr-only" />
            <div class="flex items-center justify-between">
              <span
                class="material-symbols-outlined text-[22px]"
                :class="form.user_type === role.value ? 'icon-fill text-amber' : 'text-slate-400 group-hover:text-midnight'"
              >{{ role.icon }}</span>
              <span
                class="flex size-4 items-center justify-center rounded-full border"
                :class="form.user_type === role.value ? 'border-amber bg-amber' : 'border-slate-300'"
              >
                <span v-if="form.user_type === role.value" class="size-1.5 rounded-full bg-midnight" />
              </span>
            </div>
            <span class="mt-4 font-display text-lg font-bold leading-tight tracking-[-0.02em]">{{ role.title }}</span>
            <span class="mt-0.5 text-xs" :class="form.user_type === role.value ? 'text-slate-400' : 'text-slate-500'">{{ role.hint }}</span>
          </label>
        </div>
        <p v-if="errors.user_type" class="mt-2 text-sm text-red-500">{{ errors.user_type }}</p>
      </fieldset>

      <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <FormField :error="errors.first_name">
          <Label for="first_name" :class="labelClass">First name</Label>
          <Input id="first_name" v-model="form.first_name" placeholder="Abebe" :error="errors.first_name" :class="inputClass(errors.first_name)" />
        </FormField>
        <FormField :error="errors.last_name">
          <Label for="last_name" :class="labelClass">Last name</Label>
          <Input id="last_name" v-model="form.last_name" placeholder="Bekele" :error="errors.last_name" :class="inputClass(errors.last_name)" />
        </FormField>
      </div>

      <FormField :error="errors.email">
        <Label for="email" :class="labelClass">Email</Label>
        <Input id="email" v-model="form.email" type="email" placeholder="you@example.com" :error="errors.email" :class="inputClass(errors.email)" />
      </FormField>

      <FormField :error="errors.password">
        <Label for="password" :class="labelClass">Password</Label>
        <div class="relative">
          <Input
            id="password"
            v-model="form.password"
            :type="showPassword ? 'text' : 'password'"
            placeholder="At least 8 characters"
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
        <div class="flex items-center gap-3 pt-1" aria-live="polite">
          <div class="flex flex-1 gap-1">
            <span
              v-for="n in 4"
              :key="n"
              class="h-1 flex-1 rounded-full transition-colors duration-300"
              :class="n <= strength.score ? strength.bar : 'bg-slate-200'"
            />
          </div>
          <span class="w-20 text-right text-xs font-semibold" :class="strength.text">{{ strength.label }}</span>
        </div>
      </FormField>

      <FormField :error="errors.password_confirm">
        <Label for="password_confirm" :class="labelClass">Confirm password</Label>
        <div class="relative">
          <Input
            id="password_confirm"
            v-model="form.password_confirm"
            :type="showPasswordConfirm ? 'text' : 'password'"
            placeholder="Type it again"
            :error="errors.password_confirm"
            :class="inputClass(errors.password_confirm, 'pr-20')"
          />
          <span
            v-if="passwordsMatch"
            class="material-symbols-outlined pointer-events-none absolute right-12 top-1/2 -translate-y-1/2 text-[20px] text-emerald-500"
            aria-label="Passwords match"
          >check</span>
          <button
            type="button"
            class="absolute right-3 top-1/2 z-10 flex size-8 -translate-y-1/2 items-center justify-center rounded-md text-slate-400 hover:bg-slate-100 hover:text-midnight"
            :aria-label="showPasswordConfirm ? 'Hide password' : 'Show password'"
            @click.stop="showPasswordConfirm = !showPasswordConfirm"
          >
            <span class="material-symbols-outlined text-[20px]">{{ showPasswordConfirm ? 'visibility_off' : 'visibility' }}</span>
          </button>
        </div>
      </FormField>

      <div class="space-y-4 pt-2">
        <Button type="submit" :loading="authStore.loading" :class="submitClass">
          {{ isProvider ? 'Create pro account' : 'Create account' }}
          <span class="material-symbols-outlined text-[20px] transition-transform duration-300 group-hover:translate-x-1">arrow_forward</span>
        </Button>
        <p class="text-center text-xs leading-relaxed text-slate-500">
          By creating an account you agree to the
          <a href="#" class="font-semibold text-slate-700 underline underline-offset-2 hover:text-midnight">Terms</a> and
          <a href="#" class="font-semibold text-slate-700 underline underline-offset-2 hover:text-midnight">Privacy Policy</a>.
        </p>
      </div>
    </form>
  </AuthShell>
</template>

<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { toast } from 'vue-sonner'
import { useAuthStore } from '@/stores/auth'
import { registerSchema, type RegisterFormData } from '@/lib/validations/auth'
import AuthShell from '@/components/auth/AuthShell.vue'
import { inputClass, labelClass, submitClass } from '@/components/auth/styles'
import Input from '@/components/ui/Input.vue'
import Button from '@/components/ui/Button.vue'
import Label from '@/components/ui/Label.vue'
import FormField from '@/components/ui/FormField.vue'

const router = useRouter()
const authStore = useAuthStore()
const showPassword = ref(false)
const showPasswordConfirm = ref(false)

const form = reactive<RegisterFormData>({
  first_name: '',
  last_name: '',
  email: '',
  user_type: 'client',
  password: '',
  password_confirm: '',
})

const errors = reactive({
  first_name: '',
  last_name: '',
  email: '',
  user_type: '',
  password: '',
  password_confirm: '',
})

const roles = [
  { value: 'client', icon: 'person_search', title: 'Hire a pro', hint: 'Post jobs, compare quotes' },
  { value: 'provider', icon: 'construction', title: 'Find work', hint: 'Offer services, get paid' },
] as const

const isProvider = computed(() => form.user_type === 'provider')

const steps = computed(() =>
  isProvider.value
    ? [
        { title: 'Set up your profile', body: 'Your trade, service area and rates.' },
        { title: 'Apply or get invited', body: 'Respond to local jobs that fit your skills.' },
        { title: 'Sign, work, get paid', body: 'Agree on a contract, finish the job, receive payment.' },
      ]
    : [
        { title: 'Post the job', body: 'What needs doing, where, and your budget.' },
        { title: 'Pick a pro', body: 'Compare profiles and applications, then chat.' },
        { title: 'Sign and pay securely', body: 'Agree on a contract and pay when the work is done.' },
      ],
)

const strength = computed(() => {
  const p = form.password
  if (!p) return { score: 0, label: '', bar: '', text: 'text-slate-400' }
  let score = 0
  if (p.length >= 8) score++
  if (p.length >= 12) score++
  if (/[a-z]/.test(p) && /[A-Z]/.test(p)) score++
  if (/\d/.test(p) && /[^A-Za-z0-9]/.test(p)) score++
  if (p.length < 8 || /^\d+$/.test(p)) score = Math.min(score, 1)
  score = Math.max(score, 1)
  const levels = [
    { label: 'Too weak', bar: 'bg-red-400', text: 'text-red-500' },
    { label: 'Okay', bar: 'bg-amber-soft', text: 'text-amber-dark' },
    { label: 'Good', bar: 'bg-amber', text: 'text-amber-dark' },
    { label: 'Strong', bar: 'bg-emerald-500', text: 'text-emerald-600' },
  ]
  return { score, ...levels[score - 1] }
})

const passwordsMatch = computed(
  () => form.password_confirm.length > 0 && form.password === form.password_confirm,
)

function getFirstMessage(data: Record<string, unknown>): string {
  return data.error as string || 'Registration failed. Please check the form.'
}

async function handleSubmit() {
  Object.keys(errors).forEach(key => {
    errors[key as keyof typeof errors] = ''
  })

  try {
    const validated = registerSchema.parse(form)
    await authStore.register(validated)
    router.push('/jobs')
  } catch (err: any) {
    if (err.name === 'ZodError') {
      const first = err.issues?.[0]
      const message = first ? (first.message as string) : 'Please fix the form errors.'
      toast.error(message)
      err.issues.forEach((issue: { path: (string | number)[]; message: string }) => {
        const field = issue.path[0] as keyof typeof errors
        if (field in errors) {
          errors[field] = issue.message
        }
      })
    } else if (err.response?.data) {
      const data = err.response.data as Record<string, unknown>
      const message = getFirstMessage(data)
      toast.error(message)
      Object.keys(data).forEach(key => {
        if (key in errors) {
          const val = data[key]
          errors[key as keyof typeof errors] = Array.isArray(val) ? (val[0] as string) : (val as string)
        }
      })
    } else {
      toast.error('Registration failed. Please try again.')
    }
  }
}
</script>
