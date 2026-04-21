import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { Ledger, AppConfig, OverviewStats, BudgetProgress } from '@/types'
import { ledgerApi, systemApi, budgetApi } from '@/api'

export const useAppStore = defineStore('app', () => {
  const ledgers = ref<Ledger[]>([])
  const currentLedger = ref<Ledger | null>(null)
  const appConfig = ref<AppConfig | null>(null)
  const overviewStats = ref<OverviewStats | null>(null)
  const budgetProgress = ref<BudgetProgress | null>(null)
  const loading = ref(false)

  const currentLedgerId = computed(() => currentLedger.value?.id || 'default')
  const currentLedgerName = computed(() => currentLedger.value?.name || '默认账本')

  async function initApp() {
    try {
      loading.value = true
      await Promise.all([
        fetchLedgers(),
        fetchConfig()
      ])
    } finally {
      loading.value = false
    }
  }

  async function fetchLedgers() {
    try {
      ledgers.value = await ledgerApi.getLedgers()
      if (!currentLedger.value && ledgers.value.length > 0) {
        currentLedger.value = ledgers.value.find(l => l.is_default) || ledgers.value[0]
      }
    } catch (error) {
      console.error('Failed to fetch ledgers:', error)
    }
  }

  async function fetchConfig() {
    try {
      appConfig.value = await systemApi.getConfig()
    } catch (error) {
      console.error('Failed to fetch config:', error)
    }
  }

  async function switchLedger(ledger: Ledger) {
    currentLedger.value = ledger
    await fetchOverviewStats()
    await fetchBudgetProgress()
  }

  async function fetchOverviewStats() {
    if (!currentLedger.value) return
    try {
      const stats = await ledgerApi.getLedgerStats(currentLedger.value.id)
      overviewStats.value = stats.overview
    } catch (error) {
      console.error('Failed to fetch overview stats:', error)
    }
  }

  async function fetchBudgetProgress() {
    if (!currentLedger.value) return
    try {
      budgetProgress.value = await budgetApi.getBudgetProgress(currentLedger.value.id)
    } catch (error) {
      console.error('Failed to fetch budget progress:', error)
    }
  }

  async function createLedger(name: string) {
    const newLedger = await ledgerApi.createLedger(name)
    await fetchLedgers()
    return newLedger
  }

  async function deleteLedger(ledgerId: string) {
    await ledgerApi.deleteLedger(ledgerId)
    if (currentLedger.value?.id === ledgerId) {
      currentLedger.value = null
    }
    await fetchLedgers()
  }

  async function refreshAll() {
    await Promise.all([
      fetchLedgers(),
      fetchOverviewStats(),
      fetchBudgetProgress()
    ])
  }

  return {
    ledgers,
    currentLedger,
    appConfig,
    overviewStats,
    budgetProgress,
    loading,
    currentLedgerId,
    currentLedgerName,
    initApp,
    fetchLedgers,
    fetchConfig,
    switchLedger,
    fetchOverviewStats,
    fetchBudgetProgress,
    createLedger,
    deleteLedger,
    refreshAll
  }
})
