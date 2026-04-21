<template>
  <div class="calendar-container">
    <h2 class="section-title">📅 日历视图</h2>
    
    <div class="calendar-nav frosted-glass-sm">
      <div class="nav-controls">
        <el-button @click="prevMonth">
          <el-icon><ArrowLeft /></el-icon>
          上月
        </el-button>
        <span class="current-month">{{ currentYear }}年{{ currentMonth }}月</span>
        <el-button @click="nextMonth">
          下月
          <el-icon><ArrowRight /></el-icon>
        </el-button>
      </div>
    </div>
    
    <div class="calendar-content frosted-glass-sm">
      <div class="week-header">
        <div v-for="day in weekDays" :key="day" class="week-day">
          {{ day }}
        </div>
      </div>
      
      <div class="calendar-grid">
        <div 
          v-for="(week, weekIndex) in calendarData" 
          :key="weekIndex" 
          class="week-row"
        >
          <div 
            v-for="(day, dayIndex) in week" 
            :key="dayIndex" 
            class="day-cell"
            :class="{
              'day-empty': !day,
              'day-has-spending': day && day.amount > 0,
              'day-today': day && isToday(day.date)
            }"
            :style="getDayStyle(day)"
          >
            <template v-if="day">
              <div class="day-number">{{ day.day }}</div>
              <div v-if="day.amount > 0" class="day-amount">
                ¥{{ day.amount.toFixed(0) }}
              </div>
              <div v-if="day.amount > 0" class="day-count">
                {{ day.count }} 笔
              </div>
            </template>
          </div>
        </div>
      </div>
    </div>
    
    <div class="legend-section frosted-glass-sm">
      <h3 class="legend-title">📊 颜色图例说明</h3>
      <div class="legend-grid">
        <div class="legend-item">
          <div class="legend-color" style="background: rgba(240, 244, 255, 0.8);"></div>
          <div class="legend-info">
            <div class="legend-label">无消费</div>
            <div class="legend-desc">¥0</div>
          </div>
        </div>
        <div class="legend-item">
          <div class="legend-color" style="background: rgba(194, 207, 234, 0.8);"></div>
          <div class="legend-info">
            <div class="legend-label">低消费</div>
            <div class="legend-desc">较低金额</div>
          </div>
        </div>
        <div class="legend-item">
          <div class="legend-color" style="background: rgba(148, 170, 214, 0.8);"></div>
          <div class="legend-info">
            <div class="legend-label">中消费</div>
            <div class="legend-desc">中等金额</div>
          </div>
        </div>
        <div class="legend-item">
          <div class="legend-color" style="background: rgba(102, 126, 234, 0.8);"></div>
          <div class="legend-info">
            <div class="legend-label">高消费</div>
            <div class="legend-desc">最高金额</div>
          </div>
        </div>
      </div>
    </div>
    
    <div v-if="monthStats" class="month-stats frosted-glass-sm">
      <h3 class="stats-title">📊 当月消费统计</h3>
      
      <div class="stats-grid">
        <div class="stat-item">
          <div class="stat-label">当月总消费</div>
          <div class="stat-value">¥{{ monthStats.total.toFixed(2) }}</div>
          <div class="stat-detail">{{ monthStats.count }} 笔</div>
        </div>
        <div class="stat-item">
          <div class="stat-label">消费天数</div>
          <div class="stat-value">{{ monthStats.daysWithSpending }} 天</div>
        </div>
        <div class="stat-item">
          <div class="stat-label">日均消费</div>
          <div class="stat-value">¥{{ monthStats.avgPerDay.toFixed(2) }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onActivated, watch } from 'vue'
import { useAppStore } from '@/stores'
import { expenseApi } from '@/api'
import { ArrowLeft, ArrowRight } from '@element-plus/icons-vue'
import type { DailyStats } from '@/types'

const store = useAppStore()

const currentLedgerId = computed(() => store.currentLedgerId)

