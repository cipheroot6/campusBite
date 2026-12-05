import { beforeEach, describe, expect, it, vi } from 'vitest'
import api from './api'

describe('api client', () => {
  beforeEach(() => {
    localStorage.clear()
    vi.restoreAllMocks()
  })

  it('has /api baseURL configured', () => {
    expect(api.defaults.baseURL).toBe('/api')
  })

  it('attaches Bearer token from localStorage on requests', async () => {
    localStorage.setItem('access_token', 'test-jwt-token')

    const handlers = (api.interceptors.request as unknown as {
      handlers: Array<{ fulfilled: (config: { headers: Record<string, string> }) => { headers: Record<string, string> } }>
    }).handlers

    const config = handlers[0].fulfilled({ headers: {} })
    expect(config.headers.Authorization).toBe('Bearer test-jwt-token')
  })
})
