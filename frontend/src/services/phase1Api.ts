import api from '@/services/api'
import type { Phase1Job, Phase1JobEvent, Phase1JobUpdate, Phase1ProjectDetail } from '@/types/phase1'

interface AsyncJobResponse {
  job_id: string
  status: string
  status_url: string
  project_id: string
}

interface Phase1ApiEnvelope<T> {
  success: boolean
  data?: T
  error?: { message?: string } | string
  meta?: unknown
}

const unwrapPhase1Response = <T>(payload: unknown): T => {
  if (!payload || typeof payload !== 'object') {
    return payload as T
  }

  const maybeEnvelope = payload as Partial<Phase1ApiEnvelope<T>>
  const hasEnvelopeShape = 'success' in maybeEnvelope || 'data' in maybeEnvelope || 'error' in maybeEnvelope

  if (!hasEnvelopeShape) {
    return payload as T
  }

  if (maybeEnvelope.success === false) {
    const message =
      typeof maybeEnvelope.error === 'string'
        ? maybeEnvelope.error
        : maybeEnvelope.error?.message ?? 'Phase 1 API request failed'
    throw new Error(message)
  }

  if (typeof maybeEnvelope.data === 'undefined') {
    throw new Error('Phase 1 API response missing data')
  }

  return maybeEnvelope.data
}

export const buildJobStatusUrl = (jobId: string): string => `/api/v1/jobs/${encodeURIComponent(jobId)}`

export const mapJobEvent = (event: Phase1JobEvent): Phase1JobUpdate => ({
  jobId: event.job_id,
  projectId: event.project_id,
  status: event.status,
  progress: event.progress ?? 0,
  message: event.message,
})

const mapJobResponse = (payload: Phase1Job & { project_id?: string }): Phase1Job => {
  const { project_id, ...rest } = payload

  return {
    ...rest,
    projectId: payload.projectId ?? project_id ?? '',
  }
}

export const getJobStatus = async (jobId: string): Promise<Phase1Job> => {
  const response = await api.get(`/jobs/${encodeURIComponent(jobId)}`)
  return mapJobResponse(unwrapPhase1Response<Phase1Job & { project_id?: string }>(response))
}

export const getProjectDetail = async (projectId: string): Promise<Phase1ProjectDetail> => {
  const response = await api.get(`/projects/${encodeURIComponent(projectId)}`)
  return unwrapPhase1Response<Phase1ProjectDetail>(response)
}

export const importUrl = async (payload: {
  project_id: string
  platform: string
  url: string
}): Promise<AsyncJobResponse> => {
  const response = await api.post('/ingestion/import-url', payload)
  return unwrapPhase1Response<AsyncJobResponse>(response)
}

export const phase1Api = {
  getJobStatus,
  getProjectDetail,
  importUrl,
}
