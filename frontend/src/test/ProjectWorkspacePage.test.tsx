import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import ProjectWorkspacePage from '@/pages/phase1/ProjectWorkspacePage'

import DashboardPage from '@/pages/phase1/DashboardPage'
import ImportStudioPage from '@/pages/phase1/ImportStudioPage'
import JobCenterPage from '@/pages/phase1/JobCenterPage'

describe('ProjectWorkspacePage', () => {
  it('renders transcript and copywriting panels with project workspace sections', () => {
    render(<ProjectWorkspacePage />)

    expect(screen.getByText(/transcript/i)).toBeInTheDocument()
    expect(screen.getByText(/summary/i)).toBeInTheDocument()
    expect(screen.getByText(/copywriting/i)).toBeInTheDocument()
    expect(screen.getByText(/editing/i)).toBeInTheDocument()
    expect(screen.getByText(/tag/i)).toBeInTheDocument()
  })

  it('renders phase1 import cards on the import studio page', () => {
    render(<ImportStudioPage />)

    expect(screen.getByText(/import url/i)).toBeInTheDocument()
    expect(screen.getByText(/local upload/i)).toBeInTheDocument()
  })

  it('renders phase1 dashboard and job center scaffolding', () => {
    render(
      <>
        <DashboardPage />
        <JobCenterPage />
      </>
    )

    expect(screen.getByText(/create project/i)).toBeInTheDocument()
    expect(screen.getByText(/job list/i)).toBeInTheDocument()
    expect(screen.getAllByText(/status badge/i).length).toBeGreaterThan(0)
  })
})
