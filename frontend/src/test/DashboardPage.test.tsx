import { render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { MemoryRouter } from 'react-router-dom'
import App from '@/App'
import DashboardPage from '@/pages/phase1/DashboardPage'

describe('DashboardPage', () => {
  afterEach(() => {
    vi.restoreAllMocks()
  })

  it('renders phase1 dashboard page content', () => {
    render(<DashboardPage />)
    expect(screen.getByText(/dashboard/i)).toBeInTheDocument()
  })

  it('renders the phase1 jobs route from the app shell', () => {
    render(
      <MemoryRouter initialEntries={['/phase1/jobs']}>
        <App />
      </MemoryRouter>
    )

    expect(screen.getByText(/job center/i)).toBeInTheDocument()
  })

  it('renders the phase1 import route from the app shell', () => {
    render(
      <MemoryRouter initialEntries={['/phase1/import']}>
        <App />
      </MemoryRouter>
    )

    expect(screen.getByText(/import studio/i)).toBeInTheDocument()
  })

  it('renders the phase1 project workspace route from the app shell', () => {
    render(
      <MemoryRouter initialEntries={['/phase1/projects/proj_1']}>
        <App />
      </MemoryRouter>
    )

    expect(screen.getByText(/project workspace/i)).toBeInTheDocument()
  })

  it('does not log from the app root while rendering routes', () => {
    const consoleSpy = vi.spyOn(console, 'log').mockImplementation(() => undefined)

    render(
      <MemoryRouter initialEntries={['/phase1/dashboard']}>
        <App />
      </MemoryRouter>
    )

    expect(consoleSpy).not.toHaveBeenCalled()
  })
})
