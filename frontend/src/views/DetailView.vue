<template>
  <div class="detail-container">
    <h2 class="section-title">📋 明细管理</h2>
    
    <div class="filter-section frosted-glass-sm">
      <h3 class="section-subtitle">🔍 筛选条件</h3>
      <el-form :model="filterForm" inline label-position="top">
        <el-form-item label="类别">
          <el-select 
            v-model="filterForm.category" 
            placeholder="选择类别"
            clearable
            style="width: 140px"
          >
            <el-option
              v-for="cat in categories"
              :key="cat"
              :label="cat"
              :value="cat"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="支付方式">
          <el-select 
            v-model="filterForm.paymentMethod" 
            placeholder="选择支付方式"
            clearable
            style="width: 140px"
          >
            <el-option
              v-for="pm in paymentMethods"
              :key="pm"
              :label="pm"
              :value="pm"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="日期范围">
          <el-date-picker
            v-model="filterForm.dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" @click="handleSearch">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="resetFilter">重置</el-button>
        </el-form-item>
      </el-form>
    </div>
    
    <div v-if="filteredAmount > 0" class="summary-section">
      <el-alert type="success" :closable="false">
        <template #title>
          📊 共 {{ totalCount }} 条记录，合计：<strong>¥{{ filteredAmount.toFixed(2) }}</strong>
        </template>
      </el-alert>
    </div>
    
    <div v-else-if="hasSearched" class="empty-state frosted-glass-sm">
      <el-empty description="没有符合条件的记录" />
    </div>
    
    <div class="table-section frosted-glass-sm">
      <el-table 
        :data="expenses" 
        stripe
        v-loading="loading"
      >
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="日期" label="日期" width="120">
          <template #default="{ row }">
            <span>{{ row.日期 }}</span>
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
        <el-table-column prop="支付方式" label="支付方式" width="100" />
        <el-table-column prop="地点" label="地点" width="100" show-overflow-tooltip />
        <el-table-column prop="评分" label="评分" width="100">
          <template #default="{ row }">
            <span>{{ getRatingLabel(row.评分) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="感受" label="感受" width="120" show-overflow-tooltip />
        <el-table-column prop="备注" label="备注" show-overflow-tooltip />
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEdit(row)">
              <el-icon><Edit /></el-icon>
              编辑
            </el-button>
            <el-button type="danger" link @click="handleDelete(row)">
              <el-icon><Delete /></el-icon>
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <div class="pagination-section">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="totalCount"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </div>
    
    <el-dialog
      v-model="editDialogVisible"
      title="编辑消费记录"
      width="600px"
      :close-on-click-modal="false"
    >
      <el-form :model="editForm" label-width="100px">
        <el-form-item label="日期">
          <el-date-picker
            v-model="editForm.日期"
            type="date"
            placeholder="选择日期"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            style="width: 100%"
          />
        </el-form-item>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="类别">
              <el-select 
                v-model="editForm.类别" 
                placeholder="选择类别"
                style="width: 100%"
              >
                <el-option
                  v-for="cat in categories"
                  :key="cat"
                  :label="cat"
                  :value="cat"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="金额">
              <el-input-number
                v-model="editForm.金额"
                :min="0.01"
                :step="0.01"
                :precision="2"
                placeholder="金额"
                style="width: 100%"
                controls-position="right"
              />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="币种">
              <el-select 
                v-model="editForm.币种" 
                placeholder="选择币种"
                style="width: 100%"
              >
                <el-option
                  v-for="curr in currencies"
                  :key="curr"
                  :label="curr"
                  :value="curr"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="支付方式">
              <el-select 
                v-model="editForm.支付方式" 
                placeholder="选择支付方式"
                style="width: 100%"
              >
                <el-option
                  v-for="pm in paymentMethods"
                  :key="pm"
                  :label="pm"
                  :value="pm"
                />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-form-item label="消费地点">
          <el-input
            v-model="editForm.地点"
            placeholder="消费地点（可选）"
          />
        </el-form-item>
        
        <el-form-item label="消费评分">
          <el-select 
            v-model="editForm.评分" 
            placeholder="选择评分"
            style="width: 150px"
          >
            <el-option
              v-for="r in ratingOptions"
              :key="r"
              :label="getRatingLabel(r)"
              :value="r"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="消费感受">
          <el-input
            v-model="editForm.感受"
            type="textarea"
            :rows="2"
            placeholder="消费感受（可选）"
          />
        </el-form-item>
        
        <el-form-item label="备注">
          <el-input
            v-model="editForm.备注"
            placeholder="备注（可选）"
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSaveEdit">
          保存
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onActivated } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Edit, Delete } from '@element-plus/icons-vue'
import { useAppStore } from '@/stores'
import { expenseApi } from '@/api'
import type { Expense, UpdateExpenseRequest } from '@/types'
import { PASTEL_COLORS, RATING_LABELS } from '@/types'

const store = useAppStore()

const currentLedgerId = computed(() => store.currentLedgerId)
const appConfig = computed(() => store.appConfig)

