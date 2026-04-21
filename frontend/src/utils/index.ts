export const formatDate = (date: Date | string): string => {
  if (!date) return ''
  
  if (typeof date === 'string') {
    return date
  }
  
  return date.toISOString().split('T')[0]
}

export const formatCurrency = (amount: number, currency: string = 'CNY'): string => {
  if (currency === 'CNY') {
    return `¥${amount.toFixed(2)}`
  }
  return `${currency} ${amount.toFixed(2)}`
}

export const getProgressColor = (percentage: number): string => {
  if (percentage <= 70) return '#667eea'
  if (percentage <= 90) return '#FFB7B2'
  return '#FF6B6B'
}

export const getProgressStatus = (percentage: number): 'safe' | 'warning' | 'danger' => {
  if (percentage <= 70) return 'safe'
  if (percentage <= 90) return 'warning'
  return 'danger'
}

export const getRatingEmoji = (rating: number): string => {
  const emojis: Record<number, string> = {
    1: '😞',
    2: '😕',
    3: '😊',
    4: '😄',
    5: '🤩'
  }
  return emojis[rating] || emojis[3]
}

export const getRatingLabel = (rating: number): string => {
  const labels: Record<number, string> = {
    1: '很差',
    2: '一般',
    3: '满意',
    4: '很好',
    5: '非常好'
  }
  return `${getRatingEmoji(rating)} ${labels[rating] || labels[3]}`
}

export const debounce = <T extends (...args: any[]) => any>(
  fn: T,
  delay: number
): ((...args: Parameters<T>) => void) => {
  let timer: ReturnType<typeof setTimeout> | null = null
  
  return (...args: Parameters<T>) => {
    if (timer) {
      clearTimeout(timer)
    }
    timer = setTimeout(() => {
      fn(...args)
    }, delay)
  }
}

export const throttle = <T extends (...args: any[]) => any>(
  fn: T,
  delay: number
): ((...args: Parameters<T>) => void) => {
  let lastTime = 0
  
  return (...args: Parameters<T>) => {
    const now = Date.now()
    if (now - lastTime >= delay) {
      lastTime = now
      fn(...args)
    }
  }
}
