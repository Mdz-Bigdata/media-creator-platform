import { useCallback } from 'react'
import { phase1Api } from '@/services/phase1Api'
import { usePhase1StudioStore } from '@/store/usePhase1StudioStore'
import type { Phase1ProjectDetail } from '@/types/phase1'

interface UseProjectDetailResult {
  projectDetail?: Phase1ProjectDetail
  refreshProjectDetail: () => Promise<Phase1ProjectDetail | undefined>
}

export const useProjectDetail = (projectId?: string): UseProjectDetailResult => {
  const projectDetail = usePhase1StudioStore((state) =>
    projectId ? state.projectDetails[projectId] : undefined
  )
  const setProjectDetail = usePhase1StudioStore((state) => state.setProjectDetail)

  const refreshProjectDetail = useCallback(async () => {
    if (!projectId) {
      return undefined
    }

    const detail = await phase1Api.getProjectDetail(projectId)
    setProjectDetail(detail)
    return detail
  }, [projectId, setProjectDetail])

  return {
    projectDetail,
    refreshProjectDetail,
  }
}
