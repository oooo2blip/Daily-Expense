import request from './http'
import type { Expense, CreateExpenseRequest, UpdateExpenseRequest, DailyStats, MonthlyStats, PaginatedResponse } from '@/types'

export interface ExpenseQueryParams {
  ledgerId?: string
  category?: string
  paymentMethod?: string
  startDate?: string
  endDate?: string
  page?: number
  pageSize?: number
}

export const expenseApi = {
  getExpenses(params?: ExpenseQueryParams): Promise<PaginatedResponse<Expense>> {
    const queryParams = new URLSearchParams()
    
    if (params?.ledgerId) queryParams.append('ledger_id', params.ledgerId)
    if (params?.category) queryParams.append('category', params.category)
    if (params?.paymentMethod) queryParams.append('payment_method', params.paymentMethod)
    if (params?.startDate) queryParams.append('start_date', params.startDate)
    if (params?.endDate) queryParams.append('end_date', params.endDate)
    if (params?.page) queryParams.append('page', params.page.toString())
    if (params?.pageSize) queryParams.append('page_size', params.pageSize.toString())

    const queryString = queryParams.toString()
    const url = queryString ? `/expenses/?${queryString}` : '/expenses/'
    
    return request.get<PaginatedResponse<Expense>>(url).then(res => res.data)
  },

  getExpense(expenseId: number, ledgerId?: string): Promise<Expense> {
    const queryString = ledgerId ? `?ledger_id=${ledgerId}` : ''
    return request.get<Expense>(`/expenses/${expenseId}${queryString}`).then(res => res.data)
  },

  createExpense(expense: CreateExpenseRequest, ledgerId?: string): Promise<{ id: number }> {
    const queryString = ledgerId ? `?ledger_id=${ledgerId}` : ''
    return request.post<{ id: number }>(`/expenses/${queryString}`, expense).then(res => res.data)
  },

  updateExpense(expenseId: number, updates: UpdateExpenseRequest, ledgerId?: string): Promise<void> {
    const queryString = ledgerId ? `?ledger_id=${ledgerId}` : ''
    return request.put(`/expenses/${expenseId}${queryString}`, updates).then(() => {})
  },

  deleteExpense(expenseId: number, ledgerId?: string): Promise<void> {
    const queryString = ledgerId ? `?ledger_id=${ledgerId}` : ''
    return request.delete(`/expenses/${expenseId}${queryString}`).then(() => {})
  },

  getDailyStats(params?: {
    ledgerId?: string
    startDate?: string
    endDate?: string
  }): Promise<DailyStats[]> {
    const queryParams = new URLSearchParams()
    
    if (params?.ledgerId) queryParams.append('ledger_id', params.ledgerId)
    if (params?.startDate) queryParams.append('start_date', params.startDate)
    if (params?.endDate) queryParams.append('end_date', params.endDate)

    const queryString = queryParams.toString()
    const url = queryString ? `/expenses/daily/stats?${queryString}` : '/expenses/daily/stats'
    
    return request.get<DailyStats[]>(url).then(res => res.data)
  },

  getMonthlyStats(ledgerId?: string): Promise<MonthlyStats[]> {
    const queryString = ledgerId ? `?ledger_id=${ledgerId}` : ''
    return request.get<MonthlyStats[]>(`/expenses/monthly/stats${queryString}`).then(res => res.data)
  }
}

export default expenseApi
