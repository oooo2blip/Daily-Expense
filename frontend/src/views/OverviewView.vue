<template>
  <div class="overview-container">
    <h2 class="section-title">📈 消费概览</h2>
    
    <BudgetProgress :budget-progress="budgetProgress" />
    
    <div v-if="overviewStats" class="stats-grid">
      <div class="stat-card frosted-glass-sm">
        <div class="stat-icon">📅</div>
        <div class="stat-content">
          <div class="stat-label">今日消费</div>
          <div class="stat-value">¥{{ overviewStats.今日消费.toFixed(2) }}</div>
          <div class="stat-detail">{{ overviewStats.今日笔数 }} 笔</div>
        </div>
      </div>
      
      <div class="stat-card frosted-glass-sm">
        <div class="stat-icon">📆</div>
        <div class="stat-content">
          <div class="stat-label">本月消费</div>
          <div class="stat-value">¥{{ overviewStats.本月消费.toFixed(2) }}</div>
          <div class="stat-detail">{{ overviewStats.本月笔数 }} 笔</div>
        </div>
      </div>
      
      <div class="stat-card frosted-glass-sm">
        <div class="stat-icon">💰</div>
        <div class="stat-content">
          <div class="stat-label">累计消费</div>
          <div class="stat-value">¥{{ overviewStats.累计消费.toFixed(2) }}</div>
          <div class="stat-detail">{{ overviewStats.累计笔数 }} 笔</div>
        </div>
      </div>
      
      <div class="stat-card frosted-glass-sm">
        <div class="stat-icon">📈</div>
        <div class="stat-content">
          <div class="stat-label">日均消费</div>
          <div class="stat-value">¥{{ overviewStats.日均消费.toFixed(2) }}</div>
        </div>
      </div>
    </div>
    
    <div v-else class="empty-state frosted-glass-sm">
      <el-empty description="暂无消费数据，快来记录第一笔支出吧！">
        <el-button type="primary" @click="$router.push('/detail')">去记账</el-button>
      </el-empty>
    </div>
    
    <div v-if="recentExpenses.length > 0" class="recent-section">
      <h3 class="section-subtitle">📝 最近消费记录</h3>
      
      <div class="recent-table frosted-glass-sm">
        <el-table :data="recentExpenses" stripe>
          <el-table-column prop="日期" label="日期" width="120">
            <template #default="{ row }">
              <span>{{ formatDate(row.日期) }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="类别" label="类别" width="120">
            <template #default="{ row }">
              <el-tag :type="getCategoryTagType(row.类别)" size="small">
                {{ row.类别 }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="金额" label="金额" width="120">
            <template #default="{ row }">
              <span class="amount-text">{{ row.币种 }} {{ row.金额.toFixed(2) }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="支付方式" label="支付方式" width="120" />
          <el-table-column prop="备注" label="备注" show-overflow-tooltip />
        </el-table>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onActivated } from 'vue'
import { useAppStore } from '@/stores'
import BudgetProgress from '@/components/BudgetProgress.vue'
import type { OverviewStats, BudgetProgress as BudgetProgressType, Expense } from '@/types'
import { PASTEL_COLORS } from '@/types'
import { expenseApi } from '@/api'

const store = useAppStore()

const overviewStats = computed<OverviewStats | null>(() => store.overviewStats)
const budgetProgress = computed<BudgetProgressType | null>(() => store.budgetProgress)
const currentLedgerId = computed(() => store.currentLedgerId)

const recentExpenses = ref<Expense[]>([])

const fetchRecentExpenses = async () => {
  try {
    const result = await expenseApi.getExpenses({
      ledgerId: currentLedgerId.value,
      page: 1,
      pageSize: 10
    })
    recentExpenses.value = result.items
  } catch (error) {
    console.error('Failed to fetch recent expenses:', error)
  }
}

const formatDate = (dateStr: string): string => {
  if (!dateStr) return ''
  return dateStr
}

const getCategoryTagType = (category: string): string => {
  const colors = ['', 'success', 'warning', 'danger', 'info']
  const categories = Object.keys(PASTEL_COLORS)
  const index = categories.indexOf(category)
  return colors[index % colors.length]
}

onMounted(() => {
  fetchRecentExpenses()
})

onActivated(() => {
  store.refreshAll()
  fetchRecentExpenses()
})
</script>

<style scoped lang="scss">
@import '@/styles/variables.scss';

.overview-container {
  padding: 1rem;
}

.section-title {
  font-size: 1.5rem;
  font-weight: 700;
  margin-bottom: 1.5rem;
  color: $text-primary;
}

.section-subtitle {
  font-size: 1.1rem;
  font-weight: 600;
  margin-bottom: 1rem;
  color: $text-primary;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin-bottom: 2rem;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1.25rem;
  transition: all 0.3s ease;
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 24px rgba(0, 0, 0, 0.08);
  }
}

.stat-icon {
  font-size: 2rem;
}

.stat-content {
  flex: 1;
}

.stat-label {
  font-size: 0.85rem;
  color: $text-secondary;
  margin-bottom: 0.25rem;
}

.stat-value {
  font-size: 1.25rem;
  font-weight: 700;
  color: $primary-color;
}

.stat-detail {
  font-size: 0.75rem;
  color: $text-light;
  margin-top: 0.25rem;
}

.empty-state {
  padding: 3rem;
  text-align: center;
}

.recent-section {
  margin-top: 2rem;
}

.recent-table {
  overflow: hidden;
  
  :deep(.el-table) {
    background: transparent;
    
    th {
      background: rgba(102, 126, 234, 0.05) !important;
      font-weight: 600;
    }
    
    td {
      background: transparent !important;
    }
  }
}

.amount-text {
  font-weight: 600;
  color: $text-primary;
}
</style>
