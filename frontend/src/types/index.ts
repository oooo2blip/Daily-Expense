export interface Ledger {
  id: string;
  name: string;
  created_at: string;
  is_default: boolean;
}

export interface Expense {
  id: number;
  日期: string;
  类别: string;
  金额: number;
  币种: string;
  支付方式: string;
  地点: string;
  评分: number;
  感受: string;
  备注: string;
}

export interface CreateExpenseRequest {
  日期: string;
  类别: string;
  金额: number;
  币种: string;
  支付方式: string;
  地点: string;
  评分: number;
  感受: string;
  备注: string;
}

export interface UpdateExpenseRequest {
  日期?: string;
  类别?: string;
  金额?: number;
  币种?: string;
  支付方式?: string;
  地点?: string;
  评分?: number;
  感受?: string;
  备注?: string;
}

export interface Budget {
  monthly_budget: number;
  category_budgets: Record<string, number>;
  last_updated: string;
}

export interface OverviewStats {
  今日消费: number;
  今日笔数: number;
  本月消费: number;
  本月笔数: number;
  累计消费: number;
  累计笔数: number;
  日均消费: number;
  总预算: number;
  剩余预算: number;
  预算使用率: number;
}

export interface CategoryStats {
  类别: string;
  总金额: number;
  消费次数: number;
}

export interface PaymentStats {
  支付方式: string;
  总金额: number;
  消费次数: number;
}

export interface DailyStats {
  日期: string;
  消费金额: number;
  消费笔数: number;
}

export interface MonthlyStats {
  月份: string;
  消费金额: number;
}

export interface CategoryProgress {
  类别: string;
  预算: number;
  已消费: number;
  剩余: number;
  使用率: number;
  状态: 'safe' | 'warning' | 'danger';
}

export interface BudgetProgress {
  总预算: number;
  已消费: number;
  剩余: number;
  使用率: number;
  状态: 'safe' | 'warning' | 'danger';
  类别进度: CategoryProgress[];
}

export interface AppConfig {
  default_categories: string[];
  default_payment_methods: string[];
  default_currencies: string[];
  default_currency: string;
  default_monthly_budget: number;
  default_category_budgets: Record<string, number>;
  rating_options: number[];
}

export interface ApiResponse<T = any> {
  success: boolean;
  message: string;
  data: T;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface ErrorResponse {
  success: boolean;
  error: string;
  detail?: string;
}

export const RATING_LABELS: Record<number, string> = {
  1: '😞 很差',
  2: '😕 一般',
  3: '😊 满意',
  4: '😄 很好',
  5: '🤩 非常好'
};

export const PASTEL_COLORS: Record<string, string> = {
  '餐饮美食': '#FF9AA2',
  '交通出行': '#FFB7B2',
  '购物消费': '#FFDAC1',
  '娱乐休闲': '#E2F0CB',
  '居住支出': '#B5EAD7',
  '医疗健康': '#C7CEEA',
  '教育学习': '#D0F0C0',
  '其他支出': '#F0E6D3'
};

export const PROGRESS_COLORS: Record<string, string> = {
  'safe': '#667eea',
  'warning': '#FFB7B2',
  'danger': '#FF6B6B'
};
