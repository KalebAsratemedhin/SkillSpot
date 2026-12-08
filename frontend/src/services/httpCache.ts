/**
 * Client-side HTTP cache for the API (axios-cache-interceptor, in memory).
 *
 * What it gives every service call, with no changes in views:
 *  - Identical GETs in flight at the same time share one request.
 *  - Repeat GETs inside a short, per-endpoint TTL are answered from memory
 *    (back/forward navigation, tab switches, components asking for the same data).
 *  - Any successful write (POST/PUT/PATCH/DELETE) drops cached reads for the areas
 *    it can affect, so you never see your own change undone by a stale read.
 *  - Writes in another tab, and live server events (inbox socket), invalidate too.
 *  - If the network fails, the last good copy is served instead of an error.
 *
 * Entries are keyed by user, and the whole cache is wiped on login/logout.
 * Realtime areas (messaging, notifications) and one-shot Stripe links are never cached.
 */
import type { AxiosInstance, InternalAxiosRequestConfig } from 'axios'
import {
  buildMemoryStorage,
  setupCache,
  type AxiosCacheInstance,
  type CacheAxiosResponse,
  type CacheRequestConfig,
} from 'axios-cache-interceptor'

const SECOND = 1000
const MINUTE = 60 * SECOND

/** Top-level API areas, i.e. the first path segment after /api/v1. */
export type CacheGroup =
  | 'auth'
  | 'jobs'
  | 'profiles'
  | 'contracts'
  | 'payments'
  | 'ratings'
  | 'messaging'
  | 'notifications'

/** Never cached: realtime data and single-use links. */
const NO_CACHE: RegExp[] = [
  /^\/messaging\//,
  /^\/notifications\//,
  /^\/payments\/stripe-connect\//,
  /^\/auth\/(?!users\/me\/)/, // token endpoints etc.; /auth/users/me/ is cacheable
]

