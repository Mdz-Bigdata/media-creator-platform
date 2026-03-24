import { useState } from 'react'
import { ImportUrlCard } from '@/components/phase1/ImportUrlCard'
import { LocalUploadCard } from '@/components/phase1/LocalUploadCard'
import { phase1Api } from '@/services/phase1Api'

const IMPORT_ERROR_MESSAGE = 'Unable to import URL right now.'

export default function ImportStudioPage() {
  const [projectId, setProjectId] = useState('')
  const [douyinUrl, setDouyinUrl] = useState('')
  const [knownLimitation, setKnownLimitation] = useState<string | null>(null)

  const handleImportDouyinUrl = async () => {
    try {
      setKnownLimitation(null)

      const job = await phase1Api.importUrl({
        project_id: projectId,
        platform: 'douyin',
        url: douyinUrl,
      })
      const currentJob = await phase1Api.getJobStatus(job.job_id)

      if (currentJob.error?.code === 'SOURCE_NOT_ENABLED') {
        setKnownLimitation('Douyin import is not enabled in Phase 1.')
      }
    } catch {
      setKnownLimitation(IMPORT_ERROR_MESSAGE)
    }
  }

  return (
    <main>
      <h1>Import Studio</h1>
      <ImportUrlCard
        projectId={projectId}
        douyinUrl={douyinUrl}
        onProjectIdChange={setProjectId}
        onDouyinUrlChange={setDouyinUrl}
        onImportDouyinUrl={handleImportDouyinUrl}
      />
      <LocalUploadCard />
      {knownLimitation ? <p>{knownLimitation}</p> : null}
    </main>
  )
}
