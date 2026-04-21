<template>
  <div class="navbar-container">
    <div class="navbar-header">
      <div class="navbar-brand">
        <h1 class="navbar-title">💰 每日消费</h1>
        <span class="navbar-date">{{ todayDate }}</span>
      </div>
      
      <div class="navbar-stats" v-if="overviewStats">
        <div class="stat-item">
          <span class="stat-label">今日</span>
          <span class="stat-value">¥{{ overviewStats.今日消费.toFixed(0) }}</span>
        </div>
        <div class="stat-item">
          <span class="stat-label">本月</span>
          <span class="stat-value">¥{{ overviewStats.本月消费.toFixed(0) }}</span>
        </div>
        <div class="stat-item">
          <span class="stat-label">预算</span>
          <span class="stat-value">¥{{ overviewStats.总预算.toFixed(0) }}</span>
        </div>
        <div class="stat-item">
          <span class="stat-label">剩余</span>
          <span 
            class="stat-value" 
            :class="{ 'text-warning': overviewStats.剩余预算 <= 0 }"
          >
            ¥{{ overviewStats.剩余预算.toFixed(0) }}
          </span>
        </div>
      </div>
      
      <el-button 
        type="primary" 
        text 
        class="settings-btn"
        @click="toggleSettings"
      >
        <el-icon><Setting /></el-icon>
        设置
      </el-button>
    </div>
    
    <div class="navbar-form" v-if="appConfig">
      <el-form :model="expenseForm" inline label-position="top">
        <el-form-item label="日期">
          <el-date-picker
            v-model="expenseForm.日期"
            type="date"
            placeholder="选择日期"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            class="form-date"
          />
        </el-form-item>
        
        <el-form-item label="类别">
          <el-select 
            v-model="expenseForm.类别" 
            placeholder="选择类别"
            class="form-select"
          >
            <el-option
              v-for="cat in appConfig.default_categories"
              :key="cat"
              :label="cat"
              :value="cat"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="金额">
          <el-input-number
            v-model="expenseForm.金额"
            :min="0.01"
            :step="0.01"
            :precision="2"
            placeholder="金额"
            class="form-amount"
            controls-position="right"
          />
        </el-form-item>
        
        <el-form-item label="币种">
          <el-select 
            v-model="expenseForm.币种" 
            placeholder="币种"
            class="form-currency"
          >
            <el-option
              v-for="curr in appConfig.default_currencies"
              :key="curr"
              :label="curr"
              :value="curr"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="支付方式">
          <el-select 
            v-model="expenseForm.支付方式" 
            placeholder="支付方式"
            class="form-payment"
          >
            <el-option
              v-for="pm in appConfig.default_payment_methods"
              :key="pm"
              :label="pm"
              :value="pm"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item>
          <el-button 
            type="primary" 
            text 
            class="toggle-btn"
            @click="showMore = !showMore"
          >
            <el-icon v-if="!showMore"><Plus /></el-icon>
            <el-icon v-else><Minus /></el-icon>
            {{ showMore ? '收起' : '更多' }}
          </el-button>
        </el-form-item>
        
        <el-form-item>
          <el-button 
            type="success" 
            class="save-btn"
            :loading="submitting"
            @click="handleSubmit"
          >
            <el-icon><Check /></el-icon>
            保存
          </el-button>
        </el-form-item>
      </el-form>
      
      <el-form 
        :model="expenseForm" 
        inline 
        v-if="showMore && appConfig"
        class="more-options"
        label-position="top"
      >
        <el-form-item label="消费地点">
          <el-input
            v-model="expenseForm.地点"
            placeholder="消费地点（可选）"
            class="form-location"
          />
        </el-form-item>
        
        <el-form-item label="消费评分">
          <el-select 
            v-model="expenseForm.评分" 
            placeholder="评分"
            class="form-rating"
          >
            <el-option
              v-for="r in appConfig.rating_options"
              :key="r"
              :label="getRatingLabel(r)"
              :value="r"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="消费感受">
          <el-input
            v-model="expenseForm.感受"
            placeholder="消费感受（可选）"
            class="form-feeling"
          />
        </el-form-item>
        
        <el-form-item label="备注">
          <el-input
            v-model="expenseForm.备注"
            placeholder="备注（可选）"
            class="form-note"
          />
        </el-form-item>
      </el-form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Setting, Plus, Minus, Check } from '@element-plus/icons-vue'
