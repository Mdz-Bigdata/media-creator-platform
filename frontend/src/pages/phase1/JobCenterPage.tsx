import { JobList } from '@/components/phase1/JobList'
import { StatusBadge } from '@/components/phase1/StatusBadge'

export default function JobCenterPage() {
  return (
    <main>
      <h1>Job Center</h1>
      <StatusBadge />
      <JobList />
    </main>
  )
}
