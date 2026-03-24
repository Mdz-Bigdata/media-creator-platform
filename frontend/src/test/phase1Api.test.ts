import { beforeEach, describe, expect, it, vi } from 'vitest'

const { apiGetMock } = vi.hoisted(() => ({
  apiGetMock: vi.fn(),
}))

vi.mock('@/services/api', () => ({
  default: {
    get: apiGetMock,
  },
}))

import { buildJobStatusUrl, getProjectDetail, getJobStatus, mapJobEvent } from '@/services/phase1Api'

describe('phase1 api helpers', () => {
  beforeEach(() => {
    apiGetMock.mockReset()
  })

  it('builds job status urls from ids', () => {
    expect(buildJobStatusUrl('job_1')).toBe('/api/v1/jobs/job_1')
  })

  it('encodes dynamic path segments in job status urls', () => {
    expect(buildJobStatusUrl('job/1?x=1')).toBe('/api/v1/jobs/job%2F1%3Fx%3D1')
  })

  it('maps websocket job.updated events into store-safe shape', () => {
    const update = mapJobEvent({
      type: 'job.updated',
      job_id: 'job_1',
      project_id: 'proj_1',
      status: 'success',
      progress: 10,
      message: 'Downloading',
    })

    expect(update.jobId).toBe('job_1')
    expect(update.status).toBe('success')
  })

  it('normalizes job payloads returned from the phase1 api', async () => {
    apiGetMock.mockResolvedValue({
      success: true,
      data: {
        id: 'job_1',
        project_id: 'proj_1',
        status: 'success',
        progress: 100,
        message: 'Done',
      },
    })

    await expect(getJobStatus('job_1')).resolves.toEqual({
      id: 'job_1',
      projectId: 'proj_1',
      status: 'success',
      progress: 100,
      message: 'Done',
    })
  })

  it('throws when the phase1 api envelope reports an error', async () => {
    apiGetMock.mockResolvedValue({
      success: false,
      error: { message: 'Boom' },
    })

    await expect(getProjectDetail('proj_1')).rejects.toThrow('Boom')
  })

  it('throws when the phase1 api envelope is missing data', async () => {
    apiGetMock.mockResolvedValue({
      success: true,
    })

    await expect(getProjectDetail('proj_1')).rejects.toThrow('Phase 1 API response missing data')
  })
})
