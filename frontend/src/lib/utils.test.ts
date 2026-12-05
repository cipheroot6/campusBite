import { describe, expect, it } from 'vitest'
import { cn, formatOrderStatus, formatPrice } from './utils'

describe('cn', () => {
  it('merges conditional tailwind classes cleanly', () => {
    const isHidden = false
    expect(cn('px-2 py-1', 'px-4', isHidden && 'hidden')).toBe('py-1 px-4')
  })
})

describe('formatPrice', () => {
  it('formats paise into INR currency string', () => {
    expect(formatPrice(0)).toBe('₹0.00')
    expect(formatPrice(6000)).toBe('₹60.00')
    expect(formatPrice(12550)).toBe('₹125.50')
  })
})

describe('formatOrderStatus', () => {
  it('maps known statuses and falls back for unknown values', () => {
    expect(formatOrderStatus('placed')).toBe('Order Placed')
    expect(formatOrderStatus('ready')).toBe('Ready for Pickup')
    expect(formatOrderStatus('picked_up')).toBe('Picked Up')
    expect(formatOrderStatus('custom_status')).toBe('custom_status')
  })
})
