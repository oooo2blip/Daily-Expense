<template>
  <div class="trend-container">
    <h2 class="section-title">📉 趋势分析</h2>
    
    <div v-if="noData" class="empty-state frosted-glass-sm">
      <el-empty description="暂无消费数据，无法进行趋势分析" />
    </div>
    
    <div v-else class="chart-section">
      <div class="chart-controls">
        <el-radio-group v-model="timeGranularity" @change="handleGranularityChange">
          <el-radio-button value="day">按日</el-radio-button>
          <el-radio-button value="week">按周</el-radio-button>
          <el-radio-button value="month">按月</el-radio-button>
        </el-radio-group>
      </div>
      
      <div class="chart-container frosted-glass-sm" ref="chartRef"></div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onActivated, watch, nextTick } from 'vue'
import { useAppStore } from '@/stores'
import { expenseApi } from '@/api'
import * as echarts from 'echarts'
import type { DailyStats, MonthlyStats } from '@/types'

const store = useAppStore()

const currentLedgerId = computed(() => store.currentLedgerId)

const timeGranularity = ref<'day' | 'week' | 'month'>('day')
const dailyStats = ref<DailyStats[]>([])
const monthlyStats = ref<MonthlyStats[]>([])
const chartRef = ref<HTMLElement>()
let chartInstance: echarts.ECharts | null = null

const noData = computed(() => {
  if (timeGranularity.value === 'month') {
    return monthlyStats.value.length === 0
  }
  return dailyStats.value.length === 0
})

const fetchDailyStats = async () => {
  try {
    dailyStats.value = await expenseApi.getDailyStats({
      ledgerId: currentLedgerId.value
    })
  } catch (error) {
    console.error('Failed to fetch daily stats:', error)
  }
}

const fetchMonthlyStats = async () => {
  try {
    monthlyStats.value = await expenseApi.getMonthlyStats(currentLedgerId.value)
  } catch (error) {
    console.error('Failed to fetch monthly stats:', error)
  }
}

const initChart = () => {
  if (chartRef.value) {
    chartInstance = echarts.init(chartRef.value)
    updateChart()
  }
}

const updateChart = () => {
  if (!chartInstance) return

  let option: echarts.EChartsOption

  if (timeGranularity.value === 'day') {
    const dates = dailyStats.value.map(item => item.日期)
    const amounts = dailyStats.value.map(item => item.消费金额)
    const counts = dailyStats.value.map(item => item.消费笔数)

    option = {
      title: {
        text: '每日消费趋势',
        left: 'center',
        textStyle: {
          color: '#2d3748',
          fontWeight: 600
        }
      },
      tooltip: {
        trigger: 'axis',
        formatter: (params: any) => {
          const date = params[0].axisValue
          const amount = params[0].value
          const count = params[1]?.value || 0
          return `
            <div style="font-weight: 600; margin-bottom: 4px;">${date}</div>
            <div>消费金额: <span style="color: #667eea; font-weight: 600;">¥${amount.toFixed(2)}</span></div>
            <div>消费笔数: <span style="color: #10b981; font-weight: 600;">${count} 笔</span></div>
          `
        }
      },
      legend: {
        data: ['消费金额', '消费笔数'],
        top: 40
      },
      grid: {
        left: '3%',
        right: '4%',
        bottom: '3%',
        top: 80,
        containLabel: true
      },
      xAxis: {
        type: 'category',
        data: dates,
        axisLabel: {
          rotate: 45,
          interval: Math.floor(dates.length / 10) || 0
        }
      },
      yAxis: [
        {
          type: 'value',
          name: '消费金额 (元)',
          axisLabel: {
            formatter: '¥{value}'
          }
        },
        {
          type: 'value',
          name: '消费笔数',
          position: 'right'
        }
      ],
      series: [
        {
          name: '消费金额',
          type: 'line',
          smooth: true,
          data: amounts,
          lineStyle: {
            color: '#667eea',
            width: 3
          },
          itemStyle: {
            color: '#667eea'
          },
          areaStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: 'rgba(102, 126, 234, 0.3)' },
              { offset: 1, color: 'rgba(102, 126, 234, 0.05)' }
            ])
          }
        },
        {
          name: '消费笔数',
          type: 'bar',
          yAxisIndex: 1,
          data: counts,
          itemStyle: {
            color: '#10b981'
          }
        }
      ]
    }
  } else if (timeGranularity.value === 'month') {
    const months = monthlyStats.value.map(item => item.月份)
    const amounts = monthlyStats.value.map(item => item.消费金额)

    option = {
      title: {
        text: '每月消费统计',
        left: 'center',
        textStyle: {
          color: '#2d3748',
          fontWeight: 600
        }
      },
      tooltip: {
        trigger: 'axis',
        formatter: '{b}<br/>消费金额: <span style="color: #764ba2; font-weight: 600;">¥{c}</span>'
      },
      grid: {
        left: '3%',
        right: '4%',
        bottom: '3%',
        top: 60,
        containLabel: true
      },
      xAxis: {
        type: 'category',
        data: months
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
          data: amounts,
          barWidth: '60%',
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#667eea' },
              { offset: 1, color: '#764ba2' }
            ]),
            borderRadius: [8, 8, 0, 0]
          },
          label: {
            show: true,
            position: 'top',
            formatter: '¥{c}',
            fontWeight: 600
          }
        }
      ]
    }
  } else {
    option = {
      title: {
        text: '按周统计功能开发中...',
        left: 'center',
        textStyle: {
          color: '#718096'
        }
      }
    }
  }

  chartInstance.setOption(option)
}

const handleGranularityChange = () => {
  if (timeGranularity.value === 'month' && monthlyStats.value.length === 0) {
    fetchMonthlyStats()
  }
  nextTick(() => {
    updateChart()
  })
}

const handleResize = () => {
  chartInstance?.resize()
}

onMounted(() => {
  fetchDailyStats()
  nextTick(() => {
    initChart()
    window.addEventListener('resize', handleResize)
  })
})

onActivated(() => {
  fetchDailyStats()
  nextTick(() => {
    updateChart()
  })
})

watch(timeGranularity, () => {
  updateChart()
})
</script>

<style scoped lang="scss">
@import '@/styles/variables.scss';

.trend-container {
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

.chart-section {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.chart-controls {
  display: flex;
  justify-content: flex-start;
}

.chart-container {
  width: 100%;
  height: 500px;
  padding: 1rem;
}
</style>