const weekDays = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']

const calendarCurrentDate = ref(new Date())
const dailyStats = ref<DailyStats[]>([])

const currentYear = computed(() => calendarCurrentDate.value.getFullYear())
const currentMonth = computed(() => calendarCurrentDate.value.getMonth() + 1)

const monthStart = computed(() => {
  return new Date(currentYear.value, currentMonth.value - 1, 1)
})

const monthEnd = computed(() => {
  return new Date(currentYear.value, currentMonth.value, 1)
})

const daysInMonth = computed(() => {
  return (monthEnd.value.getTime() - monthStart.value.getTime()) / (1000 * 60 * 60 * 24)
})

const firstDayWeekday = computed(() => {
  const weekday = monthStart.value.getDay()
  return weekday === 0 ? 6 : weekday - 1
})

interface DayData {
  date: Date
  day: number
  amount: number
  count: number
}

const calendarData = computed<(DayData | null)[][]>(() => {
  const data: (DayData | null)[][] = []
  let week: (DayData | null)[] = []

  for (let i = 0; i < firstDayWeekday.value; i++) {
    week.push(null)
  }

  const dailyStatsMap = new Map<string, { amount: number; count: number }>()
  for (const stat of dailyStats.value) {
    dailyStatsMap.set(stat.日期, {
      amount: stat.消费金额,
      count: stat.消费笔数
    })
  }

  for (let day = 1; day <= daysInMonth.value; day++) {
    const date = new Date(currentYear.value, currentMonth.value - 1, day)
    const dateStr = date.toISOString().split('T')[0]
    const dayStats = dailyStatsMap.get(dateStr)

    week.push({
      date,
      day,
      amount: dayStats?.amount || 0,
      count: dayStats?.count || 0
    })

    if (week.length === 7) {
      data.push(week)
      week = []
    }
  }

  if (week.length > 0) {
    while (week.length < 7) {
      week.push(null)
    }
    data.push(week)
  }

  return data
})

const allAmounts = computed(() => {
  const amounts: number[] = []
  for (const week of calendarData.value) {
    for (const day of week) {
      if (day && day.amount > 0) {
        amounts.push(day.amount)
      }
    }
  }
  return amounts
})

const maxAmount = computed(() => {
  return allAmounts.value.length > 0 ? Math.max(...allAmounts.value) : 1
})

const minAmount = computed(() => {
  return allAmounts.value.length > 0 ? Math.min(...allAmounts.value) : 0
})

const monthStats = computed(() => {
  const monthAmounts: number[] = []
  let daysWithSpending = 0
  let totalCount = 0

  for (const week of calendarData.value) {
    for (const day of week) {
      if (day && day.amount > 0) {
        monthAmounts.push(day.amount)
        daysWithSpending++
        totalCount += day.count
      }
    }
  }

  if (monthAmounts.length === 0) return null

  const total = monthAmounts.reduce((sum, amount) => sum + amount, 0)
  const avgPerDay = daysWithSpending > 0 ? total / daysWithSpending : 0

  return {
    total,
    count: totalCount,
    daysWithSpending,
    avgPerDay
  }
})

const fetchDailyStats = async () => {
  try {
    const result = await expenseApi.getDailyStats({
      ledgerId: currentLedgerId.value,
      startDate: monthStart.value.toISOString().split('T')[0],
      endDate: new Date(monthEnd.value.getTime() - 1).toISOString().split('T')[0]
    })
    dailyStats.value = result
  } catch (error) {
    console.error('Failed to fetch daily stats:', error)
  }
}

const prevMonth = () => {
  calendarCurrentDate.value = new Date(
    currentYear.value,
    currentMonth.value - 2,
    1
  )
}

const nextMonth = () => {
  calendarCurrentDate.value = new Date(
    currentYear.value,
    currentMonth.value,
    1
  )
}

