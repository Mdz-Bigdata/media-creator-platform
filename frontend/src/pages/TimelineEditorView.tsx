import React, { useState, useRef, useEffect } from 'react';
import { Button, Layout, Tooltip, Upload, message } from 'antd';
import { PlayCircleOutlined, PauseCircleOutlined, StepBackwardOutlined, StepForwardOutlined, ScissorOutlined, PlusOutlined, VideoCameraOutlined, AudioOutlined } from '@ant-design/icons';
import type { UploadProps } from 'antd';
import { Rnd } from 'react-rnd';

const { Content, Sider } = Layout;

interface MediaItem {
  id: string;
  name: string;
  type: 'video' | 'audio';
  url: string;
}

// 轨道片段数据结构
interface TrackClip {
  id: string;
  mediaId: string;
  name: string;
  type: 'video' | 'audio' | 'subtitle';
  startTime: number; // 在时间轴上的起始时间(秒)
  duration: number; // 片段持续时间(秒)
  offset: number; // 在原始媒体文件中的起始偏移量(秒)
  color: string; // 显示颜色
}

// 轨道数据结构
interface Track {
  id: string;
  type: 'video' | 'audio' | 'subtitle';
  clips: TrackClip[];
}

const TimelineEditorView: React.FC = () => {
  const [mediaItems, setMediaItems] = useState<MediaItem[]>([
    { id: '1', name: 'Video 1', type: 'video', url: 'https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4' },
    { id: '2', name: 'Audio 1', type: 'audio', url: 'https://www.w3schools.com/html/horse.mp3' },
  ]);
  const [selectedMedia, setSelectedMedia] = useState<MediaItem | null>(null);

  // 播放器状态
  const mediaRef = useRef<HTMLVideoElement & HTMLAudioElement>(null);
  const timelineRef = useRef<HTMLDivElement>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [isDraggingTimeline, setIsDraggingTimeline] = useState(false);
  // 全局时间轴总时长，默认设置为 300 秒 (5 分钟)，随着拖拽动态扩展
  const [duration, setDuration] = useState(300);

  // 多轨道数据状态
  const [tracks, setTracks] = useState<Track[]>([
    {
      id: 'track-1',
      type: 'video',
      clips: [
        { id: 'clip-1', mediaId: '1', name: 'Video_Cut_1.mp4', type: 'video', startTime: 10, duration: 30, offset: 0, color: 'linear-gradient(90deg, #4facfe, #00f2fe)' },
        { id: 'clip-2', mediaId: '1', name: 'Video_Cut_2.mp4', type: 'video', startTime: 45, duration: 40, offset: 30, color: 'linear-gradient(90deg, #4facfe, #00f2fe)' }
      ]
    },
    {
      id: 'track-2',
      type: 'audio',
      clips: [
        { id: 'clip-3', mediaId: '2', name: 'voicecraft_generated.wav', type: 'audio', startTime: 10, duration: 80, offset: 0, color: '#a18cd1' }
      ]
    },
    {
      id: 'track-3',
      type: 'subtitle',
      clips: [
        { id: 'clip-4', mediaId: '', name: 'Caption 1', type: 'subtitle', startTime: 15, duration: 15, offset: 0, color: '#f6d365' },
        { id: 'clip-5', mediaId: '', name: 'Caption 2', type: 'subtitle', startTime: 32, duration: 20, offset: 0, color: '#f6d365' }
      ]
    }
  ]);

  // 处理片段改变 (拖拽/改变大小)
  const handleClipChange = (trackId: string, clipId: string, newStartTime: number, newDuration: number) => {
    setTracks(prevTracks => prevTracks.map(track => {
      if (track.id !== trackId) return track;
      return {
        ...track,
        clips: track.clips.map(clip => {
          if (clip.id !== clipId) return clip;
          return { ...clip, startTime: Math.max(0, newStartTime), duration: Math.max(1, newDuration) };
        })
      };
    }));
    
    // 如果拖拽超出了当前总时长，扩展总时长
    if (newStartTime + newDuration > duration - 10) {
      setDuration(Math.ceil(newStartTime + newDuration + 60));
    }
  };

  // 根据当前时间找到应该播放的媒体片段
  useEffect(() => {
    let foundVideo: TrackClip | null = null;
    let foundAudio: TrackClip | null = null;

    tracks.forEach(track => {
      track.clips.forEach(clip => {
        if (currentTime >= clip.startTime && currentTime <= clip.startTime + clip.duration) {
          if (clip.type === 'video' && !foundVideo) foundVideo = clip;
          if (clip.type === 'audio' && !foundAudio) foundAudio = clip;
        }
      });
    });

    // 检查并更新当前选中的媒体以便主播放器渲染
    if (foundVideo) {
      const fv = foundVideo as TrackClip;
      if (!selectedMedia || selectedMedia.id !== fv.mediaId) {
        const media = mediaItems.find(m => m.id === fv.mediaId);
        if (media) setSelectedMedia(media);
      }
    } else if (foundAudio) {
      const fa = foundAudio as TrackClip;
      if (!selectedMedia || selectedMedia.id !== fa.mediaId) {
        const media = mediaItems.find(m => m.id === fa.mediaId);
        if (media) setSelectedMedia(media);
      }
    } else {
      // 当前时间点没有视频或音频片段，清空播放器内容
      setSelectedMedia(null);
      if (mediaRef.current) {
        mediaRef.current.pause();
      }
    }

  }, [currentTime, tracks, mediaItems]); // 移除了 isPlaying 依赖，使其在拖拽时也能实时预览

  // 全局时间更新器 (模拟播放头移动)
  useEffect(() => {
    let animationFrameId: number;
    let lastTime = performance.now();

    const updateTimeline = (time: number) => {
      if (isPlaying) {
        const delta = (time - lastTime) / 1000;
        setCurrentTime(prev => {
          const next = prev + delta;
          if (next >= duration) {
            setIsPlaying(false);
            return duration;
          }
          return next;
        });
      }
      lastTime = time;
      animationFrameId = requestAnimationFrame(updateTimeline);
    };

    if (isPlaying) {
      animationFrameId = requestAnimationFrame(updateTimeline);
    }

    return () => cancelAnimationFrame(animationFrameId);
  }, [isPlaying, duration]);

  // 添加媒体到轨道
  const handleAddMediaToTrack = (media: MediaItem, trackType: 'video' | 'audio') => {
    const targetTrack = tracks.find(t => t.type === trackType);
    if (!targetTrack) return;

    // 找到该轨道最后一个片段的结束时间
    const lastClipEndTime = targetTrack.clips.reduce((maxTime, clip) => {
      return Math.max(maxTime, clip.startTime + clip.duration);
    }, 0);

    const newClip: TrackClip = {
      id: `clip-${Date.now()}`,
      mediaId: media.id,
      name: media.name,
      type: trackType,
      startTime: lastClipEndTime,
      duration: 15, // 默认持续时间，实际应该读取媒体真实长度
      offset: 0,
      color: trackType === 'video' ? 'linear-gradient(90deg, #4facfe, #00f2fe)' : '#a18cd1'
    };

    setTracks(prevTracks => prevTracks.map(track => {
      if (track.id !== targetTrack.id) return track;
      return { ...track, clips: [...track.clips, newClip] };
    }));
  };

  // 格式化时间
  const formatTime = (timeInSeconds: number) => {
    if (isNaN(timeInSeconds)) return '00:00:00';
    const hours = Math.floor(timeInSeconds / 3600);
    const minutes = Math.floor((timeInSeconds % 3600) / 60);
    const seconds = Math.floor(timeInSeconds % 60);
    return `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
  };

  // 播放/暂停控制
  const togglePlay = () => {
    const nextIsPlaying = !isPlaying;
    setIsPlaying(nextIsPlaying);
    if (mediaRef.current) {
      if (nextIsPlaying) {
        mediaRef.current.play().catch(e => console.log("Play failed", e));
      } else {
        mediaRef.current.pause();
      }
    }
  };

  // 监听选中的媒体变化，自动同步播放状态和进度
  useEffect(() => {
    if (mediaRef.current && selectedMedia) {
      // 找到当前对应的片段以获取 offset
      let foundClip: TrackClip | null = null;
      tracks.forEach(track => {
        track.clips.forEach(clip => {
          if (clip.mediaId === selectedMedia.id && currentTime >= clip.startTime && currentTime <= clip.startTime + clip.duration) {
            foundClip = clip;
          }
        });
      });

      if (foundClip) {
        const relativeTime = (foundClip as TrackClip).offset + (currentTime - (foundClip as TrackClip).startTime);
        mediaRef.current.currentTime = relativeTime;
      }
      
      if (isPlaying) {
        mediaRef.current.play().catch(e => console.log("Auto-play failed", e));
      }
    }
  }, [selectedMedia]);

  useEffect(() => {
    const handleMouseUpGlobal = () => setIsDraggingTimeline(false);
    window.addEventListener('mouseup', handleMouseUpGlobal);
    return () => window.removeEventListener('mouseup', handleMouseUpGlobal);
  }, []);

  // 时间轴点击/拖动跳转
  const handleTimelineMove = (e: React.MouseEvent<HTMLDivElement>) => {
    if (!timelineRef.current || duration === 0) return;
    const rect = timelineRef.current.getBoundingClientRect();
    const clickX = e.clientX - rect.left;
    const percentage = Math.max(0, Math.min(1, clickX / rect.width));
    const newTime = percentage * duration;
    
    // 如果有正在播放的媒体，同步其内部时间
    if (mediaRef.current) {
      // 计算当前媒体的相对播放时间
      let foundClip: TrackClip | null = null;
      tracks.forEach(track => {
        track.clips.forEach(clip => {
          if (newTime >= clip.startTime && newTime <= clip.startTime + clip.duration) {
            foundClip = clip;
          }
        });
      });
      
      if (foundClip) {
        const relativeTime = (foundClip as TrackClip).offset + (newTime - (foundClip as TrackClip).startTime);
        mediaRef.current.currentTime = relativeTime;
      }
    }
    
    setCurrentTime(newTime);
  };

  const handleTimelineMouseDown = (e: React.MouseEvent<HTMLDivElement>) => {
    setIsDraggingTimeline(true);
    handleTimelineMove(e);
  };

  const handleTimelineMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
    if (isDraggingTimeline) {
      handleTimelineMove(e);
    }
  };

  // 剪切功能：在当前游标位置将选中的或最近的片段一分为二
  const handleSplitClip = () => {
    let targetTrack: Track | null = null;
    let targetClip: TrackClip | null = null;

    // 找到当前时间所在的片段
    for (const track of tracks) {
      for (const clip of track.clips) {
        if (currentTime > clip.startTime && currentTime < clip.startTime + clip.duration) {
          targetTrack = track;
          targetClip = clip;
          break;
        }
      }
      if (targetClip) break;
    }

    if (!targetTrack || !targetClip) {
      message.warning('当前游标位置没有可以分割的片段');
      return;
    }

    // 执行分割
    const splitPoint = currentTime;
    const firstDuration = splitPoint - targetClip.startTime;
    const secondDuration = targetClip.duration - firstDuration;
    
    const secondClip: TrackClip = {
      ...targetClip,
      id: `clip-${Date.now()}`,
      startTime: splitPoint,
      duration: secondDuration,
      offset: targetClip.offset + firstDuration
    };

    setTracks(prevTracks => prevTracks.map(track => {
      if (track.id !== targetTrack!.id) return track;
      return {
        ...track,
        clips: [
          ...track.clips.map(c => c.id === targetClip!.id ? { ...c, duration: firstDuration } : c),
          secondClip
        ]
      };
    }));

    message.success('片段已分割');
  };

  // 跳转到开头
  const handleStepBackward = () => {
    setCurrentTime(0);
    if (mediaRef.current) {
      mediaRef.current.currentTime = 0;
    }
  };

  // 跳转到结尾
  const handleStepForward = () => {
    setCurrentTime(duration);
    setIsPlaying(false);
  };

  const uploadProps: UploadProps = {
    name: 'file',
    multiple: true,
    action: '/api/v1/media-creator/upload-media', // 假设的后端接口，如果没有可以通过 mock 处理
    accept: 'video/*,audio/*',
    showUploadList: false,
    beforeUpload: (file) => {
      // 在上传前也可以进行本地预览
      const isVideo = file.type.startsWith('video/');
      const isAudio = file.type.startsWith('audio/');
      if (!isVideo && !isAudio) {
        message.error('只能上传视频或音频文件！');
        return Upload.LIST_IGNORE;
      }
      return true;
    },
    onChange(info) {
      const { status } = info.file;
      if (status !== 'uploading') {
        console.log(info.file, info.fileList);
      }
      if (status === 'done') {
        message.success(`${info.file.name} 文件上传成功.`);
        // 模拟添加到列表
        const isVideo = info.file.type?.startsWith('video/');
        setMediaItems(prev => [...prev, {
          id: Date.now().toString(),
          name: info.file.name,
          type: isVideo ? 'video' : 'audio',
          url: URL.createObjectURL(info.file.originFileObj as Blob)
        }]);
      } else if (status === 'error') {
        // 如果没有后端接口，这里会报错，但我们可以直接使用本地预览
        message.success(`${info.file.name} 文件已添加到本地.`);
        const isVideo = info.file.type?.startsWith('video/');
        if (info.file.originFileObj) {
          setMediaItems(prev => [...prev, {
            id: Date.now().toString(),
            name: info.file.name,
            type: isVideo ? 'video' : 'audio',
            url: URL.createObjectURL(info.file.originFileObj as Blob)
          }]);
        }
      }
    },
  };

  return (
    <Layout style={{ height: 'calc(100vh - 72px)', background: '#141414', color: '#fff' }}>
      {/* 侧边资源栏 */}
      <Sider width={300} style={{ background: '#1f1f1f', borderRight: '1px solid #333' }}>
        <div style={{ padding: '20px' }}>
          <h2 style={{ color: '#fff', fontSize: '18px', marginBottom: '16px' }}>Project Media</h2>
          <Upload {...uploadProps}>
            <Button block type="dashed" icon={<PlusOutlined />} style={{ background: 'transparent', color: '#aaa', borderColor: '#444', height: '40px' }}>
              Import Media
            </Button>
          </Upload>
          
          <div style={{ marginTop: '20px', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px' }}>
            {mediaItems.map(item => (
              <div 
                key={item.id} 
                onClick={() => {
                  if (item.url) {
                    setSelectedMedia(item);
                  } else {
                    message.info('该媒体暂无预览链接');
                  }
                }}
                style={{ 
                  background: '#2a2a2a', 
                  height: '80px', 
                  borderRadius: '8px', 
                  display: 'flex', 
                  flexDirection: 'column',
                  alignItems: 'center', 
                  justifyContent: 'center',
                  padding: '8px',
                  cursor: 'pointer',
                  border: selectedMedia?.id === item.id ? '1px solid #00f2fe' : '1px solid transparent',
                  transition: 'all 0.3s'
                }}
                onMouseEnter={(e) => {
                  if (selectedMedia?.id !== item.id) {
                    e.currentTarget.style.borderColor = 'rgba(0, 242, 254, 0.5)';
                  }
                }}
                onMouseLeave={(e) => {
                  if (selectedMedia?.id !== item.id) {
                    e.currentTarget.style.borderColor = 'transparent';
                  }
                }}
              >
                {item.type === 'video' ? 
                  <VideoCameraOutlined style={{ fontSize: '24px', color: '#4facfe', marginBottom: '8px' }} /> : 
                  <AudioOutlined style={{ fontSize: '24px', color: '#a18cd1', marginBottom: '8px' }} />
                }
                <span style={{ fontSize: '12px', color: '#ccc', textAlign: 'center', width: '100%', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }} title={item.name}>
                  {item.name}
                </span>
                <Button 
                  size="small" 
                  type="text" 
                  icon={<PlusOutlined />} 
                  style={{ color: '#00f2fe', marginTop: '4px', height: '20px', fontSize: '12px' }}
                  onClick={(e) => {
                    e.stopPropagation();
                    handleAddMediaToTrack(item, item.type);
                    message.success(`已添加到${item.type === 'video' ? '视频' : '音频'}轨道`);
                  }}
                >
                  添加
                </Button>
              </div>
            ))}
          </div>
        </div>
      </Sider>

      <Content style={{ display: 'flex', flexDirection: 'column' }}>
        {/* 预览区 */}
        <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', background: '#000', position: 'relative' }}>
          <div style={{ width: '60%', aspectRatio: '16/9', background: '#222', borderRadius: '8px', overflow: 'hidden', border: '1px solid #333', position: 'relative' }}>
            {selectedMedia && selectedMedia.url ? (
              selectedMedia.type === 'video' ? (
                <video 
                  ref={mediaRef as React.RefObject<HTMLVideoElement>}
                  src={selectedMedia.url} 
                  style={{ width: '100%', height: '100%', objectFit: 'contain' }}
                  controls
                  onLoadedMetadata={(e) => {
                    if (duration === 300) setDuration(Math.max(300, e.currentTarget.duration));
                  }}
                  onClick={(e) => {
                    // 如果点击的不是控制条区域，则触发全局播放/暂停
                    // 大部分浏览器点击视频区域本身会播放/暂停，但为了与全局时间轴联动，我们需要处理
                    e.preventDefault();
                  }}
                  onPlay={() => {
                    // 当用户点击原生播放按钮时，如果不处于全局播放状态，我们不强制改变全局状态
                    // 这样允许用户独立预览视频
                  }}
                />
              ) : (
                <div style={{ width: '100%', height: '100%', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', background: '#1a1a1a' }}>
                  <AudioOutlined style={{ fontSize: '64px', color: '#a18cd1', marginBottom: '24px' }} />
                  <audio 
                    ref={mediaRef as React.RefObject<HTMLAudioElement>}
                    src={selectedMedia.url} 
                    style={{ width: '80%' }}
                    controls
                    onLoadedMetadata={(e) => {
                      // 这里只在没有设置过 duration 的情况下设置，避免覆盖全局时间轴
                      if (duration === 300) setDuration(Math.max(300, e.currentTarget.duration));
                    }}
                  />
                </div>
              )
            ) : (
              <div style={{ width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', cursor: 'pointer' }} onClick={togglePlay}>
                <PlayCircleOutlined style={{ fontSize: '48px', color: '#666' }} />
              </div>
            )}
          </div>
        </div>

        {/* 时间轴控制区与轨道 */}
        <div style={{ height: '300px', background: '#1c1c1c', borderTop: '1px solid #333', padding: '16px' }}>
          
          {/* 控制条 */}
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px' }}>
            <div style={{ display: 'flex', gap: '8px' }}>
              <Tooltip title="回到开头"><Button type="text" icon={<StepBackwardOutlined />} style={{ color: '#fff' }} onClick={handleStepBackward} /></Tooltip>
              <Tooltip title={isPlaying ? "暂停" : "播放"}>
                <Button 
                  type="primary" 
                  shape="circle" 
                  icon={isPlaying ? <PauseCircleOutlined /> : <PlayCircleOutlined />} 
                  style={{ background: '#00f2fe', border: 'none' }} 
                  onClick={togglePlay}
                />
              </Tooltip>
              <Tooltip title="跳到结尾"><Button type="text" icon={<StepForwardOutlined />} style={{ color: '#fff' }} onClick={handleStepForward} /></Tooltip>
              <div style={{ width: '1px', background: '#444', margin: '0 8px' }}></div>
              <Tooltip title="裁剪/分割片段 (在游标处)"><Button type="text" icon={<ScissorOutlined />} style={{ color: '#fff' }} onClick={handleSplitClip} /></Tooltip>
            </div>
            <div style={{ color: '#00f2fe', fontFamily: 'monospace', fontSize: '16px' }}>
              {formatTime(currentTime)} / {formatTime(duration)}
            </div>
          </div>

          {/* 模拟的 Timeline UI (来自 Cutia 的设计灵感) */}
          <div 
            ref={timelineRef}
            style={{ position: 'relative', width: '100%', height: 'calc(100% - 50px)', background: '#141414', borderRadius: '8px', overflowX: 'auto', padding: '10px 0', cursor: 'pointer' }}
            onMouseDown={handleTimelineMouseDown}
            onMouseMove={handleTimelineMouseMove}
          >
            {/* 时间刻度 */}
            <div style={{ height: '24px', borderBottom: '1px solid #333', marginBottom: '8px', display: 'flex', color: '#666', fontSize: '12px', position: 'relative' }}>
              {Array.from({ length: Math.ceil(duration / 10) + 1 }).map((_, i) => (
                <div key={i} style={{ position: 'absolute', left: `${(i * 10 / duration) * 100}%` }}>
                  {i * 10}s
                </div>
              ))}
            </div>

            {/* 游标 */}
            <div style={{ 
              position: 'absolute', 
              left: `${duration > 0 ? (currentTime / duration) * 100 : 0}%`, 
              top: '10px', 
              bottom: '0', 
              width: '2px', 
              background: '#00f2fe', 
              zIndex: 10,
              pointerEvents: 'none',
              transition: isPlaying ? 'none' : 'left 0.1s'
            }}>
              <div style={{ position: 'absolute', top: '-6px', left: '-5px', width: '12px', height: '12px', background: '#00f2fe', clipPath: 'polygon(50% 100%, 0 0, 100% 0)' }}></div>
            </div>

            {/* 轨道列表渲染 */}
            <div style={{ position: 'relative', width: '100%', minHeight: '200px' }}>
              {tracks.map((track) => (
                <div 
                  key={track.id} 
                  style={{ 
                    height: track.type === 'video' ? '60px' : track.type === 'audio' ? '40px' : '30px', 
                    background: '#222', 
                    marginBottom: '8px', 
                    borderRadius: '4px', 
                    position: 'relative', 
                    display: 'flex', 
                    alignItems: 'center',
                    borderLeft: `4px solid ${track.type === 'video' ? '#00f2fe' : track.type === 'audio' ? '#a18cd1' : '#f6d365'}`
                  }}
                >
                  {/* 渲染轨道内的片段 */}
                  {track.clips.map((clip) => (
                    <Rnd
                      key={clip.id}
                      bounds="parent"
                      dragAxis="x"
                      enableResizing={{ left: true, right: true, top: false, bottom: false, topRight: false, bottomRight: false, bottomLeft: false, topLeft: false }}
                      position={{ x: (clip.startTime / duration) * (timelineRef.current?.clientWidth || 800), y: 0 }}
                      size={{ width: (clip.duration / duration) * (timelineRef.current?.clientWidth || 800), height: '100%' }}
                      onDragStop={(_e, d) => {
                        if (!timelineRef.current) return;
                        const newStartTime = (d.x / timelineRef.current.clientWidth) * duration;
                        handleClipChange(track.id, clip.id, newStartTime, clip.duration);
                      }}
                      onResizeStop={(_e, _direction, ref, _delta, position) => {
                        if (!timelineRef.current) return;
                        const newStartTime = (position.x / timelineRef.current.clientWidth) * duration;
                        const newDuration = (ref.offsetWidth / timelineRef.current.clientWidth) * duration;
                        handleClipChange(track.id, clip.id, newStartTime, newDuration);
                      }}
                      style={{ 
                        background: clip.color, 
                        borderRadius: '4px', 
                        display: 'flex', 
                        alignItems: 'center', 
                        overflow: 'hidden',
                        opacity: 0.9,
                        boxShadow: '0 2px 8px rgba(0,0,0,0.3)',
                        border: '1px solid rgba(255,255,255,0.2)'
                      }}
                    >
                      <span style={{ padding: '0 8px', fontSize: '10px', color: '#fff', fontWeight: 'bold', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                        {clip.name}
                      </span>
                    </Rnd>
                  ))}
                </div>
              ))}
            </div>
            
          </div>
        </div>
      </Content>
    </Layout>
  );
};

export default TimelineEditorView;