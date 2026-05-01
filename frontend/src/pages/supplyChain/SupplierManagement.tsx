import React, { useEffect, useState } from 'react'
import { Button, Table, Modal, Form, Input, Select, Space, message, Popconfirm, Card, InputNumber, Rate, Switch, Tabs } from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined, ReloadOutlined, CheckCircleOutlined, CloseCircleOutlined } from '@ant-design/icons'
import type { ColumnsType } from 'antd/es/table'
import { supplierApi, supplierEvaluationApi } from '@/services/supplyChain'
import type { Supplier, SupplierEvaluation } from '@/types'

const { Option } = Select
const { TabPane } = Tabs

const SupplierManagement: React.FC = () => {
  const [data, setData] = useState<Supplier[]>([])
  const [loading, setLoading] = useState(false)
  const [modalVisible, setModalVisible] = useState(false)
  const [editRecord, setEditRecord] = useState<Supplier | null>(null)
  const [form] = Form.useForm()

  const [evaluations, setEvaluations] = useState<SupplierEvaluation[]>([])
  const [evaluationModalVisible, setEvaluationModalVisible] = useState(false)
  const [selectedSupplier, setSelectedSupplier] = useState<Supplier | null>(null)
  const [evaluationForm] = Form.useForm()

  const fetchData = async () => {
    setLoading(true)
    try {
      const res = await supplierApi.list({ page_size: 1000 })
      setData(res.results)
    } catch (error) {
      message.error('获取数据失败')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchData()
  }, [])

  const handleAdd = () => {
    setEditRecord(null)
    form.resetFields()
    setModalVisible(true)
  }

  const handleEdit = (record: Supplier) => {
    setEditRecord(record)
    form.setFieldsValue({
      ...record,
    })
    setModalVisible(true)
  }

  const handleDelete = async (id: number) => {
    try {
      await supplierApi.softDelete(id)
      message.success('删除成功')
      fetchData()
    } catch (error) {
      message.error('删除失败')
    }
  }

  const handleSubmit = async () => {
    try {
      const values = await form.validateFields()
      if (editRecord) {
        await supplierApi.update(editRecord.id, values)
        message.success('更新成功')
      } else {
        await supplierApi.create(values)
        message.success('创建成功')
      }
      setModalVisible(false)
      fetchData()
    } catch (error) {
      message.error('操作失败')
    }
  }

  const handleActivate = async (id: number) => {
    try {
      await supplierApi.activate(id)
      message.success('启用成功')
      fetchData()
    } catch (error) {
      message.error('启用失败')
    }
  }

  const handleDeactivate = async (id: number) => {
    try {
      await supplierApi.deactivate(id)
      message.success('停用成功')
      fetchData()
    } catch (error) {
      message.error('停用失败')
    }
  }

  const handleEvaluate = async (record: Supplier) => {
    setSelectedSupplier(record)
    evaluationForm.resetFields()
    evaluationForm.setFieldsValue({
      supplier: record.id,
      quality_weight: 40,
      delivery_weight: 30,
      price_weight: 20,
      service_weight: 10,
    })
    try {
      const res = await supplierEvaluationApi.list({ supplier: record.id, page_size: 1000 })
      setEvaluations(res.results)
    } catch (error) {
      setEvaluations([])
    }
    setEvaluationModalVisible(true)
  }

  const handleEvaluationSubmit = async () => {
    try {
      const values = await evaluationForm.validateFields()
      values.evaluation_date = values.evaluation_date || new Date().toISOString().split('T')[0]
      values.evaluation_type = 'periodic'
      await supplierEvaluationApi.create(values)
      message.success('评估成功')
      setEvaluationModalVisible(false)
      fetchData()
    } catch (error) {
      message.error('评估失败')
    }
  }

  const supplierTypeMap: Record<string, { text: string; color: string }> = {
    manufacturer: { text: '生产厂商', color: 'blue' },
    distributor: { text: '经销商', color: 'green' },
    agent: { text: '代理商', color: 'purple' },
    trader: { text: '贸易商', color: 'orange' },
    service: { text: '服务商', color: 'cyan' },
  }

  const statusMap: Record<string, { text: string; color: string }> = {
    active: { text: '正常', color: 'green' },
    inactive: { text: '停用', color: 'red' },
    potential: { text: '潜在', color: 'orange' },
    blacklisted: { text: '黑名单', color: 'red' },
  }

  const ratingMap: Record<string, { text: string; color: string }> = {
    excellent: { text: '优秀', color: 'gold' },
    good: { text: '良好', color: 'green' },
    average: { text: '一般', color: 'blue' },
    poor: { text: '较差', color: 'orange' },
  }

  const columns: ColumnsType<Supplier> = [
    {
      title: '供应商编码',
      dataIndex: 'code',
      key: 'code',
      width: 120,
    },
    {
      title: '供应商名称',
      dataIndex: 'name',
      key: 'name',
      width: 180,
      ellipsis: true,
    },
    {
      title: '供应商类型',
      dataIndex: 'supplier_type',
      key: 'supplier_type',
      width: 100,
      render: (type: string) => {
        const info = supplierTypeMap[type] || { text: type, color: 'default' }
        return <span className={`ant-tag ant-tag-${info.color}`}>{info.text}</span>
      },
    },
    {
      title: '联系人',
      dataIndex: 'contact_person',
      key: 'contact_person',
      width: 100,
    },
    {
      title: '联系电话',
      dataIndex: 'phone',
      key: 'phone',
      width: 120,
    },
    {
      title: '信用额度',
      dataIndex: 'credit_limit',
      key: 'credit_limit',
      width: 100,
      render: (val: number) => val?.toLocaleString(),
    },
    {
      title: '信用账期',
      dataIndex: 'credit_days',
      key: 'credit_days',
      width: 80,
      render: (val: number) => `${val}天`,
    },
    {
      title: '评级',
      dataIndex: 'rating',
      key: 'rating',
      width: 80,
      render: (rating: string) => {
        const info = ratingMap[rating] || { text: rating, color: 'default' }
        return <span className={`ant-tag ant-tag-${info.color}`}>{info.text}</span>
      },
    },
    {
      title: '综合评分',
      key: 'quality_rating',
      width: 120,
      render: (_, record) => (
        <Space>
          <span>质量: {record.quality_rating}</span>
          <span>交付: {record.delivery_rating}</span>
        </Space>
      ),
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 80,
      render: (status: string) => {
        const info = statusMap[status] || { text: status, color: 'default' }
        return <span className={`ant-tag ant-tag-${info.color}`}>{info.text}</span>
      },
    },
    {
      title: '操作',
      key: 'action',
      width: 220,
      fixed: 'right',
      render: (_, record) => (
        <Space size="small">
          <Button type="link" size="small" icon={<EditOutlined />} onClick={() => handleEdit(record)}>
            编辑
          </Button>
          {record.status === 'inactive' ? (
            <Button type="link" size="small" icon={<CheckCircleOutlined />} onClick={() => handleActivate(record.id)}>
              启用
            </Button>
          ) : (
            <Button type="link" size="small" icon={<CloseCircleOutlined />} onClick={() => handleDeactivate(record.id)}>
              停用
            </Button>
          )}
          <Button type="link" size="small" onClick={() => handleEvaluate(record)}>
            评估
          </Button>
          <Popconfirm title="确定要删除吗？" onConfirm={() => handleDelete(record.id)}>
            <Button type="link" size="small" danger icon={<DeleteOutlined />}>
              删除
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ]

  const evaluationColumns: ColumnsType<SupplierEvaluation> = [
    {
      title: '评估编号',
      dataIndex: 'evaluation_no',
      key: 'evaluation_no',
      width: 120,
    },
    {
      title: '评估日期',
      dataIndex: 'evaluation_date',
      key: 'evaluation_date',
      width: 120,
    },
    {
      title: '质量评分',
      dataIndex: 'quality_score',
      key: 'quality_score',
      width: 100,
    },
    {
      title: '交付评分',
      dataIndex: 'delivery_score',
      key: 'delivery_score',
      width: 100,
    },
    {
      title: '价格评分',
      dataIndex: 'price_score',
      key: 'price_score',
      width: 100,
    },
    {
      title: '服务评分',
      dataIndex: 'service_score',
      key: 'service_score',
      width: 100,
    },
    {
      title: '综合评分',
      dataIndex: 'total_score',
      key: 'total_score',
      width: 100,
    },
    {
      title: '评估结果',
      dataIndex: 'result',
      key: 'result',
      width: 80,
      render: (result: string) => {
        const info: Record<string, { text: string; color: string }> = {
          excellent: { text: '优秀', color: 'gold' },
          good: { text: '良好', color: 'green' },
          average: { text: '一般', color: 'blue' },
          poor: { text: '较差', color: 'orange' },
        }
        const mapInfo = info[result] || { text: result, color: 'default' }
        return <span className={`ant-tag ant-tag-${mapInfo.color}`}>{mapInfo.text}</span>
      },
    },
  ]

  return (
    <div>
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h2 className="page-header-title">供应商管理</h2>
        <Space>
          <Button icon={<ReloadOutlined />} onClick={fetchData}>
            刷新
          </Button>
          <Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>
            新增供应商
          </Button>
        </Space>
      </div>

      <Card bordered={false}>
        <Table
          columns={columns}
          dataSource={data}
          rowKey="id"
          loading={loading}
          bordered
          scroll={{ x: 1600 }}
        />
      </Card>

      <Modal
        title={editRecord ? '编辑供应商' : '新增供应商'}
        open={modalVisible}
        onOk={handleSubmit}
        onCancel={() => setModalVisible(false)}
        destroyOnClose
        width={800}
      >
        <Form form={form} layout="vertical">
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
            <Form.Item name="code" label="供应商编码" rules={[{ required: true, message: '请输入' }]}>
              <Input placeholder="例如：SUP001" />
            </Form.Item>
            <Form.Item name="name" label="供应商名称" rules={[{ required: true, message: '请输入' }]}>
              <Input placeholder="请输入供应商名称" />
            </Form.Item>
            <Form.Item name="short_name" label="简称">
              <Input placeholder="请输入简称" />
            </Form.Item>
            <Form.Item name="supplier_type" label="供应商类型" rules={[{ required: true, message: '请选择' }]} initialValue="manufacturer">
              <Select>
                <Option value="manufacturer">生产厂商</Option>
                <Option value="distributor">经销商</Option>
                <Option value="agent">代理商</Option>
                <Option value="trader">贸易商</Option>
                <Option value="service">服务商</Option>
              </Select>
            </Form.Item>
            <Form.Item name="contact_person" label="联系人">
              <Input placeholder="请输入联系人" />
            </Form.Item>
            <Form.Item name="phone" label="联系电话">
              <Input placeholder="请输入联系电话" />
            </Form.Item>
            <Form.Item name="mobile" label="手机号码">
              <Input placeholder="请输入手机号码" />
            </Form.Item>
            <Form.Item name="email" label="电子邮箱">
              <Input placeholder="请输入电子邮箱" />
            </Form.Item>
            <Form.Item name="country" label="国家" initialValue="中国">
              <Input placeholder="请输入国家" />
            </Form.Item>
            <Form.Item name="province" label="省份">
              <Input placeholder="请输入省份" />
            </Form.Item>
            <Form.Item name="city" label="城市">
              <Input placeholder="请输入城市" />
            </Form.Item>
            <Form.Item name="zip_code" label="邮编">
              <Input placeholder="请输入邮编" />
            </Form.Item>
          </div>
          <Form.Item name="address" label="详细地址">
            <Input placeholder="请输入详细地址" />
          </Form.Item>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
            <Form.Item name="tax_no" label="税号">
              <Input placeholder="请输入税号" />
            </Form.Item>
            <Form.Item name="bank_name" label="开户银行">
              <Input placeholder="请输入开户银行" />
            </Form.Item>
            <Form.Item name="bank_account" label="银行账号">
              <Input placeholder="请输入银行账号" />
            </Form.Item>
            <Form.Item name="credit_limit" label="信用额度" initialValue={0}>
              <InputNumber style={{ width: '100%' }} min={0} placeholder="请输入信用额度" />
            </Form.Item>
            <Form.Item name="credit_days" label="信用账期(天)" initialValue={0}>
              <InputNumber style={{ width: '100%' }} min={0} placeholder="请输入信用账期" />
            </Form.Item>
            <Form.Item name="discount_rate" label="折扣率(%)" initialValue={0}>
              <InputNumber style={{ width: '100%' }} min={0} max={100} placeholder="请输入折扣率" />
            </Form.Item>
            <Form.Item name="status" label="状态" rules={[{ required: true, message: '请选择' }]} initialValue="potential">
              <Select>
                <Option value="potential">潜在</Option>
                <Option value="active">正常</Option>
                <Option value="inactive">停用</Option>
                <Option value="blacklisted">黑名单</Option>
              </Select>
            </Form.Item>
            <Form.Item name="rating" label="评级" initialValue="average">
              <Select>
                <Option value="excellent">优秀</Option>
                <Option value="good">良好</Option>
                <Option value="average">一般</Option>
                <Option value="poor">较差</Option>
              </Select>
            </Form.Item>
          </div>
          <Form.Item name="description" label="描述">
            <Input.TextArea rows={3} placeholder="请输入描述" />
          </Form.Item>
        </Form>
      </Modal>

      <Modal
        title={`供应商评估 - ${selectedSupplier?.name || ''}`}
        open={evaluationModalVisible}
        onOk={() => {}}
        onCancel={() => setEvaluationModalVisible(false)}
        destroyOnClose
        width={1000}
        footer={null}
      >
        <Tabs defaultActiveKey="evaluate">
          <TabPane tab="新增评估" key="evaluate">
            <Form form={evaluationForm} layout="vertical">
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
                <Form.Item name="evaluation_date" label="评估日期">
                  <Input type="date" style={{ width: '100%' }} />
                </Form.Item>
                <Form.Item name="evaluation_type" label="评估类型" initialValue="periodic">
                  <Select>
                    <Option value="periodic">定期评估</Option>
                    <Option value="project">项目评估</Option>
                    <Option value="incident">异常评估</Option>
                  </Select>
                </Form.Item>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
                <Form.Item label="质量评分" style={{ marginBottom: 0 }}>
                  <div style={{ display: 'flex', gap: '16px', alignItems: 'center' }}>
                    <Form.Item name="quality_score" noStyle rules={[{ required: true, message: '请输入' }]}>
                      <InputNumber min={0} max={100} style={{ width: 120 }} placeholder="0-100" />
                    </Form.Item>
                    <Form.Item name="quality_weight" noStyle>
                      <InputNumber min={0} max={100} addonBefore="权重" addonAfter="%" style={{ width: 150 }} />
                    </Form.Item>
                  </div>
                </Form.Item>
                <Form.Item label="交付评分" style={{ marginBottom: 0 }}>
                  <div style={{ display: 'flex', gap: '16px', alignItems: 'center' }}>
                    <Form.Item name="delivery_score" noStyle rules={[{ required: true, message: '请输入' }]}>
                      <InputNumber min={0} max={100} style={{ width: 120 }} placeholder="0-100" />
                    </Form.Item>
                    <Form.Item name="delivery_weight" noStyle>
                      <InputNumber min={0} max={100} addonBefore="权重" addonAfter="%" style={{ width: 150 }} />
                    </Form.Item>
                  </div>
                </Form.Item>
                <Form.Item label="价格评分" style={{ marginBottom: 0 }}>
                  <div style={{ display: 'flex', gap: '16px', alignItems: 'center' }}>
                    <Form.Item name="price_score" noStyle rules={[{ required: true, message: '请输入' }]}>
                      <InputNumber min={0} max={100} style={{ width: 120 }} placeholder="0-100" />
                    </Form.Item>
                    <Form.Item name="price_weight" noStyle>
                      <InputNumber min={0} max={100} addonBefore="权重" addonAfter="%" style={{ width: 150 }} />
                    </Form.Item>
                  </div>
                </Form.Item>
                <Form.Item label="服务评分" style={{ marginBottom: 0 }}>
                  <div style={{ display: 'flex', gap: '16px', alignItems: 'center' }}>
                    <Form.Item name="service_score" noStyle rules={[{ required: true, message: '请输入' }]}>
                      <InputNumber min={0} max={100} style={{ width: 120 }} placeholder="0-100" />
                    </Form.Item>
                    <Form.Item name="service_weight" noStyle>
                      <InputNumber min={0} max={100} addonBefore="权重" addonAfter="%" style={{ width: 150 }} />
                    </Form.Item>
                  </div>
                </Form.Item>
              </div>
              <Form.Item name="description" label="评估描述">
                <Input.TextArea rows={3} placeholder="请输入评估描述" />
              </Form.Item>
              <Form.Item name="improvement_suggestions" label="改进建议">
                <Input.TextArea rows={3} placeholder="请输入改进建议" />
              </Form.Item>
              <Form.Item>
                <Button type="primary" onClick={handleEvaluationSubmit}>
                  提交评估
                </Button>
              </Form.Item>
            </Form>
          </TabPane>
          <TabPane tab="历史评估" key="history">
            <Table
              columns={evaluationColumns}
              dataSource={evaluations}
              rowKey="id"
              bordered
              pagination={false}
            />
          </TabPane>
        </Tabs>
      </Modal>
    </div>
  )
}

export default SupplierManagement
