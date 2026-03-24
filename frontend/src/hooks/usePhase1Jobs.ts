import { useMemo } from 'react'
import { usePhase1StudioStore } from '@/store/usePhase1StudioStore'
import type { Phase1Job } from '@/types/phase1'

export const usePhase1Jobs = (projectId?: string): Phase1Job[] => {
  const jobsById = usePhase1StudioStore((state) => state.jobs)

  return useMemo(() => {
    const jobs = Object.values(jobsById)

    if (!projectId) {
      return jobs
    }

    return jobs.filter((job) => job.projectId === projectId)
  }, [jobsById, projectId])
}
