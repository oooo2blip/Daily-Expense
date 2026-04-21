<template>
  <div class="sidebar-container frosted-glass-sm">
    <div class="sidebar-header">
      <h3 class="sidebar-title">💰 账本管理</h3>
      <el-divider />
    </div>
    
    <div class="sidebar-section">
      <h4 class="section-title">📚 选择账本</h4>
      
      <el-radio-group v-model="selectedLedgerId" @change="handleLedgerChange">
        <el-radio
          v-for="ledger in ledgers"
          :key="ledger.id"
          :label="ledger.id"
          class="ledger-radio"
        >
          <span class="ledger-name" :class="{ 'ledger-default': ledger.is_default }">
            {{ ledger.name }}
            <el-tag v-if="ledger.is_default" type="primary" size="small" effect="plain">默认</el-tag>
          </span>
        </el-radio>
      </el-radio-group>
      
      <el-divider />
    </div>
    
    <div class="sidebar-section">
      <h4 class="section-title">📝 新建账本</h4>
      
      <el-form :model="newLedgerForm" @submit.prevent="handleCreateLedger">
        <el-form-item>
          <el-input
            v-model="newLedgerForm.name"
            placeholder="输入账本名称"
            clearable
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="creating" @click="handleCreateLedger" block>
            <el-icon><Plus /></el-icon>
            创建账本
          </el-button>
        </el-form-item>
      </el-form>
      
      <el-divider />
    </div>
    
    <div class="sidebar-section" v-if="deletableLedgers.length > 0">
      <h4 class="section-title">🗑️ 删除账本</h4>
      
      <el-form>
        <el-form-item label="选择账本">
          <el-select
            v-model="ledgerToDelete"
            placeholder="选择要删除的账本"
            style="width: 100%"
          >
            <el-option
              v-for="ledger in deletableLedgers"
              :key="ledger.id"
              :label="`${ledger.name} (${ledger.id})`"
              :value="ledger.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item>
          <el-checkbox v-model="confirmDelete">
            我确认要删除此账本及其所有数据
          </el-checkbox>
        </el-form-item>
        
        <el-form-item>
          <el-button 
            type="danger" 
            :disabled="!confirmDelete || !ledgerToDelete"
            :loading="deleting"
            @click="handleDeleteLedger"
            block
          >
            <el-icon><Delete /></el-icon>
            删除账本
          </el-button>
        </el-form-item>
      </el-form>
      
      <el-divider />
    </div>
    
    <div class="sidebar-footer">
      <span class="copyright">© 2026 每日消费记录</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Delete } from '@element-plus/icons-vue'
import { useAppStore } from '@/stores'
import type { Ledger } from '@/types'

const store = useAppStore()

const ledgers = computed<Ledger[]>(() => store.ledgers)
const currentLedgerId = computed(() => store.currentLedgerId)

const selectedLedgerId = ref('default')
const creating = ref(false)
const deleting = ref(false)
const ledgerToDelete = ref('')
const confirmDelete = ref(false)

const newLedgerForm = ref({
  name: ''
})

const deletableLedgers = computed(() => {
  return ledgers.value.filter(l => !l.is_default)
})

const handleLedgerChange = async (ledgerId: string) => {
  const ledger = ledgers.value.find(l => l.id === ledgerId)
  if (ledger) {
    await store.switchLedger(ledger)
    ElMessage.success(`已切换到账本: ${ledger.name}`)
  }
}

const handleCreateLedger = async () => {
  if (!newLedgerForm.value.name.trim()) {
    ElMessage.warning('请输入账本名称')
    return
  }

  try {
    creating.value = true
    const newLedger = await store.createLedger(newLedgerForm.value.name.trim())
    ElMessage.success(`账本 "${newLedger.name}" 创建成功`)
    newLedgerForm.value.name = ''
  } catch (error) {
    console.error('Failed to create ledger:', error)
    ElMessage.error('创建账本失败')
  } finally {
    creating.value = false
  }
}

const handleDeleteLedger = async () => {
  if (!ledgerToDelete.value || !confirmDelete.value) {
    return
  }

  try {
    await ElMessageBox.confirm(
      '此操作将永久删除该账本及其所有数据，确定要继续吗？',
      '警告',
      {
        confirmButtonText: '确定删除',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    deleting.value = true
    await store.deleteLedger(ledgerToDelete.value)
    ElMessage.success('账本已删除')
    ledgerToDelete.value = ''
    confirmDelete.value = false
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to delete ledger:', error)
      ElMessage.error('删除账本失败')
    }
  } finally {
    deleting.value = false
  }
}

onMounted(() => {
  selectedLedgerId.value = currentLedgerId.value
})
</script>

<style scoped lang="scss">
@import '@/styles/variables.scss';

.sidebar-container {
  width: 280px;
  padding: 1.5rem;
  height: fit-content;
}

.sidebar-header {
  .sidebar-title {
    margin: 0;
    color: $primary-color;
    font-weight: 700;
  }
}

.sidebar-section {
  margin-bottom: 1rem;
}

.section-title {
  font-size: 0.9rem;
  font-weight: 600;
  color: $text-secondary;
  margin-bottom: 0.75rem;
}

.ledger-radio {
  display: flex;
  align-items: center;
  margin-bottom: 0.5rem;
  padding: 0.5rem;
  border-radius: 8px;
  transition: background 0.2s ease;
  
  &:hover {
    background: rgba(102, 126, 234, 0.05);
  }
}

.ledger-name {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  color: $text-primary;
  
  &.ledger-default {
    font-weight: 600;
  }
}

.sidebar-footer {
  text-align: center;
  padding-top: 1rem;
  
  .copyright {
    font-size: 0.75rem;
    color: $text-light;
  }
}
</style>
