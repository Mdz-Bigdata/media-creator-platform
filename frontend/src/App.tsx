import { Routes, Route } from 'react-router-dom'
import { Layout } from 'antd'
import HomePage from './pages/HomePage'
import ProjectDetailPage from './pages/ProjectDetailPage'
import SettingsPage from './pages/SettingsPage'
import BilibiliManagerPage from './pages/BilibiliManagerPage'
import DashboardPage from './pages/phase1/DashboardPage'
import ImportStudioPage from './pages/phase1/ImportStudioPage'
import ProjectWorkspacePage from './pages/phase1/ProjectWorkspacePage'
import JobCenterPage from './pages/phase1/JobCenterPage'
import ExtractorView from './pages/ExtractorView'
import TimelineEditorView from './pages/TimelineEditorView'
import Header from './components/Header'

const { Content } = Layout

function App() {
  return (
    <>
      <div className="animated-bg" />
      <Layout>
        <Header />
        <Content>
          <Routes>
            <Route path="/" element={<HomePage />} />
          <Route path="/project/:id" element={<ProjectDetailPage />} />
          <Route path="/settings" element={<SettingsPage />} />
          <Route path="/bilibili-manager" element={<BilibiliManagerPage />} />
          <Route path="/extractor" element={<ExtractorView />} />
          <Route path="/editor" element={<TimelineEditorView />} />
          <Route path="/phase1/dashboard" element={<DashboardPage />} />
          <Route path="/phase1/import" element={<ImportStudioPage />} />
          <Route path="/phase1/projects/:id" element={<ProjectWorkspacePage />} />
          <Route path="/phase1/jobs" element={<JobCenterPage />} />
        </Routes>
      </Content>
    </Layout>
    </>
  )
}

export default App