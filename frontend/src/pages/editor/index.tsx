import { useSearchParams } from 'react-router-dom';
import TimelineEditor from './TimelineEditor';

export default function EditorPage() {
  const [searchParams] = useSearchParams();
  const projectId = searchParams.get('projectId');

  if (!projectId) {
    return <div style={{ padding: '24px' }}>请选择一个项目</div>;
  }

  return <TimelineEditor projectId={projectId} />;
}
