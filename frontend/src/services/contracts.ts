import type { ProviderBadgeCode } from './profiles'
import api from './api'
import { AxiosResponse } from 'axios'

export interface PaginatedResponse<T> {
  count: number
  next: string | null
  previous: string | null
  results: T[]
}

export type PaymentSchedule = 'FIXED' | 'HOURLY'

export interface Contract {
  id: string
  job?: string | null
  job_title?: string | null
  job_application?: string
  client: string
  client_name?: string
  client_email?: string
  provider: string
  provider_name?: string
  provider_email?: string
  provider_badge?: ProviderBadgeCode | null
  title?: string
  description?: string
  terms: string
  total_amount: number
  currency?: string
  payment_schedule?: PaymentSchedule
  hourly_rate?: number | null
  status: string
  signed_by_client?: boolean
  signed_by_provider?: boolean
  is_fully_signed?: boolean
  signatures?: ContractSignature[]
  start_date?: string
  end_date?: string
  created_at: string
  milestones?: ContractMilestone[]
  time_entries?: TimeEntry[]
  /** Approved-but-unpaid work that blocks closing (detail endpoint, ACTIVE contracts only). */
  outstanding?: ContractOutstanding | null
  /** null for hourly contracts (open-ended). */
  completion_percentage?: number | null
  /** FIXED only: sum of milestone amounts */
  milestones_allocated?: number | string | null
  /** FIXED only: total_amount − allocated */
  milestones_remaining?: number | string | null
}

export interface ContractOutstanding {
  amount: string
  milestones: { id: string; title: string; amount: string }[]
  time_entries: number
  hours: string
  /** A payment for some of it is in flight; closing waits for it to clear. */
  processing: boolean
}

export interface TimeEntry {
  id: string
  contract: string
  provider: string
  date: string
  hours: number
  description?: string
  status: 'PENDING_APPROVAL' | 'APPROVED' | 'REJECTED' | 'PAID'
  approved_by?: string | null
  approved_at?: string | null
  amount?: number | null
  created_at: string
  updated_at: string
}

export interface ContractMilestone {
  id: string
  contract: string
  title: string
  description?: string
  amount: number
  due_date?: string | null
  status: 'PENDING' | 'IN_PROGRESS' | 'COMPLETED' | 'CANCELLED'
  order: number
  completed_at?: string
  created_at: string
  updated_at?: string
}

export interface ContractSignature {
  id: string
  contract: string
  signer: string
  signer_email?: string
  signer_name?: string
  is_signed: boolean
  signed_at?: string
}

/** Payload for creating a contract (backend: provider_id, job?, job_application?, title, description, terms, total_amount (FIXED only), currency, payment_schedule, hourly_rate (HOURLY only), start_date, end_date?) */
export interface CreateContractPayload {
  provider_id: string
  job?: string
  job_application?: string
  title: string
  description: string
  terms: string
  /** FIXED only; hourly contracts have no total. */
  total_amount?: number
  currency?: string
  payment_schedule?: PaymentSchedule
  hourly_rate?: number | null
  start_date: string
  end_date?: string
}

export const contractsService = {
  list(params?: {
    my_contracts?: string
    status?: string
    page?: number
    page_size?: number
    provider?: string
    client?: string
  }): Promise<AxiosResponse<PaginatedResponse<Contract>>> {
    return api.get('/contracts/', { params })
  },
  get(id: string): Promise<AxiosResponse<Contract>> {
    return api.get(`/contracts/${id}/`)
  },
  create(data: CreateContractPayload): Promise<AxiosResponse<Contract>> {
    return api.post('/contracts/', data)
  },
  update(id: string, data: Partial<Contract>): Promise<AxiosResponse<Contract>> {
    return api.patch(`/contracts/${id}/`, data)
  },
  sign(id: string, data: { signature_data: string; signature_type?: string }): Promise<AxiosResponse<ContractSignature>> {
    return api.post(`/contracts/${id}/sign/`, { signature_type: data.signature_type ?? 'DIGITAL', ...data })
  },
  delete(id: string): Promise<AxiosResponse<void>> {
    return api.delete(`/contracts/${id}/`)
  },
  getMilestones(contractId: string): Promise<AxiosResponse<PaginatedResponse<ContractMilestone>>> {
    return api.get(`/contracts/${contractId}/milestones/`)
  },
  createMilestone(contractId: string, data: Partial<ContractMilestone>): Promise<AxiosResponse<ContractMilestone>> {
    return api.post(`/contracts/${contractId}/milestones/`, data)
  },
  updateMilestone(id: string, data: Partial<ContractMilestone>): Promise<AxiosResponse<ContractMilestone>> {
    return api.patch(`/contracts/milestones/${id}/`, data)
  },
  deleteMilestone(id: string): Promise<AxiosResponse<void>> {
    return api.delete(`/contracts/milestones/${id}/`)
  },
  getTimeEntries(contractId: string): Promise<AxiosResponse<PaginatedResponse<TimeEntry>>> {
    return api.get(`/contracts/${contractId}/time-entries/`)
  },
  createTimeEntry(contractId: string, data: { date: string; hours: number; description?: string }): Promise<AxiosResponse<TimeEntry>> {
    return api.post(`/contracts/${contractId}/time-entries/`, data)
  },
  updateTimeEntry(id: string, data: Partial<TimeEntry>): Promise<AxiosResponse<TimeEntry>> {
    return api.patch(`/contracts/time-entries/${id}/`, data)
  },
}
