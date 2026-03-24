import { mapJobEvent } from '@/services/phase1Api'
import type { Phase1JobEvent, Phase1JobUpdate } from '@/types/phase1'

export type Phase1JobUpdateHandler = (update: Phase1JobUpdate) => void

export interface Phase1WsClient {
  handleMessage: (event: MessageEvent<string> | string) => void
  close: () => void
}

export const createPhase1Ws = (onJobUpdate: Phase1JobUpdateHandler): Phase1WsClient => {
  const handleMessage = (event: MessageEvent<string> | string): void => {
    const raw = typeof event === 'string' ? event : event.data

    if (!raw || typeof raw !== 'string') {
      return
    }

    let parsed: Partial<Phase1JobEvent>

    try {
      parsed = JSON.parse(raw) as Partial<Phase1JobEvent>
    } catch {
      return
    }

    if (parsed.type !== 'job.updated' || !parsed.job_id || !parsed.project_id || !parsed.status) {
      return
    }

    onJobUpdate(mapJobEvent(parsed as Phase1JobEvent))
  }

  return {
    handleMessage,
    close: () => undefined,
  }
}
