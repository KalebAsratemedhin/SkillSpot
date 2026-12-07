import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'landing',
      component: () => import('@/views/LandingView.vue'),
    },
    {
      path: '/categories',
      name: 'categories',
      component: () => import('@/views/CategoriesView.vue'),
    },
    {
      path: '/about',
      name: 'about',
      component: () => import('@/views/AboutView.vue'),
    },
    {
      path: '/contact',
      name: 'contact',
      component: () => import('@/views/ContactView.vue'),
    },
    {
      path: '/login',
      name: 'login',
      component: () => import('@/views/LoginView.vue'),
      meta: { requiresGuest: true },
    },
    {
      path: '/register',
      name: 'register',
      component: () => import('@/views/RegisterView.vue'),
      meta: { requiresGuest: true },
    },
    {
      // Old URL: the browse page is now the Jobs page.
      path: '/browse',
      redirect: (to) => ({ path: '/jobs', query: to.query }),
    },
    {
      path: '/providers',
      redirect: { path: '/jobs', query: { tab: 'providers' } },
    },
    {
      path: '/providers/:userId',
      name: 'provider-detail',
      component: () => import('@/views/ProviderDetailView.vue'),
    },
    {
      // Old post-login home; kept so bookmarks and stale links still land somewhere.
      path: '/dashboard',
      redirect: '/jobs',
    },
    {
      path: '/jobs',
      name: 'jobs',
      component: () => import('@/views/JobsView.vue'),
      // Public; the "My jobs" tab needs to know the user's role up front.
      meta: { resolveAuth: true },
    },
    {
      path: '/jobs/create',
      name: 'job-create',
      component: () => import('@/views/JobCreateView.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/jobs/:id/edit',
      name: 'job-edit',
      component: () => import('@/views/JobCreateView.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/jobs/:id',
      name: 'job-detail',
      component: () => import('@/views/JobDetailView.vue'),
      // Public read; apply/message still gated in the view
    },
    {
      // Providers' proposals + invitations. Clients manage both inside each job.
      path: '/opportunities',
      name: 'opportunities',
      component: () => import('@/views/OpportunitiesView.vue'),
      meta: { requiresAuth: true, providerOnly: true },
    },
    {
      path: '/applications',
      redirect: (to) => ({ name: 'opportunities', query: { tab: to.query.tab === 'invitations' ? undefined : 'proposals' } }),
    },
    {
      path: '/invitations',
      redirect: { name: 'opportunities', query: { tab: 'invitations' } },
    },
    {
      path: '/profile',
      name: 'profile',
      component: () => import('@/views/ProfileView.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/notifications',
      name: 'notifications',
      component: () => import('@/views/NotificationsView.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/messages',
      name: 'messages',
      component: () => import('@/views/MessagesView.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/messages/:id',
      name: 'conversation',
      component: () => import('@/views/ConversationView.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/contracts',
      name: 'contracts',
      component: () => import('@/views/ContractsView.vue'),
      meta: { requiresAuth: true },
    },
    {
      // Contracts are created in a panel on the Contracts page.
      path: '/contracts/create',
      name: 'contract-create',
      redirect: (to) => ({ path: '/contracts', query: { ...to.query, new: '1' } }),
    },
    {
      path: '/contracts/:id',
      name: 'contract-detail',
      component: () => import('@/views/ContractDetailView.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/payments',
      name: 'payments',
      component: () => import('@/views/PaymentsView.vue'),
      meta: { requiresAuth: true },
    },
    {
      // Old checkout pages; paying now happens in a dialog on the contract page.
      path: '/payments/contract/:contractId/:rest(.*)*',
      redirect: (to) => ({ path: `/contracts/${to.params.contractId}` }),
    },
    {
      path: '/stripe/onboarding/return',
      name: 'stripe-onboarding-return',
      component: () => import('@/views/StripeOnboardingReturnView.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/stripe/onboarding/refresh',
      name: 'stripe-onboarding-refresh',
      component: () => import('@/views/StripeOnboardingReturnView.vue'),
      meta: { requiresAuth: true },
    },
  ],
})

router.beforeEach(async (to, _from, next) => {
  const authStore = useAuthStore()

  const needsAuthCertainty = !!(to.meta.requiresAuth || to.meta.requiresGuest || to.meta.resolveAuth)
  if (needsAuthCertainty && authStore.accessToken && !authStore.user) {
    await authStore.initialize()
  }

  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    next({ name: 'login', query: { redirect: to.fullPath } })
    return
  }

  if (to.meta.providerOnly && !authStore.isProvider) {
    next({ name: 'jobs', query: { tab: 'mine' } })
    return
  }

  if (to.meta.requiresGuest && authStore.isAuthenticated) {
    next({ name: 'jobs' })
    return
  }

  next()
})

export default router
