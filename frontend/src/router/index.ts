import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    redirect: '/overview'
  },
  {
    path: '/overview',
    name: 'Overview',
    component: () => import('@/views/OverviewView.vue'),
    meta: { title: '消费概览', icon: '📈' }
  },
  {
    path: '/trend',
    name: 'Trend',
    component: () => import('@/views/TrendView.vue'),
    meta: { title: '趋势分析', icon: '📉' }
  },
  {
    path: '/structure',
    name: 'Structure',
    component: () => import('@/views/StructureView.vue'),
    meta: { title: '结构分析', icon: '📊' }
  },
  {
    path: '/calendar',
    name: 'Calendar',
    component: () => import('@/views/CalendarView.vue'),
    meta: { title: '日历视图', icon: '📅' }
  },
  {
    path: '/detail',
    name: 'Detail',
    component: () => import('@/views/DetailView.vue'),
    meta: { title: '明细管理', icon: '📋' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, _from, next) => {
  document.title = to.meta.title ? `${to.meta.title} - 每日消费记录` : '每日消费记录'
  next()
})

export default router
