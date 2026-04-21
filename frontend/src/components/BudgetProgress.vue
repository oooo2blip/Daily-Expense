<template>
  <div class="budget-container frosted-glass">
    <h3 class="budget-title">📊 本月总预算进度</h3>
    
    <div class="progress-bar-wrapper">
      <div 
        class="progress-bar" 
        :style="{ 
          width: `${displayPercentage}%`, 
          background: progressColor 
        }"
      >
        <div class="progress-shimmer"></div>
      </div>
    </div>
    
    <div class="progress-text">
      <div class="progress-item">
        <span class="progress-label">已用:</span>
        <span class="progress-value" :style="{ color: progressColor }">
          ¥{{ budgetProgress?.已消费?.toFixed(2) || '0.00' }}
        </span>
      </div>
      <div class="progress-item">
        <span class="progress-percentage" :style="{ color: progressColor }">
          {{ budgetProgress?.使用率?.toFixed(1) || '0.0' }}%
        </span>
      </div>
      <div class="progress-item">
        <span class="progress-label">预算:</span>
        <span class="progress-value" style="color: $primary-color">
          ¥{{ budgetProgress?.总预算?.toFixed(2) || '0.00' }}
        </span>
      </div>
    </div>
    
    <div v-if="isOverBudget" class="overbudget-warning animate-pulse">
      <div class="warning-title">⚠️ 总预算超支！</div>
      <div class="warning-detail">超支金额: ¥{{ overage.toFixed(2) }}</div>
    </div>
    
    <div v-if="categoryProgress.length > 0" class="category-section">
      <h4 class="category-title">📂 类别预算进度</h4>
      
      <div v-for="cat in categoryProgress" :key="cat.类别" class="category-card" :class="getCategoryCardClass(cat.状态)">
        <div class="category-header">
          <span class="category-name">{{ cat.类别 }}</span>
          <span class="category-amounts">
            已用 ¥{{ cat.已消费.toFixed(2) }} / 预算 ¥{{ cat.预算.toFixed(2) }}
          </span>
        </div>
        <div class="progress-bar-wrapper category-progress">
          <div 
            class="progress-bar" 
            :style="{ 
              width: `${Math.min(cat.使用率, 100)}%`, 
              background: getProgressColor(cat.状态),
              height: '16px'
            }"
          >
            <div class="progress-shimmer"></div>
          </div>
        </div>
        <div class="category-footer">
          <span :style="{ color: getProgressColor(cat.状态), fontWeight: 600 }">
            {{ cat.使用率.toFixed(1) }}%
          </span>
          <span class="text-secondary">
            剩余: ¥{{ cat.剩余.toFixed(2) }}
          </span>
        </div>
      </div>
      
      <div v-if="overbudgetCategories.length > 0" class="overbudget-categories">
        <el-alert type="warning" :closable="false">
          <template #title>⚠️ 以下类别已超支：</template>
          <div v-for="item in overbudgetCategories" :key="item.类别" class="overbudget-item">
            <strong>{{ item.类别 }}</strong>: 
            已用 ¥{{ item.已消费.toFixed(2) }} / 预算 ¥{{ item.预算.toFixed(2) }}，
            超支 ¥{{ item.超支.toFixed(2) }}
          </div>
        </el-alert>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { BudgetProgress, CategoryProgress } from '@/types'
import { PROGRESS_COLORS } from '@/types'

interface Props {
  budgetProgress?: BudgetProgress
}

const props = defineProps<Props>()

const displayPercentage = computed(() => {
  if (!props.budgetProgress) return 0
  return Math.min(props.budgetProgress.使用率, 100)
})

const progressColor = computed(() => {
  if (!props.budgetProgress) return PROGRESS_COLORS['safe']
  return PROGRESS_COLORS[props.budgetProgress.状态] || PROGRESS_COLORS['safe']
})

const isOverBudget = computed(() => {
  return props.budgetProgress?.使用率 > 100
})

