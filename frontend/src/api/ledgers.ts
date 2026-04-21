import request from './http'
import type { Ledger, OverviewStats, CategoryStats, PaymentStats } from '@/types'

export interface LedgerStats {
  overview: OverviewStats
  categories: CategoryStats[]
  payments: PaymentStats[]
}

export const ledgerApi = {
  getLedgers(): Promise<Ledger[]> {
    return request.get<Ledger[]>('/ledgers/').then(res => res.data)
  },

  getLedger(ledgerId: string): Promise<Ledger> {
    return request.get<Ledger>(`/ledgers/${ledgerId}`).then(res => res.data)
  },

  createLedger(name: string): Promise<Ledger> {
    return request.post<Ledger>(`/ledgers/?name=${encodeURIComponent(name)}`).then(res => res.data)
  },

  deleteLedger(ledgerId: string): Promise<void> {
    return request.delete(`/ledgers/${ledgerId}`).then(() => {})
  },

  getLedgerStats(ledgerId: string): Promise<LedgerStats> {
    return request.get<LedgerStats>(`/ledgers/${ledgerId}/stats`).then(res => res.data)
  }
}

export default ledgerApi
