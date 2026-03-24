import React, { useState, useEffect } from 'react'
import { Layout, Typography, Button, Table, Tag, Space, message, Popconfirm, Form, Input, Tabs, Row, Col, Tooltip, Progress, Descriptions, Alert, Modal, Card, Statistic } from 'antd'
import { PlusOutlined, DeleteOutlined, UserOutlined, CheckCircleOutlined, CloseCircleOutlined, QuestionCircleOutlined, ReloadOutlined, EyeOutlined, RedoOutlined, StopOutlined, ExclamationCircleOutlined, ClockCircleOutlined, PlayCircleOutlined } from '@ant-design/icons'
import { uploadApi, BilibiliAccount, BILIBILI_PARTITIONS, UploadRecord } from '../services/uploadApi'
import '../components/BilibiliManager.css'

const { TextArea } = Input
const { Text, Title } = Typography
const { TabPane } = Tabs

const BilibiliManagerPage: React.FC = () => {
  const [activeTab, setActiveTab] = useState('accounts')
  const [accounts, setAccounts] = useState<BilibiliAccount[]>([])
  const [loading, setLoading] = useState(false)
  const [showAddAccount, setShowAddAccount] = useState(false)
  const [cookieForm] = Form.useForm()
  
  // 投稿状态相关状态
  const [uploadRecords, setUploadRecords] = useState<UploadRecord[]>([])
  const [recordsLoading, setRecordsLoading] = useState(false)
  const [selectedRecord, setSelectedRecord] = useState<UploadRecord | null>(null)
  const [detailModalVisible, setDetailModalVisible] = useState(false)

  // 获取账号列表
  const fetchAccounts = async () => {
    try {
      setLoading(true)
      const data = await uploadApi.getAccounts()
      setAccounts(data)
    } catch (error: any) {
      message.error('获取账号列表失败: ' + (error.message || '未知错误'))
    } finally {
      setLoading(false)
    }
  }

  // 获取投稿记录
  const fetchUploadRecords = async () => {
    try {
      setRecordsLoading(true)
      const data = await uploadApi.getUploadRecords()
      setUploadRecords(data)
    } catch (error: any) {
      message.error('获取投稿记录失败: ' + (error.message || '未知错误'))
    } finally {
      setRecordsLoading(false)
    }
  }

  // 重试投稿
  const handleRetry = async (recordId: string | number) => {
    try {
      await uploadApi.retryUpload(recordId)
      message.success('重试任务已提交')
      fetchUploadRecords()
    } catch (error: any) {
      message.error('重试失败: ' + (error.message || '未知错误'))
    }
  }

  // 取消投稿
  const handleCancel = async (recordId: string | number) => {
    try {
      await uploadApi.cancelUpload(recordId)
      message.success('任务已取消')
      fetchUploadRecords()
    } catch (error: any) {
      message.error('取消失败: ' + (error.message || '未知错误'))
    }
  }

  // 删除投稿
  const handleDelete = async (recordId: string | number) => {
    try {
      await uploadApi.deleteUpload(recordId)
      message.success('任务已删除')
      fetchUploadRecords()
    } catch (error: any) {
      message.error('删除失败: ' + (error.message || '未知错误'))
    }
  }

  // 查看详情
  const handleViewDetail = (record: UploadRecord) => {
    setSelectedRecord(record)
    setDetailModalVisible(true)
  }

  useEffect(() => {
    fetchAccounts()
    fetchUploadRecords()
  }, [])

  // Cookie导入登录
  const handleCookieLogin = async (values: any) => {
    try {
      setLoading(true)
      
      // 解析Cookie字符串
      const cookieStr = values.cookies.trim()
      const cookies: Record<string, string> = {}
      
      cookieStr.split(';').forEach((cookie: string) => {
        const trimmedCookie = cookie.trim()
        const equalIndex = trimmedCookie.indexOf('=')
        if (equalIndex > 0) {
          const key = trimmedCookie.substring(0, equalIndex).trim()
          const value = trimmedCookie.substring(equalIndex + 1).trim()
          if (key && value) {
            cookies[key] = value
          }
        }
      })
      
      if (Object.keys(cookies).length === 0) {
        message.error('Cookie格式不正确，请检查输入')
        return
      }
      
      await uploadApi.cookieLogin(cookies, values.nickname)
      message.success('账号添加成功！')
      setShowAddAccount(false)
      cookieForm.resetFields()
      fetchAccounts()
    } catch (error: any) {
      message.error('添加账号失败: ' + (error.message || '未知错误'))
    } finally {
      setLoading(false)
    }
  }

  // 删除账号
  const handleDeleteAccount = async (accountId: string) => {
    try {
      await uploadApi.deleteAccount(accountId)
      message.success('账号删除成功')
      fetchAccounts()
    } catch (error: any) {
      message.error('删除账号失败: ' + (error.message || '未知错误'))
    }
  }

  // 获取状态标签
  const getStatusTag = (status: string) => {
    const statusConfig = {
      pending: { color: 'default', icon: <ClockCircleOutlined />, text: '等待中' },
      processing: { color: 'processing', icon: <PlayCircleOutlined />, text: '处理中' },
      success: { color: 'success', icon: <CheckCircleOutlined />, text: '成功' },
      completed: { color: 'success', icon: <CheckCircleOutlined />, text: '完成' },
      failed: { color: 'error', icon: <ExclamationCircleOutlined />, text: '失败' },
      cancelled: { color: 'default', icon: <StopOutlined />, text: '已取消' }
    }
    
    const config = statusConfig[status as keyof typeof statusConfig] || statusConfig.pending
    return (
      <Tag color={config.color} icon={config.icon}>
        {config.text}
      </Tag>
    )
  }

  // 获取分区名称
  const getPartitionName = (partitionId: number) => {
    const partition = BILIBILI_PARTITIONS.find(p => p.id === partitionId)
    return partition ? partition.name : `分区${partitionId}`
  }

  // 格式化文件大小
  const formatFileSize = (bytes?: number) => {
    if (!bytes) return '-'
    const sizes = ['B', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(1024))
    return `${(bytes / Math.pow(1024, i)).toFixed(1)} ${sizes[i]}`
  }

  // 格式化时长
  const formatDuration = (seconds?: number) => {
    if (!seconds) return '-'
    const hours = Math.floor(seconds / 3600)
    const minutes = Math.floor((seconds % 3600) / 60)
    const secs = seconds % 60
    
    if (hours > 0) {
      return `${hours}小时${minutes}分钟`
    } else if (minutes > 0) {
      return `${minutes}分钟${secs}秒`
    } else {
      return `${secs}秒`
    }
  }

  // 获取统计信息
  const getStatistics = () => {
    const total = uploadRecords.length
    const success = uploadRecords.filter(r => r.status === 'success' || r.status === 'completed').length
    const failed = uploadRecords.filter(r => r.status === 'failed').length
    const processing = uploadRecords.filter(r => r.status === 'processing').length
    const pending = uploadRecords.filter(r => r.status === 'pending').length
    
    return { total, success, failed, processing, pending }
  }

  // Cookie获取指南内容
  const cookieGuideContent = (
    <div style={{ maxWidth: 300 }}>
      <div style={{ marginBottom: 8, fontWeight: 'bold' }}>Cookie获取步骤：</div>
      <ol style={{ margin: 0, paddingLeft: 16 }}>
        <li>打开B站网站并登录</li>
        <li>按F12打开开发者工具</li>
        <li>点击Network标签页</li>
        <li>刷新页面</li>
        <li>找到任意请求，点击查看</li>
        <li>在Request Headers中找到Cookie字段</li>
        <li>复制Cookie的值（不包含"Cookie: "前缀）</li>
      </ol>
    </div>
  )

  // 账号管理表格列
  const accountColumns = [
    {
      title: '昵称',
      dataIndex: 'nickname',
      key: 'nickname',
      render: (nickname: string, record: BilibiliAccount) => (
        <Space>
          <UserOutlined />
          <span>{nickname || record.username}</span>
        </Space>
      ),
    },
    {
      title: '用户名',
      dataIndex: 'username',
      key: 'username',
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => (
        <Tag color={status === 'active' ? 'green' : 'red'} icon={status === 'active' ? <CheckCircleOutlined /> : <CloseCircleOutlined />}>
          {status === 'active' ? '正常' : '异常'}
        </Tag>
      ),
    },
    {
      title: '操作',
      key: 'action',
      render: (_: any, record: BilibiliAccount) => (
        <Popconfirm
          title="确定要删除这个账号吗？"
          description="删除后将无法恢复，请谨慎操作。"
          onConfirm={() => handleDeleteAccount(record.id)}
          okText="确定"
          cancelText="取消"
        >
          <Button type="text" danger icon={<DeleteOutlined />} size="small">
            删除
          </Button>
        </Popconfirm>
      ),
    },
  ]

  // 投稿状态表格列
  const uploadStatusColumns = [
    {
      title: '任务ID',
      dataIndex: 'id',
      key: 'id',
      width: 80,
      render: (id: string | number) => <Text code>{id}</Text>
    },
    {
      title: '标题',
      dataIndex: 'title',
      key: 'title',
      ellipsis: true
    },
    {
      title: '账号',
      dataIndex: 'account_nickname',
      key: 'account_nickname',
      render: (nickname: string, record: UploadRecord) => (
        <span>{nickname || record.account_username}</span>
      )
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (status: string) => getStatusTag(status)
    },
    {
      title: '进度',
      dataIndex: 'progress',
      key: 'progress',
      width: 120,
      render: (progress: number, record: UploadRecord) => {
        if (record.status === 'success' || record.status === 'completed') {
          return <Progress percent={progress} size="small" status="success" />
        } else if (record.status === 'failed') {
          return <Progress percent={progress} size="small" status="exception" />
        } else if (record.status === 'processing') {
          return <Progress percent={progress} size="small" status="active" />
        } else {
          return <Progress percent={progress} size="small" />
        }
      }
    },
    {
      title: '文件大小',
      dataIndex: 'file_size',
      key: 'file_size',
      width: 100,
      render: (fileSize: number) => <span>{formatFileSize(fileSize)}</span>
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      width: 150,
      render: (date: string) => <span>{new Date(date).toLocaleString()}</span>
    },
    {
      title: '操作',
      key: 'actions',
      width: 200,
      render: (_: any, record: UploadRecord) => (
        <Space size="small">
          <Button 
            type="link" 
            icon={<EyeOutlined />} 
            onClick={() => handleViewDetail(record)}
            size="small"
          >
            详情
          </Button>
          {record.status === 'failed' && (
            <Popconfirm
              title="确定要重试这个投稿任务吗？"
              onConfirm={() => handleRetry(record.id)}
              okText="确定"
              cancelText="取消"
            >
              <Button 
                type="link" 
                icon={<RedoOutlined />} 
                size="small"
              >
                重试
              </Button>
            </Popconfirm>
          )}
          {(record.status === 'pending' || record.status === 'processing') && (
            <Popconfirm
              title="确定要取消这个投稿任务吗？"
              onConfirm={() => handleCancel(record.id)}
              okText="确定"
              cancelText="取消"
            >
              <Button 
                type="link" 
                icon={<StopOutlined />} 
                danger
                size="small"
              >
                取消
              </Button>
            </Popconfirm>
          )}
          {(record.status === 'success' || record.status === 'completed' || record.status === 'failed' || record.status === 'cancelled') && (
            <Popconfirm
              title="确定要删除这个投稿任务吗？删除后无法恢复。"
              onConfirm={() => handleDelete(record.id)}
              okText="确定"
              cancelText="取消"
            >
              <Button 
                type="link" 
                icon={<DeleteOutlined />} 
                danger
                size="small"
              >
                删除
              </Button>
            </Popconfirm>
          )}
        </Space>
      )
    }
  ]

  return (
    <Layout style={{ minHeight: '100vh', background: 'transparent' }}>
      <div style={{ maxWidth: '1400px', margin: '0 auto', padding: '40px 24px' }}>
        <div style={{ marginBottom: '32px' }}>
          <Title 
            level={2} 
            style={{ 
              margin: 0,
              color: '#ffffff',
              fontSize: '28px',
              fontWeight: 600,
              background: 'linear-gradient(135deg, #ffffff 0%, #cccccc 100%)',
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent',
              backgroundClip: 'text'
            }}
          >
            B站管理中心
          </Title>
        </div>

        <Card 
          style={{ 
            background: 'rgba(26, 26, 46, 0.8)',
            backdropFilter: 'blur(20px)',
            borderRadius: '16px',
            border: '1px solid rgba(79, 172, 254, 0.2)',
            boxShadow: '0 8px 32px rgba(0, 0, 0, 0.3), 0 0 0 1px rgba(255, 255, 255, 0.05)'
          }}
        >
          <Tabs activeKey={activeTab} onChange={setActiveTab}>
            {/* 账号管理标签页 */}
            <TabPane 
              tab={
                <span>
                  <UserOutlined />
                  账号管理
                </span>
              } 
              key="accounts"
            >
              <div style={{ marginBottom: 16 }}>
                <Button 
                  type="primary" 
                  icon={<PlusOutlined />} 
                  onClick={() => setShowAddAccount(true)}
                >
                  添加账号
                </Button>
              </div>

              <Table
                columns={accountColumns}
                dataSource={accounts}
                rowKey="id"
                loading={loading}
                pagination={false}
                size="small"
              />
            </TabPane>

            {/* 投稿状态标签页 */}
            <TabPane 
              tab={
                <span>
                  <ReloadOutlined />
                  投稿状态
                </span>
              } 
              key="status"
            >
              <div style={{ marginBottom: 16, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <h3 style={{ margin: 0, color: '#ffffff' }}>投稿任务状态</h3>
                <Button 
                  type="primary" 
                  icon={<ReloadOutlined />} 
                  onClick={fetchUploadRecords}
                  loading={recordsLoading}
                >
                  刷新
                </Button>
              </div>

              {/* 统计信息 */}
              {(() => {
                const stats = getStatistics()
                return (
                  <Row gutter={16} style={{ marginBottom: 24 }}>
                    <Col span={6}>
                      <Statistic 
                        title="总任务数" 
                        value={stats.total} 
                        valueStyle={{ color: '#1890ff' }}
                      />
                    </Col>
                    <Col span={6}>
                      <Statistic 
                        title="成功" 
                        value={stats.success} 
                        valueStyle={{ color: '#52c41a' }}
                      />
                    </Col>
                    <Col span={6}>
                      <Statistic 
                        title="处理中" 
                        value={stats.processing + stats.pending} 
                        valueStyle={{ color: '#1890ff' }}
                      />
                    </Col>
                    <Col span={6}>
                      <Statistic 
                        title="失败" 
                        value={stats.failed} 
                        valueStyle={{ color: '#ff4d4f' }}
                      />
                    </Col>
                  </Row>
                )
              })()}

              <Table
                columns={uploadStatusColumns}
                dataSource={uploadRecords}
                rowKey="id"
                loading={recordsLoading}
                pagination={{ pageSize: 10 }}
                size="small"
              />
            </TabPane>
          </Tabs>
        </Card>

        {/* 添加账号模态框 */}
        <Modal
          title="添加B站账号"
          open={showAddAccount}
          onCancel={() => setShowAddAccount(false)}
          footer={null}
          destroyOnClose
        >
          <Form
            form={cookieForm}
            onFinish={handleCookieLogin}
            layout="vertical"
          >
            <Form.Item
              label="账号昵称"
              name="nickname"
              rules={[{ required: true, message: '请输入账号昵称' }]}
            >
              <Input placeholder="输入一个便于识别的昵称" />
            </Form.Item>
            
            <Form.Item
              label="Cookie"
              name="cookies"
              extra={
                <Space>
                  <Tooltip title={cookieGuideContent}>
                    <Button type="link" size="small" icon={<QuestionCircleOutlined />}>
                      获取指南
                    </Button>
                  </Tooltip>
                </Space>
              }
              rules={[
                { required: true, message: '请输入Cookie' },
                { min: 10, message: 'Cookie长度不能少于10个字符' }
              ]}
            >
              <TextArea
                rows={4}
                placeholder="请从浏览器开发者工具中复制Cookie，格式如：SESSDATA=xxx; bili_jct=xxx; DedeUserID=xxx"
              />
            </Form.Item>
            
            <Form.Item>
              <Space>
                <Button type="primary" htmlType="submit" loading={loading}>
                  添加账号
                </Button>
                <Button onClick={() => setShowAddAccount(false)}>
                  取消
                </Button>
              </Space>
            </Form.Item>
          </Form>
        </Modal>

        {/* 投稿状态详情模态框 */}
        <Modal
          title="投稿任务详情"
          open={detailModalVisible}
          onCancel={() => setDetailModalVisible(false)}
          footer={null}
          width={800}
        >
          {selectedRecord && (
            <div>
              <Descriptions 
                column={2} 
                bordered
                labelStyle={{ 
                  background: '#1f1f1f', 
                  color: '#ffffff',
                  fontWeight: 'bold',
                  borderRight: '1px solid #303030'
                }}
                contentStyle={{ 
                  background: '#262626', 
                  color: '#ffffff',
                  borderLeft: '1px solid #303030'
                }}
                style={{ 
                  background: '#262626',
                  border: '1px solid #303030'
                }}
              >
                <Descriptions.Item label="任务ID" span={1}>
                  <Text code>{selectedRecord.id}</Text>
                </Descriptions.Item>
                <Descriptions.Item label="状态" span={1}>
                  {getStatusTag(selectedRecord.status)}
                </Descriptions.Item>
                <Descriptions.Item label="标题" span={2}>
                  <Text>{selectedRecord.title}</Text>
                </Descriptions.Item>
                <Descriptions.Item label="投稿账号" span={1}>
                  <Text>{selectedRecord.account_nickname || selectedRecord.account_username}</Text>
                </Descriptions.Item>
                <Descriptions.Item label="分区" span={1}>
                  <Tag>{getPartitionName(selectedRecord.partition_id)}</Tag>
                </Descriptions.Item>
                <Descriptions.Item label="项目名称" span={1}>
                  <Text>{selectedRecord.project_name || '-'}</Text>
                </Descriptions.Item>
                <Descriptions.Item label="切片ID" span={1}>
                  <Text code>{selectedRecord.clip_id}</Text>
                </Descriptions.Item>
                <Descriptions.Item label="进度" span={2}>
                  <Progress 
                    percent={selectedRecord.progress} 
                    status={
                      selectedRecord.status === 'failed' ? 'exception' :
                      selectedRecord.status === 'success' || selectedRecord.status === 'completed' ? 'success' :
                      selectedRecord.status === 'processing' ? 'active' : 'normal'
                    }
                  />
                </Descriptions.Item>
                <Descriptions.Item label="文件大小" span={1}>
                  <Text>{formatFileSize(selectedRecord.file_size)}</Text>
                </Descriptions.Item>
                <Descriptions.Item label="上传时长" span={1}>
                  <Text>{formatDuration(selectedRecord.upload_duration)}</Text>
                </Descriptions.Item>
                <Descriptions.Item label="BV号" span={1}>
                  {selectedRecord.bv_id ? <Text code>{selectedRecord.bv_id}</Text> : <Text>-</Text>}
                </Descriptions.Item>
                <Descriptions.Item label="AV号" span={1}>
                  {selectedRecord.av_id ? <Text code>{selectedRecord.av_id}</Text> : <Text>-</Text>}
                </Descriptions.Item>
                <Descriptions.Item label="创建时间" span={1}>
                  <Text>{new Date(selectedRecord.created_at).toLocaleString()}</Text>
                </Descriptions.Item>
                <Descriptions.Item label="更新时间" span={1}>
                  <Text>{new Date(selectedRecord.updated_at).toLocaleString()}</Text>
                </Descriptions.Item>
              </Descriptions>

              {selectedRecord.description && (
                <div style={{ marginTop: '16px' }}>
                  <h4 style={{ color: '#ffffff' }}>描述</h4>
                  <Text>{selectedRecord.description}</Text>
                </div>
              )}

              {selectedRecord.tags && (
                <div style={{ marginTop: '16px' }}>
                  <h4 style={{ color: '#ffffff' }}>标签</h4>
                  <Text>{selectedRecord.tags}</Text>
                </div>
              )}

              {selectedRecord.error_message && (
                <div style={{ marginTop: '16px' }}>
                  <h4 style={{ color: '#ffffff' }}>错误信息</h4>
                  <Alert
                    message="投稿失败"
                    description={selectedRecord.error_message}
                    type="error"
                    showIcon
                  />
                </div>
              )}

              <div style={{ marginTop: '24px', textAlign: 'right' }}>
                <Space>
                  {selectedRecord.status === 'failed' && (
                    <Popconfirm
                      title="确定要重试这个投稿任务吗？"
                      onConfirm={() => {
                        handleRetry(selectedRecord.id)
                        setDetailModalVisible(false)
                      }}
                      okText="确定"
                      cancelText="取消"
                    >
                      <Button type="primary" icon={<RedoOutlined />}>
                        重试
                      </Button>
                    </Popconfirm>
                  )}
                  <Button onClick={() => setDetailModalVisible(false)}>
                    关闭
                  </Button>
                </Space>
              </div>
            </div>
          )}
        </Modal>
      </div>
    </Layout>
  )
}

export default BilibiliManagerPage