const overage = computed(() => {
  if (!props.budgetProgress) return 0
  return props.budgetProgress.已消费 - props.budgetProgress.总预算
})

const categoryProgress = computed<CategoryProgress[]>(() => {
  return props.budgetProgress?.类别进度?.filter(cat => cat.预算 > 0) || []
})

const overbudgetCategories = computed(() => {
  return categoryProgress.value
    .filter(cat => cat.使用率 > 100)
    .map(cat => ({
      类别: cat.类别,
      已消费: cat.已消费,
      预算: cat.预算,
      超支: cat.已消费 - cat.预算
    }))
})

const getProgressColor = (status: string): string => {
  return PROGRESS_COLORS[status as keyof typeof PROGRESS_COLORS] || PROGRESS_COLORS['safe']
}

const getCategoryCardClass = (status: string): string => {
  if (status === 'danger') return 'category-danger'
  if (status === 'warning') return 'category-warning'
  return ''
}
</script>

<style scoped lang="scss">
@import '@/styles/variables.scss';

.budget-container {
  padding: 1.5rem;
  margin-bottom: 1.5rem;
}

.budget-title {
  margin: 0 0 1rem 0;
  color: $text-primary;
  font-size: 1.1rem;
  font-weight: 600;
}

.progress-bar-wrapper {
  background: rgba(0, 0, 0, 0.05);
  border-radius: 15px;
  height: 24px;
  overflow: hidden;
  position: relative;
}

.progress-bar {
  height: 100%;
  border-radius: 15px;
  transition: width 0.5s ease, background 0.3s ease;
  position: relative;
}

.progress-shimmer {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(90deg, transparent 0%, rgba(255,255,255,0.3) 50%, transparent 100%);
  animation: shimmer 2s infinite;
}

@keyframes shimmer {
  0% { transform: translateX(-100%); }
  100% { transform: translateX(100%); }
}

.progress-text {
  font-weight: 600;
  margin-top: 0.75rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.progress-item {
  display: flex;
  gap: 0.25rem;
  align-items: center;
}

.progress-label {
  color: #4a5568;
}

.progress-value {
  font-weight: 700;
}

.progress-percentage {
  font-size: 1.2rem;
  font-weight: 700;
}

.overbudget-warning {
  background: rgba(255, 107, 107, 0.15);
  border: 2px solid $danger-color;
  border-radius: 15px;
  padding: 1rem;
  margin-top: 1rem;
  text-align: center;
}

.warning-title {
  font-size: 1.1rem;
  font-weight: 700;
  color: $danger-color;
}

.warning-detail {
  margin-top: 0.5rem;
  color: $danger-color;
}

.category-section {
  margin-top: 1.5rem;
}

.category-title {
  margin: 0 0 1rem 0;
  color: $text-primary;
  font-size: 1rem;
  font-weight: 600;
}

.category-card {
  background: rgba(255, 255, 255, 0.85);
  backdrop-filter: blur(15px);
  border-radius: 16px;
  padding: 1rem;
  margin-bottom: 0.75rem;
  border: 1px solid rgba(255, 255, 255, 0.5);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.04);
  transition: all 0.3s ease;
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 24px rgba(0, 0, 0, 0.08);
  }
  
  &.category-warning {
    background: rgba(255, 183, 178, 0.2);
    border-left: 4px solid $warning-color;
  }
  
  &.category-danger {
    background: rgba(255, 107, 107, 0.15);
    border-left: 4px solid $danger-color;
  }
}

.category-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
}

.category-name {
  font-weight: 600;
  color: $text-primary;
}

.category-amounts {
  font-size: 0.85rem;
  color: $text-secondary;
}

.category-progress {
  height: 16px !important;
}

.category-footer {
  display: flex;
  justify-content: space-between;
  margin-top: 0.25rem;
  font-size: 0.8rem;
}

.overbudget-categories {
  margin-top: 1rem;
  
  .overbudget-item {
    padding: 0.25rem 0;
    font-size: 0.85rem;
  }
}

.text-secondary {
  color: $text-secondary;
}
</style>