import { useAppStore } from '@/stores'
import { expenseApi } from '@/api'
import type { CreateExpenseRequest, OverviewStats, AppConfig } from '@/types'
import { RATING_LABELS } from '@/types'

const store = useAppStore()

const overviewStats = computed<OverviewStats | null>(() => store.overviewStats)
const appConfig = computed<AppConfig | null>(() => store.appConfig)
const currentLedgerId = computed(() => store.currentLedgerId)

const todayDate = computed(() => {
  const today = new Date()
  return `${today.getFullYear()}年${today.getMonth() + 1}月${today.getDate()}日`
})

const showMore = ref(false)
const submitting = ref(false)

const expenseForm = ref<CreateExpenseRequest>({
  日期: new Date().toISOString().split('T')[0],
  类别: '餐饮美食',
  金额: 0,
  币种: 'CNY',
  支付方式: '微信支付',
  地点: '',
  评分: 3,
  感受: '',
  备注: ''
})

const toggleSettings = () => {
  store.fetchBudgetProgress()
}

const getRatingLabel = (rating: number): string => {
  return RATING_LABELS[rating] || RATING_LABELS[3]
}

const handleSubmit = async () => {
  if (!expenseForm.value.金额 || expenseForm.value.金额 <= 0) {
    ElMessage.warning('请输入有效的金额')
    return
  }

  try {
    submitting.value = true
    await expenseApi.createExpense(expenseForm.value, currentLedgerId.value)
    ElMessage.success(`✅ ${expenseForm.value.类别}: ${expenseForm.value.币种} ${expenseForm.value.金额.toFixed(2)}`)
    
    expenseForm.value = {
      日期: new Date().toISOString().split('T')[0],
      类别: '餐饮美食',
      金额: 0,
      币种: 'CNY',
      支付方式: '微信支付',
      地点: '',
      评分: 3,
      感受: '',
      备注: ''
    }
    
    await store.refreshAll()
  } catch (error) {
    console.error('Failed to create expense:', error)
    ElMessage.error('保存失败')
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  if (appConfig.value?.default_categories?.length) {
    expenseForm.value.类别 = appConfig.value.default_categories[0]
  }
  if (appConfig.value?.default_currency) {
    expenseForm.value.币种 = appConfig.value.default_currency
  }
  if (appConfig.value?.default_payment_methods?.length) {
    expenseForm.value.支付方式 = appConfig.value.default_payment_methods[0]
  }
})
</script>

<style scoped lang="scss">
@import '@/styles/variables.scss';

.navbar-container {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 9999;
  background: linear-gradient(135deg, $primary-color 0%, $secondary-color 100%);
  padding: 0.75rem 2rem;
  border-radius: 0 0 20px 20px;
  box-shadow: 0 6px 24px rgba(102, 126, 234, 0.4);
}

.navbar-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 0.6rem;
}

.navbar-brand {
  display: flex;
  flex-direction: column;
}

.navbar-title {
  color: white;
  font-size: 1.25rem;
  font-weight: 700;
  margin: 0;
}

.navbar-date {
  color: rgba(255, 255, 255, 0.7);
  font-size: 0.75rem;
  margin-top: 0.2rem;
}

.navbar-stats {
  display: flex;
  gap: 0.5rem;
  align-items: center;
}

.stat-item {
  background: rgba(255, 255, 255, 0.15);
  padding: 0.35rem 0.75rem;
  border-radius: 10px;
  text-align: center;
  min-width: 65px;
}

.stat-label {
  color: rgba(255, 255, 255, 0.75);
  font-size: 0.6rem;
  margin-bottom: 0.1rem;
  display: block;
}

.stat-value {
  color: white;
  font-size: 0.85rem;
  font-weight: 700;
  display: block;
  
  &.text-warning {
    color: #FFB7B2;
  }
}

