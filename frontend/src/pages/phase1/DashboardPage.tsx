import { ProjectCreateModal } from '@/components/phase1/ProjectCreateModal'
import { StatusBadge } from '@/components/phase1/StatusBadge'

export default function DashboardPage() {
  return (
    <main>
      <h1>Dashboard</h1>
      <ProjectCreateModal />
      <StatusBadge />
    </main>
  )
}