const isToday = (date: Date): boolean => {
  const today = new Date()
  return (
    date.getFullYear() === today.getFullYear() &&
    date.getMonth() === today.getMonth() &&
    date.getDate() === today.getDate()
  )
}

const getDayStyle = (day: DayData | null): Record<string, string> => {
  if (!day) return {}

  if (day.amount <= 0) {
    return {
      background: 'rgba(255, 255, 255, 0.6)',
      color: '#718096'
    }
  }

  const range = maxAmount.value - minAmount.value
  const intensity = range > 0
    ? (day.amount - minAmount.value) / range
    : 0.5

  const r = Math.round(240 - (240 - 102) * intensity)
  const g = Math.round(244 - (244 - 126) * intensity)
  const b = Math.round(255 - (255 - 234) * intensity)

  const textColor = intensity > 0.5 ? 'white' : '#2d3748'

  return {
    background: `rgba(${r}, ${g}, ${b}, 0.8)`,
    color: textColor
  }
}

onMounted(() => {
  fetchDailyStats()
})

onActivated(() => {
  fetchDailyStats()
})

watch([currentYear, currentMonth], () => {
  fetchDailyStats()
})
</script>

<style scoped lang="scss">
@import '@/styles/variables.scss';

.calendar-container {
  padding: 1rem;
}

.section-title {
  font-size: 1.5rem;
  font-weight: 700;
  margin-bottom: 1.5rem;
  color: $text-primary;
}

.calendar-nav {
  padding: 1rem 1.5rem;
  margin-bottom: 1.5rem;
}

.nav-controls {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 1.5rem;
}

.current-month {
  font-size: 1.25rem;
  font-weight: 700;
  color: $text-primary;
}

.calendar-content {
  padding: 1.5rem;
  margin-bottom: 1.5rem;
}

.week-header {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 0.5rem;
  margin-bottom: 0.75rem;
}

.week-day {
  text-align: center;
  font-weight: 600;
  color: $text-secondary;
  padding: 0.5rem;
  background: rgba(255, 255, 255, 0.5);
  border-radius: 12px;
}

.calendar-grid {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.week-row {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 0.5rem;
}

.day-cell {
  height: 80px;
  border-radius: 12px;
  padding: 0.5rem;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.5);
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
  }
  
  &.day-empty {
    background: rgba(255, 255, 255, 0.3);
    cursor: default;
    
    &:hover {
      transform: none;
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
    }
  }
  
  &.day-today {
    border: 2px solid $primary-color;
  }
}

.day-number {
  font-weight: 600;
  font-size: 0.9rem;
  margin-bottom: 0.25rem;
}

.day-amount {
  font-size: 0.75rem;
  font-weight: 500;
}

.day-count {
  font-size: 0.65rem;
  opacity: 0.8;
}

.legend-section {
  padding: 1.5rem;
  margin-bottom: 1.5rem;
}

.legend-title {
  font-size: 1rem;
  font-weight: 600;
  margin-bottom: 1rem;
  color: $text-primary;
}

.legend-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 1rem;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.legend-color {
  width: 40px;
  height: 40px;
  border-radius: 12px;
  flex-shrink: 0;
}

.legend-info {
  display: flex;
  flex-direction: column;
}

.legend-label {
  font-weight: 600;
  color: $text-primary;
  font-size: 0.9rem;
}

.legend-desc {
  font-size: 0.75rem;
  color: $text-light;
}

.month-stats {
  padding: 1.5rem;
}

.stats-title {
  font-size: 1.1rem;
  font-weight: 600;
  margin-bottom: 1rem;
  color: $text-primary;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 1.5rem;
}

.stat-item {
  text-align: center;
  padding: 1rem;
  background: rgba(102, 126, 234, 0.05);
  border-radius: 12px;
}

.stat-label {
  font-size: 0.85rem;
  color: $text-secondary;
  margin-bottom: 0.5rem;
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
</style>