.settings-btn {
  background: rgba(255, 255, 255, 0.18);
  color: white;
  border-radius: 8px;
  padding: 0.45rem 0.9rem;
  font-weight: 500;
  font-size: 0.8rem;
  border: 1px solid rgba(255, 255, 255, 0.25);
  transition: all 0.25s ease;
  
  &:hover {
    background: rgba(255, 255, 255, 0.28);
    transform: translateY(-1px);
  }
}

.navbar-form {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  padding: 0.6rem 0.75rem;
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  align-items: flex-end;
}

:deep(.el-form-item) {
  margin-bottom: 0;
  
  .el-form-item__label {
    color: rgba(255, 255, 255, 0.8);
    font-size: 0.6rem;
    font-weight: 500;
    line-height: 1.5;
  }
}

:deep(.el-input__wrapper),
:deep(.el-textarea__inner),
:deep(.el-select__wrapper),
:deep(.el-date-editor .el-input__wrapper),
:deep(.el-input-number) {
  background: #FFFFFF;
  border-radius: 8px;
  padding: 0.45rem 0.7rem;
  font-size: 0.82rem;
  border: 1px solid #E2E8F0;
  color: #1A202C;
  height: 38px;
  min-width: 80px;
  outline: none;
  transition: all 0.2s ease;
  box-shadow: none;
}

:deep(.el-input-number) {
  padding: 0;
  
  .el-input-number__decrease,
  .el-input-number__increase {
    background: #F7FAFC;
    border: 1px solid #E2E8F0;
    color: #4A5568;
    border-radius: 6px;
    width: 28px;
    height: 28px;
    margin: 4px;
  }
  
  .el-input__wrapper {
    border: none;
    box-shadow: none;
    padding: 0 10px;
  }
}

:deep(.el-input__wrapper.is-focus),
:deep(.el-textarea__inner:focus),
:deep(.el-select__wrapper.is-focused),
:deep(.el-date-editor.is-focus .el-input__wrapper) {
  border-color: $primary-color;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.15);
}

:deep(.el-input__inner::placeholder),
:deep(.el-textarea__inner::placeholder) {
  color: #A0AEC0;
}

.form-date :deep(.el-input__wrapper) {
  width: 120px;
}

.form-select :deep(.el-select__wrapper) {
  width: 110px;
}

.form-amount :deep(.el-input-number) {
  width: 100px;
}

.form-currency :deep(.el-select__wrapper) {
  width: 70px;
}

.form-payment :deep(.el-select__wrapper) {
  width: 90px;
}

.toggle-btn {
  background: rgba(255, 255, 255, 0.18);
  color: white;
  border: 1px solid rgba(255, 255, 255, 0.25);
  border-radius: 8px;
  padding: 0.5rem 1rem;
  font-weight: 600;
  font-size: 0.8rem;
  height: 38px;
  transition: all 0.25s ease;
  
  &:hover {
    background: rgba(255, 255, 255, 0.28);
    transform: translateY(-1px);
  }
}

.save-btn {
  background: linear-gradient(135deg, #10B981 0%, #059669 100%);
  color: white;
  border-radius: 8px;
  padding: 0.5rem 1rem;
  font-weight: 600;
  font-size: 0.8rem;
  border: none;
  transition: all 0.25s ease;
  box-shadow: 0 3px 10px rgba(16, 185, 129, 0.35);
  height: 38px;
  
  &:hover {
    transform: translateY(-1px);
    box-shadow: 0 5px 14px rgba(16, 185, 129, 0.45);
    background: linear-gradient(135deg, #059669 0%, #047857 100%);
  }
}

.more-options {
  width: 100%;
  margin-top: 0.5rem;
  padding-top: 0.5rem;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.form-location :deep(.el-input__wrapper) {
  width: 150px;
}

.form-rating :deep(.el-select__wrapper) {
  width: 120px;
}

.form-feeling :deep(.el-input__wrapper),
.form-note :deep(.el-input__wrapper) {
  width: 180px;
}
</style>
