/** Shared Tailwind classes for the auth forms (merged over the base ui/Input + ui/Button styles). */
export const labelClass = 'text-[13px] font-semibold text-midnight'

const inputBase =
  'h-12 rounded-lg border-slate-300 bg-white px-4 text-[15px] text-midnight shadow-[0_1px_0_rgba(15,23,42,0.04)] placeholder:text-slate-400 transition-colors hover:border-slate-400 focus-visible:border-midnight focus-visible:ring-4 focus-visible:ring-amber/25 focus-visible:ring-offset-0'

export const submitClass =
  'btn-shine group relative h-[52px] w-full overflow-hidden rounded-lg bg-amber text-[15px] font-bold text-midnight shadow-[0_10px_30px_-12px_rgba(245,158,11,0.9)] hover:bg-amber-soft'

/** Input classes; keeps the error border, since our neutral border would otherwise override Input's. */
export function inputClass(error?: string, extra = '') {
  return [
    inputBase,
    error ? 'border-red-400 bg-red-50/40 focus-visible:border-red-500 focus-visible:ring-red-200' : '',
    extra,
  ].join(' ')
}
