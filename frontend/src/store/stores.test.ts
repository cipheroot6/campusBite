import { beforeEach, describe, expect, it } from 'vitest'
import { useAuthStore } from './auth'
import { useCartStore } from './cart'
import type { Cart, User } from '@/types'

describe('useCartStore', () => {
  beforeEach(() => {
    useCartStore.getState().clearCart()
  })

  it('tracks cart items and computes total itemCount', () => {
    expect(useCartStore.getState().itemCount()).toBe(0)

    const mockCart: Cart = {
      id: 'cart-1',
      total: 15000,
      items: [
        { id: 'ci-1', menu_item_id: 'm-1', quantity: 2 },
        { id: 'ci-2', menu_item_id: 'm-2', quantity: 3 },
      ],
    }

    useCartStore.getState().setCart(mockCart)
    expect(useCartStore.getState().itemCount()).toBe(5)

    useCartStore.getState().clearCart()
    expect(useCartStore.getState().cart).toBeNull()
    expect(useCartStore.getState().itemCount()).toBe(0)
  })
})

describe('useAuthStore', () => {
  beforeEach(() => {
    useAuthStore.getState().logout()
  })

  it('persists tokens to localStorage and clears state on logout', () => {
    const user: User = {
      id: 'u-1',
      email: 'alice@campus.edu',
      name: 'Alice',
      role: 'student',
      is_active: true,
    } as User

    useAuthStore.getState().setTokens('acc-123', 'ref-456')
    useAuthStore.getState().setUser(user)

    expect(localStorage.getItem('access_token')).toBe('acc-123')
    expect(localStorage.getItem('refresh_token')).toBe('ref-456')
    expect(useAuthStore.getState().user?.email).toBe('alice@campus.edu')

    useAuthStore.getState().logout()
    expect(localStorage.getItem('access_token')).toBeNull()
    expect(useAuthStore.getState().user).toBeNull()
    expect(useAuthStore.getState().accessToken).toBeNull()
  })
})
