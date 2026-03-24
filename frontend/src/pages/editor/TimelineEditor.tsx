import { useState, useEffect } from 'react';
import { Card, Button, Slider, message } from 'antd';
import { PlayCircleOutlined, PauseOutlined, ExportOutlined } from '@ant-design/icons';

interface TimelineElement {
  id: string;
  type: string;
  startTime: number;
  duration: number;
  properties: any;
}

export default function TimelineEditor({ projectId }: { projectId: string }) {
  const [timeline, setTimeline] = useState<any>(null);
  const [currentTime, setCurrentTime] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);

  useEffect(() => {
    loadTimeline();
  }, [projectId]);

  const loadTimeline = async () => {
    try {
      const res = await fetch(`http://localhost:8000/api/v1/timeline/${projectId}`);
      setTimeline(await res.json());
    } catch (error) {
      message.error('加载时间轴失败');
    }
  };

  const handleExport = async () => {
    try {
      const res = await fetch(`http://localhost:8000/api/v1/timeline/${projectId}/export`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ resolution: '1920x1080', fps: 30, codec: 'h264' })
      });
      await res.json();
      message.success('导出任务已启动');
    } catch (error) {
      message.error('导出失败');
    }
  };

  return (
    <div style={{ padding: '24px' }}>
      <Card 
        title="时间轴编辑器" 
        extra={
          <Button type="primary" icon={<ExportOutlined />} onClick={handleExport}>
            导出视频
          </Button>
        }
      >
        <div style={{ marginBottom: '20px' }}>
          <Button 
            icon={isPlaying ? <PauseOutlined /> : <PlayCircleOutlined />}
            onClick={() => setIsPlaying(!isPlaying)}
          >
            {isPlaying ? '暂停' : '播放'}
          </Button>
          <span style={{ marginLeft: '20px' }}>
            {Math.floor(currentTime / 60)}:{(currentTime % 60).toFixed(0).padStart(2, '0')}
          </span>
        </div>

        <div style={{ height: '400px', background: '#1a1a1a', borderRadius: '8px', padding: '20px' }}>
          <div style={{ color: '#fff', marginBottom: '10px' }}>视频轨道</div>
          <div style={{ height: '60px', background: '#2a2a2a', borderRadius: '4px', position: 'relative' }}>
            {timeline?.tracks?.[0]?.elements?.map((el: TimelineElement) => (
              <div
                key={el.id}
                style={{
                  position: 'absolute',
                  left: `${(el.startTime / 100) * 100}%`,
                  width: `${(el.duration / 100) * 100}%`,
                  height: '50px',
                  background: '#4096ff',
                  borderRadius: '4px',
                  margin: '5px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  color: '#fff',
                  fontSize: '12px'
                }}
              >
                {el.type}
              </div>
            ))}
          </div>
        </div>

        <Slider
          value={currentTime}
          onChange={setCurrentTime}
          max={100}
          style={{ marginTop: '20px' }}
        />
      </Card>
    </div>
  );
}
