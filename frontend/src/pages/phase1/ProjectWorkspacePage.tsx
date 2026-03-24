import { CopywritingPanel } from '@/components/phase1/CopywritingPanel'
import { EditingPanel } from '@/components/phase1/EditingPanel'
import { SummaryPanel } from '@/components/phase1/SummaryPanel'
import { TagPanel } from '@/components/phase1/TagPanel'
import { TranscriptPanel } from '@/components/phase1/TranscriptPanel'

export default function ProjectWorkspacePage() {
  return (
    <main>
      <h1>Project Workspace</h1>
      <TranscriptPanel />
      <TagPanel />
      <SummaryPanel />
      <CopywritingPanel />
      <EditingPanel />
    </main>
  )
}
