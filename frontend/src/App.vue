<template>
  <div class="app-container" v-loading="appStore.loading">
    <Navbar />
    
    <div class="main-layout">
      <aside class="sidebar">
        <Sidebar />
      </aside>
      
      <main class="main-content">
        <div class="tabs-container frosted-glass-sm">
          <el-tabs v-model="activeTab" @tab-change="handleTabChange">
            <el-tab-pane
              v-for="route in tabRoutes"
              :key="route.path"
              :label="`${route.meta?.icon} ${route.meta?.title}`"
              :name="route.name"
            />
          </el-tabs>
        </div>
        
        <div class="content-area">
          <router-view />
        </div>
      </main>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAppStore } from './stores'
import Navbar from './components/Navbar.vue'
import Sidebar from './components/Sidebar.vue'
import type { RouteRecordRaw } from 'vue-router'

const appStore = useAppStore()
const route = useRoute()
const router = useRouter()

const tabRoutes = computed<RouteRecordRaw[]>(() => {
  return router.options.routes.filter(r => r.meta?.title && r.path !== '/')
})

const activeTab = computed({
  get: () => route.name,
  set: (name) => {
    router.push({ name })
  }
})

const handleTabChange = (tabName: string | number) => {
  const targetRoute = tabRoutes.value.find(r => r.name === tabName)
  if (targetRoute) {
    router.push({ name: targetRoute.name as string })
  }
}

onMounted(async () => {
  await appStore.initApp()
  await appStore.fetchOverviewStats()
  await appStore.fetchBudgetProgress()
})
</script>

<style scoped lang="scss">
@import '@/styles/variables.scss';

.app-container {
  min-height: 100vh;
  background: linear-gradient(135deg, $bg-primary 0%, $bg-secondary 100%);
}

.main-layout {
  display: flex;
  padding: 1rem;
  padding-top: 180px;
  gap: 1.5rem;
}

.sidebar {
  flex-shrink: 0;
  width: 280px;
}

.main-content {
  flex: 1;
  min-width: 0;
}

.tabs-container {
  margin-bottom: 1.5rem;
  
  :deep(.el-tabs__header) {
    margin-bottom: 0;
  }
  
  :deep(.el-tabs__nav-wrap) {
    background: rgba(255, 255, 255, 0.8);
    backdrop-filter: blur(10px);
    border-radius: 16px;
    padding: 0.5rem;
    margin: 0;
    border-bottom: none;
  }
  
  :deep(.el-tabs__nav-scroll) {
    padding: 0;
  }
  
  :deep(.el-tabs__item) {
    border-radius: 12px;
    padding: 0.75rem 1.5rem;
    font-weight: 600;
    color: $text-secondary;
    height: auto;
    line-height: 1.5;
    transition: all 0.3s ease;
    border: none !important;
    margin-right: 0.5rem;
    
    &:hover {
      color: $primary-color;
    }
    
    &.is-active {
      background: linear-gradient(135deg, $primary-color 0%, $secondary-color 100%);
      color: white !important;
      box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
    }
  }
  
  :deep(.el-tabs__active-bar) {
    display: none;
  }
}

.content-area {
  min-height: 500px;
}
</style>
