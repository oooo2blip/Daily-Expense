<template>
  <div class="structure-container">
    <h2 class="section-title">📊 结构分析</h2>
    
    <div v-if="noData" class="empty-state frosted-glass-sm">
      <el-empty description="暂无消费数据，无法进行结构分析" />
    </div>
    
    <div v-else class="charts-grid">
      <div class="chart-card frosted-glass-sm">
        <h3 class="chart-title">📦 类别分布</h3>
        
        <div class="pie-chart" ref="pieChartRef"></div>
        
        <div class="category-list">
          <h4 class="list-title">类别消费排名</h4>
          <div 
            v-for="(item, index) in categoryStats" 
            :key="item.类别" 
            class="category-item"
          >
            <span class="rank-badge">{{ index + 1 }}</span>
            <span class="category-name">{{ item.类别 }}</span>
            <span class="category-amount">¥{{ item.总金额.toFixed(2) }}</span>
            <span class="category-count">{{ item.消费次数 }} 次</span>
          </div>
        </div>
      </div>
      
      <div class="chart-card frosted-glass-sm">
        <h3 class="chart-title">💳 支付方式分布</h3>
        
        <div class="bar-chart" ref="barChartRef"></div>
        
        <div class="payment-list">
          <h4 class="list-title">支付方式详情</h4>
          <div 
            v-for="(item, index) in paymentStats" 
            :key="item.支付方式" 
            class="payment-item"
          >
            <span class="rank-badge">{{ index + 1 }}</span>
            <span class="payment-name">{{ item.支付方式 }}</span>
            <span class="payment-amount">¥{{ item.总金额.toFixed(2) }}</span>
            <span class="payment-count">{{ item.消费次数 }} 次</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onActivated, nextTick, watch } from 'vue'
import { useAppStore } from '@/stores'
import { ledgerApi } from '@/api'
import type { CategoryStats, PaymentStats } from '@/types'
import { PASTEL_COLORS } from '@/types'
import * as echarts from 'echarts'

const store = useAppStore()

const currentLedgerId = computed(() => store.currentLedgerId)

const categoryStats = ref<CategoryStats[]>([])
const paymentStats = ref<PaymentStats[]>([])

const pieChartRef = ref<HTMLElement>()
const barChartRef = ref<HTMLElement>()

let pieChartInstance: echarts.ECharts | null = null
let barChartInstance: echarts.ECharts | null = null

const noData = computed(() => {
  return categoryStats.value.length === 0 && paymentStats.value.length === 0
})

const fetchStats = async () => {
  try {
    const stats = await ledgerApi.getLedgerStats(currentLedgerId.value)
    if (stats) {
      categoryStats.value = stats.categories
      paymentStats.value = stats.payments
    }
  } catch (error) {
    console.error('Failed to fetch stats:', error)
  }
}

const getColorForCategory = (category: string): string => {
  return PASTEL_COLORS[category] || '#f0e6d3'
}

const initPieChart = () => {
  if (!pieChartRef.value) return
  
  pieChartInstance = echarts.init(pieChartRef.value)
  updatePieChart()
}

const initBarChart = () => {
  if (!barChartRef.value) return
  
  barChartInstance = echarts.init(barChartRef.value)
  updateBarChart()
}

const updatePieChart = () => {
  if (!pieChartInstance) return

  const data = categoryStats.value.map(item => ({
    name: item.类别,
    value: item.总金额,
    itemStyle: {
      color: getColorForCategory(item.类别)
    }
  }))

  const option: echarts.EChartsOption = {
    tooltip: {
      trigger: 'item',
      formatter: '{b}: <br/>¥{c} ({d}%)'
    },
    legend: {
      orient: 'horizontal',
      bottom: 0,
      type: 'scroll'
    },
    series: [
      {
        type: 'pie',
        radius: ['40%', '70%'],
        center: ['50%', '40%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: true,
          formatter: '{b}\n¥{c}',
          fontSize: 12
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 14,
            fontWeight: 'bold'
          }
        },
        labelLine: {
          show: true
        },
        data: data
      }
    ]
  }

  pieChartInstance.setOption(option)
}

