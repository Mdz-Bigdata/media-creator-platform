import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import ImportStudioPage from '@/pages/phase1/ImportStudioPage'

const { importUrlMock, getJobStatusMock } = vi.hoisted(() => ({
  importUrlMock: vi.fn(),
  getJobStatusMock: vi.fn(),
}))

vi.mock('@/services/phase1Api', async () => {
  const actual = await vi.importActual<typeof import('@/services/phase1Api')>('@/services/phase1Api')

  return {
    ...actual,
    phase1Api: {
      ...actual.phase1Api,
      importUrl: importUrlMock,
      getJobStatus: getJobStatusMock,
    },
  }
})

describe('phase1 flow', () => {
  beforeEach(() => {
    cleanup()
    importUrlMock.mockReset()
    getJobStatusMock.mockReset()
  })

  it('shows known limitation state for douyin imports and job updates', async () => {
    importUrlMock.mockResolvedValue({
      job_id: 'job_1',
      status: 'queued',
      status_url: '/api/v1/jobs/job_1',
      project_id: 'proj_1',
    })
    getJobStatusMock.mockResolvedValue({
      id: 'job_1',
      projectId: 'proj_1',
      status: 'failed',
      progress: 100,
      message: 'Douyin import is not enabled in Phase 1.',
      error: {
        code: 'SOURCE_NOT_ENABLED',
        message: 'Douyin import is not enabled in Phase 1.',
      },
    })

    render(<ImportStudioPage />)

    fireEvent.change(screen.getByLabelText(/project id/i), { target: { value: 'proj_real' } })
    fireEvent.change(screen.getByLabelText(/douyin url/i), {
      target: { value: 'https://www.douyin.com/video/999' },
    })
    fireEvent.click(screen.getByRole('button', { name: /import douyin url/i }))

    expect(importUrlMock).toHaveBeenCalledWith({
      project_id: 'proj_real',
      platform: 'douyin',
      url: 'https://www.douyin.com/video/999',
    })
    expect(await screen.findByText(/douyin import is not enabled in phase 1/i)).toBeInTheDocument()
  })

  it('shows a user-safe error message when import request fails', async () => {
    importUrlMock.mockRejectedValue(new Error('network down'))

    render(<ImportStudioPage />)

    fireEvent.change(screen.getByLabelText(/project id/i), { target: { value: 'proj_real' } })
    fireEvent.change(screen.getByLabelText(/douyin url/i), {
      target: { value: 'https://www.douyin.com/video/999' },
    })
    fireEvent.click(screen.getByRole('button', { name: /import douyin url/i }))

    expect(await screen.findByText(/unable to import url right now/i)).toBeInTheDocument()
  })
})
