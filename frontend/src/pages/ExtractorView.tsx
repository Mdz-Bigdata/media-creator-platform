import React, { useState } from 'react';
import { Input, Button, Card, Tag, Spin, Typography, message, Divider, Space } from 'antd';
import { YoutubeOutlined, VideoCameraOutlined, AudioOutlined, EditOutlined, ThunderboltOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';

const { Title, Text, Paragraph } = Typography;

interface ExtractedData {
  title: string;
  description: string;
  thumbnail: string;
  duration: number; // Changed from 'int' to 'number' for TypeScript correctness
  tags: string[];
  text_content: string;
}

const ExtractorView: React.FC = () => {
  const navigate = useNavigate();
  const [url, setUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [data, setData] = useState<ExtractedData | null>(null);
  const [generatingType, setGeneratingType] = useState<string | null>(null);
  const [generatedResult, setGeneratedResult] = useState<{type: string, content: string} | null>(null);

  const handleExtract = async () => {
    if (!url) {
      message.warning('请输入视频链接');
      return;
    }
    
    setLoading(true);
    setData(null);
    setGeneratedResult(null);
    try {
      const response = await axios.post('/api/v1/media-creator/video/extract', {
        url,
        platform: 'auto'
      });
      setData(response.data);
      message.success('提取成功！');
    } catch (error) {
      message.error('提取失败，请检查链接或网络');
    } finally {
      setLoading(false);
    }
  };

  const handleGenerate = async (type: string) => {
    if (type === 'video') {
      navigate('/editor');
      return;
    }
    if (!data?.tags) return;
    setGeneratingType(type);
    try {
      const response = await axios.post('/api/v1/media-creator/content/generate', {
        type,
        tags: data.tags,
        title: data.title,
        description: data.description,
        text_content: data.text_content
      });
      setGeneratedResult({ type, content: response.data.content });
      message.success('二次创作成功！');
    } catch (error) {
      message.error('生成失败');
    } finally {
      setGeneratingType(null);
    }
  };

  return (
    <div style={{ padding: '40px', maxWidth: '1200px', margin: '0 auto', color: '#fff' }}>
      <div style={{ textAlign: 'center', marginBottom: '40px' }}>
        <Title level={1} style={{ 
          color: '#fff', 
          background: 'linear-gradient(90deg, #00f2fe, #4facfe)', 
          WebkitBackgroundClip: 'text', 
          WebkitTextFillColor: 'transparent',
          marginBottom: 0
        }}>
          全平台素材提取与AI创作中心
        </Title>
        <Text style={{ color: '#888', fontSize: '16px' }}>
          支持抖音、快手、B站、YouTube、小红书 一键提取视频、核心文案与智能标签
        </Text>
      </div>

      <Card 
        bordered={false}
        style={{
          background: 'rgba(255, 255, 255, 0.05)',
          backdropFilter: 'blur(20px)',
          borderRadius: '16px',
          boxShadow: '0 8px 32px 0 rgba(0, 0, 0, 0.3)',
          border: '1px solid rgba(255, 255, 255, 0.1)',
          marginBottom: '24px'
        }}
        bodyStyle={{ padding: '32px' }}
      >
        <Input.Search
          placeholder="在此粘贴任意平台视频链接..."
          allowClear
          enterButton={
            <Button type="primary" style={{ background: 'linear-gradient(90deg, #00C9FF 0%, #92FE9D 100%)', border: 'none', width: '120px', fontSize: '16px', height: '100%' }}>
              智能提取 <ThunderboltOutlined />
            </Button>
          }
          size="large"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          onSearch={handleExtract}
          style={{ padding: '8px 0', borderRadius: '12px' }}
          className="extractor-input"
        />
      </Card>

      {loading && (
        <div style={{ textAlign: 'center', padding: '100px 0' }}>
          <Spin size="large" tip={<span style={{color:'#00f2fe'}}>AI引擎正在高速解析音频、视频与字幕...</span>} />
        </div>
      )}

      {data && !loading && (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '24px', animation: 'fadeIn 0.5s ease' }}>
          {/* 左侧：提取结果 */}
          <Card
            bordered={false}
            title={<span style={{ color: '#fff' }}><YoutubeOutlined /> 提取视频信息</span>}
            style={{
              background: 'rgba(255, 255, 255, 0.02)',
              borderRadius: '16px',
              border: '1px solid rgba(255, 255, 255, 0.05)'
            }}
            headStyle={{ borderBottom: '1px solid rgba(255, 255, 255, 0.1)' }}
          >
            {data.thumbnail && (
              <img src={data.thumbnail} alt="cover" style={{ width: '100%', borderRadius: '8px', marginBottom: '16px', maxHeight: '250px', objectFit: 'cover' }} />
            )}
            <Title level={4} style={{ color: '#00f2fe', marginTop: 0 }}>{data.title}</Title>
            
            <div style={{ marginBottom: '16px' }}>
              <Text strong style={{ color: '#aaa' }}>AI核心标签：</Text>
              <div style={{ marginTop: '8px' }}>
                {data.tags.map(tag => (
                  <Tag color="cyan" key={tag} style={{ padding: '4px 12px', fontSize: '14px', borderRadius: '12px', marginBottom: '8px' }}>
                    {tag}
                  </Tag>
                ))}
              </div>
            </div>

            <Divider style={{ borderColor: 'rgba(255, 255, 255, 0.1)' }} />
            
            <div style={{ maxHeight: '200px', overflowY: 'auto', paddingRight: '8px' }}>
              <Text strong style={{ color: '#aaa' }}>提取语音/文案全文：</Text>
              <Paragraph style={{ color: '#ddd', marginTop: '8px', lineHeight: '1.8' }}>
                {data.text_content || '未解析到相关文案。'}
              </Paragraph>
            </div>
          </Card>

          {/* 右侧：二次创作 */}
          <Card
            bordered={false}
            title={<span style={{ color: '#fff' }}><EditOutlined /> 二次创作引擎</span>}
            style={{
              background: 'rgba(255, 255, 255, 0.02)',
              borderRadius: '16px',
              border: '1px solid rgba(255, 255, 255, 0.05)'
            }}
            headStyle={{ borderBottom: '1px solid rgba(255, 255, 255, 0.1)' }}
          >
            <Text style={{ color: '#aaa', display: 'block', marginBottom: '24px' }}>
              基于上述 AI 核心标签及原文意思，一键生成颠覆性的全新多模态内容。
            </Text>
            
            <Space direction="vertical" style={{ width: '100%' }} size="large">
              <Button 
                block 
                size="large" 
                icon={<EditOutlined />} 
                loading={generatingType === 'text'}
                onClick={() => handleGenerate('text')}
                style={{ background: 'rgba(255, 255, 255, 0.1)', color: '#fff', border: '1px solid #00f2fe' }}
              >
                生成全新爆款文案 (利用 AI 重写)
              </Button>
              <Button 
                block 
                size="large" 
                icon={<AudioOutlined />} 
                loading={generatingType === 'audio'}
                onClick={() => handleGenerate('audio')}
                style={{ background: 'rgba(255, 255, 255, 0.1)', color: '#fff', border: '1px solid #a18cd1' }}
              >
                VoiceCraft 逼真配音 (基于新生文案)
              </Button>
              <Button 
                block 
                size="large" 
                icon={<VideoCameraOutlined />} 
                loading={generatingType === 'video'}
                onClick={() => handleGenerate('video')}
                style={{ background: 'linear-gradient(120deg, #a1c4fd 0%, #c2e9fb 100%)', color: '#333', border: 'none', fontWeight: 'bold' }}
              >
                Cutia / AIcut 一键混剪合成新视频
              </Button>
            </Space>

            {generatedResult && (
              <div style={{ marginTop: '32px', padding: '16px', background: 'rgba(0, 242, 254, 0.1)', borderRadius: '12px', border: '1px solid rgba(0, 242, 254, 0.3)' }}>
                <Text strong style={{ color: '#00f2fe' }}>生成结果 ({generatedResult.type})：</Text>
                <div style={{ marginTop: '12px', color: '#fff' }}>
                  {generatedResult.type === 'text' ? (
                    <Paragraph style={{ color: '#fff', whiteSpace: 'pre-wrap' }}>{generatedResult.content}</Paragraph>
                  ) : generatedResult.type === 'audio' ? (
                    <audio controls src={generatedResult.content} style={{ width: '100%' }} />
                  ) : (
                    <video controls src={generatedResult.content} style={{ width: '100%', borderRadius: '8px' }} />
                  )}
                </div>
              </div>
            )}
          </Card>
        </div>
      )}
    </div>
  );
};

export default ExtractorView;
