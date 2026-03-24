export type Phase1JobStatus = 'pending' | 'queued' | 'running' | 'success' | 'failed' | 'cancelled'

export interface Phase1Job {
  id: string
  projectId: string
  status: Phase1JobStatus
  progress: number
  message?: string
  error?: {
    code: string
    message: string
  }
}

export interface Phase1JobEvent {
  type: 'job.updated'
  job_id: string
  project_id: string
  status: Phase1JobStatus
  progress?: number
  message?: string
}

export interface Phase1JobUpdate {
  jobId: string
  projectId: string
  status: Phase1JobStatus
  progress: number
  message?: string
}

export interface Phase1ProjectDetail {
  id: string
  name: string
  status?: string
  description?: string
}
