import React, { useState, useEffect } from 'react'
import { Layout, Card, Form, Input, Button, Typography, Space, Alert, Divider, Row, Col, Tabs, message, Select, Tag } from 'antd'
import { KeyOutlined, SaveOutlined, ApiOutlined, SettingOutlined, InfoCircleOutlined, UserOutlined, RobotOutlined, ReloadOutlined, CheckCircleOutlined } from '@ant-design/icons'
import { settingsApi } from '../services/api'
import BilibiliManager from '../components/BilibiliManager'
import './SettingsPage.css'

const { Content } = Layout
const { Title, Text, Paragraph } = Typography
const { TabPane } = Tabs

interface ProviderConfig {
  api_key?: string
  base_url?: string
  model_name?: string
  enabled?: boolean
}

interface ProviderConfigs {
  [key: string]: ProviderConfig
}

const SettingsPage: React.FC = () => {
  const [form] = Form.useForm()
  const [loading, setLoading] = useState(false)
  const [showBilibiliManager, setShowBilibiliManager] = useState(false)
  const [availableModels, setAvailableModels] = useState<any>({})
  const [currentProvider, setCurrentProvider] = useState<any>({})
  const [selectedProvider, setSelectedProvider] = useState('qwen')
  const [providerConfigs, setProviderConfigs] = useState<ProviderConfigs>({})
  const [activeTab, setActiveTab] = useState('api')

  const providerConfig = {
    qwen: {
      name: '通义千问',
      icon: <RobotOutlined />,
      color: '#1890ff',
      description: '阿里云通义千问大模型服务',
      apiKeyField: 'qwen_api_key',
      placeholder: '请输入通义千问API密钥',
      baseUrlField: 'qwen_base_url'
    },
    openai: {
      name: 'OpenAI',
      icon: <RobotOutlined />,
      color: '#52c41a',
      description: 'OpenAI GPT系列模型',
      apiKeyField: 'openai_api_key',
      placeholder: '请输入OpenAI API密钥',
      baseUrlField: 'openai_base_url'
    },
    gemini: {
      name: 'Google Gemini',
      icon: <RobotOutlined />,
      color: '#faad14',
      description: 'Google Gemini大模型',
      apiKeyField: 'gemini_api_key',
      placeholder: '请输入Gemini API密钥',
      baseUrlField: 'gemini_base_url'
    },
    siliconflow: {
      name: '硅基流动',
      icon: <RobotOutlined />,
      color: '#722ed1',
      description: '硅基流动模型服务',
      apiKeyField: 'siliconflow_api_key',
      placeholder: '请输入硅基流动API密钥',
      baseUrlField: 'siliconflow_base_url'
    },
    deepseek: {
      name: 'DeepSeek',
      icon: <RobotOutlined />,
      color: '#00b42a',
      description: 'DeepSeek大模型服务',
      apiKeyField: 'deepseek_api_key',
      placeholder: '请输入DeepSeek API密钥',
      baseUrlField: 'deepseek_base_url'
    },
    doubao: {
      name: '豆包',
      icon: <RobotOutlined />,
      color: '#ff4d4f',
      description: '字节跳动豆包大模型',
      apiKeyField: 'doubao_api_key',
      placeholder: '请输入豆包API密钥',
      baseUrlField: 'doubao_base_url'
    },
    nano_banana: {
      name: 'Nano Banana',
      icon: <RobotOutlined />,
      color: '#eb2f96',
      description: 'Nano Banana AI模型服务',
      apiKeyField: 'nano_banana_api_key',
      placeholder: '请输入Nano Banana API密钥',
      baseUrlField: 'nano_banana_base_url'
    },
    volcengine: {
      name: '火山引擎',
      icon: <RobotOutlined />,
      color: '#ff6b00',
      description: '火山引擎大模型服务',
      apiKeyField: 'volcengine_api_key',
      placeholder: '请输入火山引擎API密钥',
      baseUrlField: 'volcengine_base_url'
    }
  }

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    try {
      const [settings, models, provider, providerConfigs] = await Promise.all([
        settingsApi.getSettings(),
        settingsApi.getAvailableModels(),
        settingsApi.getCurrentProvider(),
        settingsApi.getAllProviderConfigs()
      ])
      
      setAvailableModels(models)
      setCurrentProvider(provider)
      setSelectedProvider(settings.llm_provider || 'qwen')
      setProviderConfigs(providerConfigs.providers || {})
      
      form.setFieldsValue(settings)
    } catch (error) {
      console.error('加载数据失败:', error)
    }
  }

  const handleSaveProviderConfig = async (provider: string) => {
    try {
      setLoading(true)
      const config = providerConfigs[provider] || {}
      await settingsApi.saveProviderConfig(provider, config)
      message.success(`${providerConfig[provider as keyof typeof providerConfig].name} 配置保存成功！`)
      await loadData()
    } catch (error: any) {
      message.error('保存配置失败: ' + (error.message || '未知错误'))
    } finally {
      setLoading(false)
    }
  }

  const handleSetActiveProvider = async (provider: string) => {
    try {
      setLoading(true)
      const config = providerConfigs[provider] || {}
      if (!config.api_key) {
        message.warning('请先配置该提供商的API密钥')
        return
      }
      
      await settingsApi.updateSettings({
        llm_provider: provider,
        model_name: config.model_name
      })
      
      message.success(`已切换到 ${providerConfig[provider as keyof typeof providerConfig].name}`)
      setSelectedProvider(provider)
      await loadData()
    } catch (error: any) {
      message.error('切换提供商失败: ' + (error.message || '未知错误'))
    } finally {
      setLoading(false)
    }
  }

  const handleProviderConfigChange = (provider: string, field: string, value: any) => {
    setProviderConfigs(prev => ({
      ...prev,
      [provider]: {
        ...prev[provider],
        [field]: value
      }
    }))
  }

  const handleTestProviderConnection = async (provider: string) => {
    const config = providerConfigs[provider] || {}
    if (!config.api_key || !config.model_name) {
      message.error('请先配置API密钥和模型')
      return
    }

    try {
      setLoading(true)
      const result = await settingsApi.testApiKey(provider, config.api_key, config.model_name, config.base_url)
      if (result.success) {
        message.success('API连接测试成功！')
      } else {
        message.error('API连接测试失败: ' + (result.error || '未知错误'))
      }
    } catch (error: any) {
      message.error('测试失败: ' + (error.message || '未知错误'))
    } finally {
      setLoading(false)
    }
  }

  const handleFetchModels = async (provider: string) => {
    const config = providerConfigs[provider] || {}
    if (!config.api_key) {
      message.error('请先输入API密钥')
      return
    }

    try {
      setLoading(true)
      const models = await settingsApi.fetchModels(provider, config.api_key, config.base_url)
      if (models && models.length > 0) {
        setAvailableModels((prev: any) => ({
          ...prev,
          [provider]: models
        }))
        message.success(`成功获取 ${models.length} 个模型！`)
      } else {
        message.warning('未能获取到可用的模型列表')
      }
    } catch (error: any) {
      message.error('获取模型列表失败: ' + (error.message || '未知错误'))
    } finally {
      setLoading(false)
    }
  }

  const renderProviderCard = (provider: string) => {
    const config = providerConfig[provider as keyof typeof providerConfig]
    const providerSettings = providerConfigs[provider] || {}
    const isActive = selectedProvider === provider
    const hasConfig = providerSettings.api_key && providerSettings.api_key.length > 0

    return (
      <Card
        key={provider}
        title={
          <Space>
            <span style={{ color: config.color }}>{config.icon}</span>
            <span>{config.name}</span>
            {isActive && <Tag color="blue">当前使用</Tag>}
            {hasConfig && <Tag color="green">已配置</Tag>}
          </Space>
        }
        className="provider-card"
        extra={
          <Space>
            {!isActive && hasConfig && (
              <Button
                type="primary"
                size="small"
                icon={<CheckCircleOutlined />}
                onClick={() => handleSetActiveProvider(provider)}
                loading={loading}
              >
                设为默认
              </Button>
            )}
          </Space>
        }
      >
        <Form layout="vertical">
          <Form.Item label={`${config.name} API Key`} className="form-item">
            <Input.Password
              placeholder={config.placeholder}
              prefix={<KeyOutlined />}
              value={providerSettings.api_key || ''}
              onChange={(e) => handleProviderConfigChange(provider, 'api_key', e.target.value)}
              className="settings-input"
            />
          </Form.Item>

          <Form.Item label={`${config.name} BASE URL`} className="form-item">
            <Input
              placeholder={`请输入${config.name}的BASE URL`}
              prefix={<ApiOutlined />}
              value={providerSettings.base_url || ''}
              onChange={(e) => handleProviderConfigChange(provider, 'base_url', e.target.value)}
              className="settings-input"
            />
          </Form.Item>

          <Form.Item label="选择模型" className="form-item">
            <Select
              placeholder="请选择模型"
              showSearch
              value={providerSettings.model_name}
              onChange={(value) => handleProviderConfigChange(provider, 'model_name', value)}
              filterOption={(input, option) =>
                String(option?.value ?? '').toLowerCase().includes(input.toLowerCase())
              }
              dropdownStyle={{
                backgroundColor: 'rgba(30, 30, 30, 0.9)',
                backdropFilter: 'blur(20px)',
                border: '1px solid rgba(255, 255, 255, 0.1)'
              }}
              className="settings-select"
            >
              {availableModels[provider]?.map((model: any) => (
                <Select.Option key={model.name} value={model.name}>
                  <Space>
                    <span>{model.display_name}</span>
                    <Tag>最大{model.max_tokens} tokens</Tag>
                  </Space>
                </Select.Option>
              ))}
            </Select>
          </Form.Item>

          <Form.Item className="form-item">
            <Space>
              <Button
                type="default"
                icon={<ReloadOutlined />}
                onClick={() => handleFetchModels(provider)}
                loading={loading}
                className="test-button"
              >
                获取模型
              </Button>
              <Button
                type="default"
                icon={<ApiOutlined />}
                onClick={() => handleTestProviderConnection(provider)}
                loading={loading}
                className="test-button"
              >
                测试连接
              </Button>
              <Button
                type="primary"
                icon={<SaveOutlined />}
                onClick={() => handleSaveProviderConfig(provider)}
                loading={loading}
                className="save-button"
              >
                保存配置
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Card>
    )
  }

  return (
    <Content className="settings-page">
      <div className="settings-container">
        <Title level={2} className="settings-title">
          <SettingOutlined /> 系统设置
        </Title>
        
        <Tabs activeKey={activeTab} onChange={setActiveTab} className="settings-tabs">
          <TabPane tab="多模型供应商配置" key="api">
            <Card title="多模型供应商配置" className="settings-card">
              <Alert
                message="多模型提供商支持"
                description="系统现在支持多个AI模型提供商，您可以同时配置多个供应商，并选择一个作为默认使用。"
                type="info"
                showIcon
                className="settings-alert"
              />
              
              {currentProvider.available && (
                <Alert
                  message={`当前使用: ${currentProvider.display_name} - ${currentProvider.model}`}
                  type="success"
                  showIcon
                  style={{ marginBottom: 24, marginTop: 16 }}
                />
              )}
              
              <Divider />
              
              <Space direction="vertical" size="large" style={{ width: '100%' }}>
                {Object.keys(providerConfig).map(provider => renderProviderCard(provider))}
              </Space>
            </Card>
          </TabPane>

          <TabPane tab="其他设置" key="other">
            <Card title="其他设置" className="settings-card">
              <Form
                form={form}
                layout="vertical"
                className="settings-form"
                initialValues={{
                  chunk_size: 5000,
                  min_score_threshold: 0.7,
                  max_clips_per_collection: 5
                }}
              >
                <Title level={4} className="section-title">处理参数配置</Title>
                
                <Row gutter={16}>
                  <Col span={12}>
                    <Form.Item
                      label="文本分块大小"
                      name="chunk_size"
                      className="form-item"
                    >
                      <Input 
                        type="number" 
                        placeholder="5000" 
                        addonAfter="字符" 
                        className="settings-input"
                      />
                    </Form.Item>
                  </Col>
                  <Col span={12}>
                    <Form.Item
                      label="最低评分阈值"
                      name="min_score_threshold"
                      className="form-item"
                    >
                      <Input 
                        type="number" 
                        step="0.1" 
                        min="0" 
                        max="1" 
                        placeholder="0.7" 
                        className="settings-input"
                      />
                    </Form.Item>
                  </Col>
                </Row>

                <Row gutter={16}>
                  <Col span={12}>
                    <Form.Item
                      label="每个合集最大切片数"
                      name="max_clips_per_collection"
                      className="form-item"
                    >
                      <Input 
                        type="number" 
                        placeholder="5" 
                        addonAfter="个" 
                        className="settings-input"
                      />
                    </Form.Item>
                  </Col>
                </Row>

                <Form.Item className="form-item">
                  <Button
                    type="primary"
                    htmlType="submit"
                    icon={<SaveOutlined />}
                    size="large"
                    className="save-button"
                    loading={loading}
                    onClick={async () => {
                      try {
                        setLoading(true)
                        const values = await form.validateFields()
                        await settingsApi.updateSettings(values)
                        message.success('配置保存成功！')
                        await loadData()
                      } catch (error: any) {
                        message.error('保存失败: ' + (error.message || '未知错误'))
                      } finally {
                        setLoading(false)
                      }
                    }}
                  >
                    保存配置
                  </Button>
                </Form.Item>
              </Form>
            </Card>

            <Card title="使用说明" className="settings-card">
              <Space direction="vertical" size="large" className="instructions-space">
                <div className="instruction-item">
                  <Title level={5} className="instruction-title">
                    <InfoCircleOutlined /> 1. 配置多个模型供应商
                  </Title>
                  <Paragraph className="instruction-text">
                    您可以同时配置多个AI模型提供商：
                    <br />• <Text strong>通义千问</Text>：访问阿里云控制台获取API密钥
                    <br />• <Text strong>OpenAI</Text>：访问 platform.openai.com 获取API密钥
                    <br />• <Text strong>Google Gemini</Text>：访问 ai.google.dev 获取API密钥
                    <br />• <Text strong>硅基流动</Text>：访问 docs.siliconflow.cn 获取API密钥
                    <br />• 以及更多其他供应商...
                  </Paragraph>
                </div>
                
                <div className="instruction-item">
                  <Title level={5} className="instruction-title">
                    <InfoCircleOutlined /> 2. 选择默认供应商
                  </Title>
                  <Paragraph className="instruction-text">
                    配置好多个供应商后，您可以点击"设为默认"按钮，将某个供应商设置为系统默认使用的提供商。
                  </Paragraph>
                </div>
                
                <div className="instruction-item">
                  <Title level={5} className="instruction-title">
                    <InfoCircleOutlined /> 3. 配置参数说明
                  </Title>
                  <Paragraph className="instruction-text">
                    • <Text strong>文本分块大小</Text>：影响处理速度和精度，建议5000字符<br />
                    • <Text strong>评分阈值</Text>：只有高于此分数的片段才会被保留<br />
                    • <Text strong>合集切片数</Text>：控制每个主题合集包含的片段数量
                  </Paragraph>
                </div>
              </Space>
            </Card>
          </TabPane>

          <TabPane tab="B站管理" key="bilibili">
            <Card title="B站账号管理" className="settings-card">
              <div style={{ textAlign: 'center', padding: '40px 20px' }}>
                <div style={{ marginBottom: '24px' }}>
                  <UserOutlined style={{ fontSize: '48px', color: '#1890ff', marginBottom: '16px' }} />
                  <Title level={3} style={{ color: '#ffffff', margin: '0 0 8px 0' }}>
                    B站账号管理
                  </Title>
                  <Text type="secondary" style={{ color: '#b0b0b0', fontSize: '16px' }}>
                    管理您的B站账号，支持多账号切换和快速投稿
                  </Text>
                </div>
                
                <Space size="large">
                  <Button
                    type="primary"
                    size="large"
                    icon={<UserOutlined />}
                    onClick={() => message.info('开发中，敬请期待', 3)}
                    style={{
                      borderRadius: '8px',
                      background: 'linear-gradient(45deg, #1890ff, #36cfc9)',
                      border: 'none',
                      fontWeight: 500,
                      height: '48px',
                      padding: '0 32px',
                      fontSize: '16px'
                    }}
                  >
                    管理B站账号
                  </Button>
                </Space>
              </div>
            </Card>
          </TabPane>
        </Tabs>

        <BilibiliManager
          visible={showBilibiliManager}
          onClose={() => setShowBilibiliManager(false)}
          onUploadSuccess={() => {
            message.success('操作成功')
          }}
        />
      </div>
    </Content>
  )
}

export default SettingsPage