const categories = computed(() => appConfig.value?.default_categories || [])
const paymentMethods = computed(() => appConfig.value?.default_payment_methods || [])
const currencies = computed(() => appConfig.value?.default_currencies || [])
const ratingOptions = computed(() => appConfig.value?.rating_options || [1, 2, 3, 4, 5])

const expenses = ref<Expense[]>([])
const loading = ref(false)
const hasSearched = ref(false)
const submitting = ref(false)

const currentPage = ref(1)
const pageSize = ref(20)
const totalCount = ref(0)
const filteredAmount = ref(0)

const filterForm = ref({
  category: '',
  paymentMethod: '',
  dateRange: [] as string[]
})

const editDialogVisible = ref(false)
const editingExpenseId = ref<number | null>(null)
const editForm = ref<Partial<Expense>>({})

const fetchExpenses = async () => {
  loading.value = true
  try {
    const params: any = {
      ledgerId: currentLedgerId.value,
      page: currentPage.value,
      pageSize: pageSize.value
    }
    
    if (filterForm.value.category) {
      params.category = filterForm.value.category
    }
    if (filterForm.value.paymentMethod) {
      params.paymentMethod = filterForm.value.paymentMethod
    }
    if (filterForm.value.dateRange?.length === 2) {
      params.startDate = filterForm.value.dateRange[0]
      params.endDate = filterForm.value.dateRange[1]
    }
    
    const result = await expenseApi.getExpenses(params)
    expenses.value = result.items
    totalCount.value = result.total
    
    filteredAmount.value = expenses.value.reduce((sum, item) => sum + item.金额, 0)
  } catch (error) {
    console.error('Failed to fetch expenses:', error)
    ElMessage.error('获取消费记录失败')
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  hasSearched.value = true
  currentPage.value = 1
  fetchExpenses()
}

const resetFilter = () => {
  filterForm.value = {
    category: '',
    paymentMethod: '',
    dateRange: []
  }
  hasSearched.value = false
  currentPage.value = 1
  fetchExpenses()
}

const handleSizeChange = (size: number) => {
  pageSize.value = size
  fetchExpenses()
}

const handleCurrentChange = (page: number) => {
  currentPage.value = page
  fetchExpenses()
}

const handleEdit = (row: Expense) => {
  editingExpenseId.value = row.id
  editForm.value = { ...row }
  editDialogVisible.value = true
}

const handleDelete = async (row: Expense) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除这笔消费记录吗？\n${row.类别}: ${row.币种} ${row.金额.toFixed(2)}`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await expenseApi.deleteExpense(row.id, currentLedgerId.value)
    ElMessage.success('记录已删除')
    fetchExpenses()
    store.refreshAll()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to delete expense:', error)
      ElMessage.error('删除失败')
    }
  }
}

const handleSaveEdit = async () => {
  if (!editingExpenseId.value) return
  
  if (!editForm.value.金额 || editForm.value.金额 <= 0) {
    ElMessage.warning('请输入有效的金额')
    return
  }

  try {
    submitting.value = true
    
    const updates: UpdateExpenseRequest = {
      日期: editForm.value.日期,
      类别: editForm.value.类别,
      金额: editForm.value.金额,
      币种: editForm.value.币种,
      支付方式: editForm.value.支付方式,
      地点: editForm.value.地点,
      评分: editForm.value.评分,
      感受: editForm.value.感受,
      备注: editForm.value.备注
    }
    
    await expenseApi.updateExpense(editingExpenseId.value, updates, currentLedgerId.value)
    
    ElMessage.success('记录已更新')
    editDialogVisible.value = false
    fetchExpenses()
    store.refreshAll()
  } catch (error) {
    console.error('Failed to update expense:', error)
    ElMessage.error('更新失败')
  } finally {
    submitting.value = false
  }
}

const getCategoryTagType = (category: string): string => {
  const colors = ['', 'success', 'warning', 'danger', 'info']
  const cats = Object.keys(PASTEL_COLORS)
  const index = cats.indexOf(category)
  return colors[index % colors.length]
}

const getRatingLabel = (rating: number): string => {
  return RATING_LABELS[rating] || RATING_LABELS[3]
}

onMounted(() => {
  fetchExpenses()
})

onActivated(() => {
  fetchExpenses()
})
</script>

<style scoped lang="scss">
@import '@/styles/variables.scss';

.detail-container {
  padding: 1rem;
}

.section-title {
  font-size: 1.5rem;
  font-weight: 700;
  margin-bottom: 1.5rem;
  color: $text-primary;
}

.section-subtitle {
  font-size: 1rem;
  font-weight: 600;
  margin-bottom: 1rem;
  color: $text-primary;
}

.filter-section {
  padding: 1.25rem;
  margin-bottom: 1.5rem;
}

.summary-section {
  margin-bottom: 1.5rem;
}

.empty-state {
  padding: 2rem;
  text-align: center;
  margin-bottom: 1.5rem;
}

.table-section {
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

.pagination-section {
  margin-top: 1.5rem;
  display: flex;
  justify-content: flex-end;
}

.amount-text {
  font-weight: 600;
  color: $text-primary;
}
</style>
