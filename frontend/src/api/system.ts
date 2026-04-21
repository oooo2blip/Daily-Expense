import request from './http'
import type { AppConfig } from '@/types'

export interface HealthStatus {
  app_name: string
  version: string
  status: 'healthy' | string
}

export const systemApi = {
  healthCheck(): Promise<HealthStatus> {
    return request.get<HealthStatus>('/health').then(res => res.data)
  },

  getConfig(): Promise<AppConfig> {
    return request.get<AppConfig>('/config').then(res => res.data)
  }
}

export default systemApi
