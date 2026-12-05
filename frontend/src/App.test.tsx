import { render, screen } from '@testing-library/react'
import { beforeEach, describe, expect, it } from 'vitest'
import App from './App'
import { Button } from './components/ui/button'
import { Badge } from './components/ui/badge'
import { useAuthStore } from './store/auth'

describe('UI primitives', () => {
  it('renders Button and Badge with text', () => {
    render(
      <div>
        <Button>Order Now</Button>
        <Badge>Ready</Badge>
      </div>
    )
    expect(screen.getByRole('button', { name: 'Order Now' })).toBeInTheDocument()
    expect(screen.getByText('Ready')).toBeInTheDocument()
  })
})

describe('App routing & RoleGuard', () => {
  beforeEach(() => {
    useAuthStore.getState().logout()
    window.history.pushState({}, '', '/')
  })

  it('redirects unauthenticated users from protected routes to /login', async () => {
    render(<App />)
    expect(window.location.pathname).toBe('/login')
  })
})
