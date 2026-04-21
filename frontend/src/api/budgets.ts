import request from './http'
import type { Budget, BudgetProgress } from '@/types'

export const budgetApi = {
  getBudget(ledgerId?: string): Promise<Budget> {
    const queryString = ledgerId ? `?ledger_id=${ledgerId}` : ''
    return request.get<Budget>(`/budgets/${queryString}`).then(res => res.data)
  },

  updateBudget(
    monthlyBudget: number,
    categoryBudgets?: Record<string, number>,
    ledgerId?: string
  ): Promise<Budget> {
    const queryParams = new URLSearchParams()
    if (ledgerId) queryParams.append('ledger_id', ledgerId)
    
    const queryString = queryParams.toString()
    const url = queryString ? `/budgets/?${queryString}` : '/budgets/'
    
    return request.put<Budget>(url, {
      monthly_budget: monthlyBudget,
      category_budgets: categoryBudgets
    }).then(res => res.data)
  },

  updateMonthlyBudget(monthlyBudget: number, ledgerId?: string): Promise<Budget> {
    const queryString = ledgerId ? `?ledger_id=${ledgerId}` : ''
    return request.put<Budget>(`/budgets/monthly${queryString}`, {
      monthly_budget: monthlyBudget
    }).then(res => res.data)
  },

  updateCategoryBudgets(
    categoryBudgets: Record<string, number>,
    ledgerId?: string
  ): Promise<Budget> {
    const queryString = ledgerId ? `?ledger_id=${ledgerId}` : ''
    return request.put<Budget>(`/budgets/categories${queryString}`, categoryBudgets).then(res => res.data)
  },

  getBudgetProgress(ledgerId?: string): Promise<BudgetProgress> {
    const queryString = ledgerId ? `?ledger_id=${ledgerId}` : ''
    return request.get<BudgetProgress>(`/budgets/progress${queryString}`).then(res => res.data)
  }
}

export default budgetApi
