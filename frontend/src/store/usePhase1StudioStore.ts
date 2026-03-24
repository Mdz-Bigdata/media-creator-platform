import { create } from 'zustand'
import type { Phase1Job, Phase1JobUpdate, Phase1ProjectDetail } from '@/types/phase1'

interface Phase1StudioState {
  jobs: Record<string, Phase1Job>
  projectDetails: Record<string, Phase1ProjectDetail>
  selectedProjectId?: string
  upsertJob: (job: Phase1Job) => void
  applyJobUpdate: (update: Phase1JobUpdate) => void
  setProjectDetail: (detail: Phase1ProjectDetail) => void
  setSelectedProjectId: (projectId?: string) => void
}

export const usePhase1StudioStore = create<Phase1StudioState>((set) => ({
  jobs: {},
  projectDetails: {},
  selectedProjectId: undefined,
  upsertJob: (job) =>
    set((state) => ({
      jobs: {
        ...state.jobs,
        [job.id]: job,
      },
    })),
  applyJobUpdate: (update) =>
    set((state) => ({
      jobs: {
        ...state.jobs,
        [update.jobId]: {
          id: update.jobId,
          projectId: update.projectId,
          status: update.status,
          progress: update.progress,
          message: update.message,
        },
      },
    })),
  setProjectDetail: (detail) =>
    set((state) => ({
      projectDetails: {
        ...state.projectDetails,
        [detail.id]: detail,
      },
    })),
  setSelectedProjectId: (projectId) => set({ selectedProjectId: projectId }),
}))