const updateBarChart = () => {
  if (!barChartInstance) return

  const names = paymentStats.value.map(item => item.支付方式)
  const amounts = paymentStats.value.map(item => item.总金额)
  const counts = paymentStats.value.map(item => item.消费次数)

  const colors = ['#667eea', '#764ba2', '#10b981', '#ffb7b2', '#ff6b6b', '#ffdac1']

  const option: echarts.EChartsOption = {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      },
      formatter: (params: any) => {
        const item = params[0]
        return `
          <div style="font-weight: 600; margin-bottom: 4px;">${item.name}</div>
          <div>消费金额: <span style="color: #667eea; font-weight: 600;">¥${item.value.toFixed(2)}</span></div>
        `
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '15%',
      top: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: names,
      axisLabel: {
        interval: 0,
        rotate: 30
      }
    },
    yAxis: {
      type: 'value',
      axisLabel: {
        formatter: '¥{value}'
      }
    },
    series: [
      {
        type: 'bar',
        data: amounts.map((amount, index) => ({
          value: amount,
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: colors[index % colors.length] },
              { offset: 1, color: colors[(index + 1) % colors.length] }
            ]),
            borderRadius: [8, 8, 0, 0]
          }
        })),
        barWidth: '50%',
        label: {
          show: true,
          position: 'top',
          formatter: '¥{c}',
          fontWeight: 600,
          fontSize: 11
        }
      }
    ]
  }

  barChartInstance.setOption(option)
}

const handleResize = () => {
  pieChartInstance?.resize()
  barChartInstance?.resize()
}

onMounted(() => {
  fetchStats()
  nextTick(() => {
    initPieChart()
    initBarChart()
    window.addEventListener('resize', handleResize)
  })
})

onActivated(() => {
  fetchStats()
})

watch([categoryStats, paymentStats], () => {
  nextTick(() => {
    updatePieChart()
    updateBarChart()
  })
})
</script>

<style scoped lang="scss">
@import '@/styles/variables.scss';

.structure-container {
  padding: 1rem;
}

.section-title {
  font-size: 1.5rem;
  font-weight: 700;
  margin-bottom: 1.5rem;
  color: $text-primary;
}

.empty-state {
  padding: 3rem;
  text-align: center;
}

.charts-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 1.5rem;
}

.chart-card {
  padding: 1.5rem;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.chart-title {
  font-size: 1.1rem;
  font-weight: 600;
  margin: 0;
  color: $text-primary;
}

.pie-chart {
  height: 300px;
  width: 100%;
}

.bar-chart {
  height: 300px;
  width: 100%;
}

.category-list,
.payment-list {
  margin-top: 0.5rem;
}

.list-title {
  font-size: 0.9rem;
  font-weight: 600;
  color: $text-secondary;
  margin-bottom: 0.75rem;
  padding-bottom: 0.5rem;
  border-bottom: 1px solid rgba(0, 0, 0, 0.05);
}

.category-item,
.payment-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.5rem 0;
  border-bottom: 1px solid rgba(0, 0, 0, 0.03);
  
  &:last-child {
    border-bottom: none;
  }
}

.rank-badge {
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, $primary-color 0%, $secondary-color 100%);
  color: white;
  border-radius: 50%;
  font-size: 0.75rem;
  font-weight: 600;
  flex-shrink: 0;
}

.category-name,
.payment-name {
  flex: 1;
  font-weight: 500;
  color: $text-primary;
}

.category-amount,
.payment-amount {
  font-weight: 600;
  color: $primary-color;
  min-width: 80px;
  text-align: right;
}

.category-count,
.payment-count {
  font-size: 0.75rem;
  color: $text-light;
  min-width: 50px;
  text-align: right;
}
</style>