/** First match wins. Values are how long a response counts as fresh. */
const TTL_RULES: [RegExp, number][] = [
  [/^\/profiles\/tags\//, 30 * MINUTE], // skill/category catalogue, rarely changes
  [/^\/(auth\/users\/me|profiles\/me|profiles\/provider|profiles\/experiences)\//, 5 * MINUTE], // only you change these
  [/^\/profiles\/providers\//, 2 * MINUTE], // public directory
  [/^\/ratings\/(providers|clients)\//, 2 * MINUTE],
  [/^\/jobs\/(applications|invitations)\//, 30 * SECOND],
  [/^\/jobs\/[^/]+\/applications\//, 30 * SECOND],
  [/^\/jobs\//, 1 * MINUTE],
  [/^\/(contracts|payments)\//, 30 * SECOND], // money: keep it short
]
const DEFAULT_TTL = 1 * MINUTE

/** A write to the key area also invalidates these. */
const DEPENDENTS: Partial<Record<CacheGroup, CacheGroup[]>> = {
  jobs: ['jobs', 'contracts', 'profiles'],
  contracts: ['contracts', 'payments', 'jobs', 'profiles'],
  payments: ['payments', 'contracts', 'profiles'],
  profiles: ['profiles', 'jobs', 'auth', 'contracts'],
  ratings: ['ratings', 'profiles', 'contracts', 'jobs'],
  messaging: [],
  notifications: [],
}

/** Live notification category -> areas whose data it means has changed. */
const CATEGORY_GROUPS: Record<string, CacheGroup[]> = {
  JOB: ['jobs'],
  CONTRACT: ['contracts', 'payments'],
  PAYMENT: ['payments', 'contracts', 'profiles'],
  REVIEW: ['ratings', 'profiles'],
}

/* ------------------------------------------------------------------ */
/* Keys                                                                */
/* ------------------------------------------------------------------ */

let apiPrefix = '/api/v1'

/** '/jobs/?page=2' regardless of whether the caller passed a relative or absolute URL. */
function apiPath(url = ''): string {
  let path = url
  if (/^https?:\/\//i.test(path)) {
    const u = new URL(path)
    path = u.pathname + u.search
  }
  if (apiPrefix && path.startsWith(apiPrefix)) path = path.slice(apiPrefix.length)
  return path.startsWith('/') ? path : `/${path}`
}

function groupOf(path: string): CacheGroup | null {
  const seg = path.split('?')[0].split('/')[1]
  return (seg as CacheGroup) || null
}

/** Who the cached data belongs to (from the access token; 'anon' if none). */
function currentUserId(): string {
  const token = localStorage.getItem('access_token')
  if (!token) return 'anon'
  try {
    const payload = JSON.parse(atob(token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')))
    return String(payload.user_id ?? payload.sub ?? 'user')
  } catch {
    return 'user'
  }
}

/** Query string with params merged and sorted, so {a,b} and {b,a} share an entry. */
function stableQuery(path: string, params: unknown): string {
  const [, search = ''] = path.split('?')
  const entries: [string, string][] = [...new URLSearchParams(search).entries()]
  if (params && typeof params === 'object') {
    for (const [k, v] of Object.entries(params as Record<string, unknown>)) {
      if (v === undefined || v === null) continue // axios drops these too
      if (Array.isArray(v)) v.forEach((item) => entries.push([k, String(item)]))
      else entries.push([k, String(v)])
    }
  }
  entries.sort(([a, av], [b, bv]) => (a === b ? av.localeCompare(bv) : a.localeCompare(b)))
  return new URLSearchParams(entries).toString()
}

/** Readable key, `<user>|<path>?<query>`, so areas can be invalidated by prefix. */
function generateKey(config: CacheRequestConfig): string {
  const path = apiPath(config.url)
  const query = stableQuery(path, config.params)
  return `${currentUserId()}|${path.split('?')[0]}${query ? `?${query}` : ''}`
}

/* ------------------------------------------------------------------ */
/* Storage & invalidation                                              */
/* ------------------------------------------------------------------ */

const storage = buildMemoryStorage(
  'double', // clone in and out: views that mutate response data can't corrupt the cache
  MINUTE, // sweep expired entries every minute
  300, // cap entries
  10 * MINUTE, // stale copies kept this long for offline fallback
)

const channel = typeof BroadcastChannel !== 'undefined' ? new BroadcastChannel('skillspot-http-cache') : null
type CacheMessage = { type: 'invalidate'; groups: CacheGroup[] | 'all' }

function dropLocal(groups: CacheGroup[] | 'all') {
  if (import.meta.env.DEV) console.log(`%c[cache] DROP%c ${groups === 'all' ? 'everything' : groups.join(', ') || '(nothing)'}`, 'color:#9333ea;font-weight:bold', 'color:inherit')
  if (groups === 'all') {
    storage.data.clear()
    return
  }
  if (!groups.length) return
  for (const key of [...storage.data.keys()]) {
    const path = key.slice(key.indexOf('|') + 1)
    const g = groupOf(path)
    if (g && groups.includes(g)) storage.data.delete(key)
  }
}

/** Drop cached reads for the given areas, here and in the user's other tabs. */
export function invalidate(groups: CacheGroup[] | 'all') {
  dropLocal(groups)
  channel?.postMessage({ type: 'invalidate', groups } satisfies CacheMessage)
}

/** Everything: on login, logout, or account switch. */
export function clearApiCache() {
  invalidate('all')
}

/** A live notification arrived: the data it's about has changed server-side. */
export function invalidateForCategory(category?: string | null) {
  const groups = category ? CATEGORY_GROUPS[category] : undefined
  if (groups?.length) dropLocal(groups) // every tab gets its own socket frame
}

channel?.addEventListener('message', (e: MessageEvent<CacheMessage>) => {
  if (e.data?.type === 'invalidate') dropLocal(e.data.groups)
})

/* ------------------------------------------------------------------ */
/* Setup                                                               */
/* ------------------------------------------------------------------ */

function ttlFor(response: CacheAxiosResponse): number {
  const path = apiPath(response.config.url)
  return TTL_RULES.find(([re]) => re.test(path))?.[1] ?? DEFAULT_TTL
}

const WRITE_METHODS = new Set(['post', 'put', 'patch', 'delete'])

/**
 * Wrap the API instance. Call this before adding auth interceptors so they run in
 * the right order (axios runs request interceptors last-added first).
 */
export function withHttpCache(instance: AxiosInstance, baseURL: string): AxiosCacheInstance {
  try {
    apiPrefix = new URL(baseURL, window.location.origin).pathname.replace(/\/$/, '')
  } catch {
    /* keep default */
  }

  const api = setupCache(instance, {
    storage,
    generateKey,
    ttl: ttlFor,
    interpretHeader: false, // the API sends no cache headers; our TTL table decides
    // Don't add Cache-Control/Pragma/Expires to requests: they aren't CORS-safelisted, so
    // cross-origin calls (e.g. Vercel -> Render) fail the preflight. Our cache is in memory,
    // so the browser's HTTP cache doesn't need to be told anything.
    cacheTakeover: false,
    methods: ['get'],
    cachePredicate: { statusCheck: (status) => status >= 200 && status < 300 },
    // Offline / server unreachable: show the last good copy instead of an error page.
    staleIfError: (_res, _cache, error) => (!(error as { response?: unknown })?.response ? 10 * MINUTE : false),
  })

  // Opt realtime / single-use endpoints out entirely (no storage, no dedupe).
  api.interceptors.request.use((config: InternalAxiosRequestConfig & CacheRequestConfig) => {
    if ((config.method ?? 'get').toLowerCase() === 'get' && NO_CACHE.some((re) => re.test(apiPath(config.url)))) {
      config.cache = false
    }
    return config
  })

  // Dev only: one console line per API call showing whether the cache answered it.
  if (import.meta.env.DEV) {
    api.interceptors.response.use(
      (response) => {
        const method = (response.config.method ?? 'get').toUpperCase()
        const key = (response as CacheAxiosResponse).id
        const tag = response.config.cache === false
          ? ['SKIP', 'color:#94a3b8']
          : (response as CacheAxiosResponse).cached
            ? ['HIT ', 'color:#16a34a;font-weight:bold']
            : method === 'GET'
              ? ['MISS', 'color:#d97706;font-weight:bold']
              : ['SEND', 'color:#2563eb']
        console.log(`%c[cache] ${tag[0]}%c ${method} ${key ?? apiPath(response.config.url)}`, tag[1], 'color:inherit')
        return response
      },
      (error) => {
        const cfg = error?.config
        if (cfg) console.log(`%c[cache] ERR %c ${(cfg.method ?? 'get').toUpperCase()} ${apiPath(cfg.url)}`, 'color:#dc2626;font-weight:bold', 'color:inherit')
        return Promise.reject(error)
      },
    )
  }

  // A successful write makes related reads stale.
  api.interceptors.response.use((response) => {
    const method = (response.config.method ?? 'get').toLowerCase()
    if (WRITE_METHODS.has(method)) {
      const path = apiPath(response.config.url)
      if (/^\/auth\/(login|register|logout|token)/.test(path)) invalidate('all')
      else {
        const group = groupOf(path)
        invalidate(group && group in DEPENDENTS ? DEPENDENTS[group]! : 'all')
      }
    }
    return response
  })

  return api
}
