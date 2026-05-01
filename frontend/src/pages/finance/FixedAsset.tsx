import React, { useEffect, useState } from 'react'
import {
  Button,
  Table,
  Modal,
  Form,
  Input,
  Select,
  Space,
  message,
  Popconfirm,
  Card,
  DatePicker,
  InputNumber,
  Descriptions,
} from 'antd'
import {
  PlusOutlined,
  EditOutlined,
  DeleteOutlined,
  ReloadOutlined,
  EyeOutlined,
  CalendarOutlined,
  DeleteOutlined as DeleteIcon,
} from '@ant-design/icons'
import type { ColumnsType } from 'antd/es/table'
import dayjs from 'dayjs'
import { fixedAssetApi, fixedAssetCategoryApi, accountingPeriodApi } from '@/services/finance'
import type { FixedAsset, FixedAssetCategory, AccountingPeriod } from '@/types'

const { Option } = Select
const { TextArea } = Input

const FixedAsset: React.FC = () => {
  const [data, setData] = useState<FixedAsset[]>([])
  const [categories, setCategories] = useState<FixedAssetCategory[]>([])
  const [periods, setPeriods] = useState<AccountingPeriod[]>([])
  const [loading, setLoading] = useState(false)
  const [modalVisible, setModalVisible] = useState(false)
  const [depreciateModalVisible, setDepreciateModalVisible] = useState(false)
  const [detailVisible, setDetailVisible] = useState(false)
  const [editRecord, setEditRecord] = useState<FixedAsset | null>(null)
  const [viewRecord, setViewRecord] = useState<FixedAsset | null>(null)
  const [depreciateRecord, setDepreciateRecord] = useState<FixedAsset | null>(null)
  const [form] = Form.useForm()
  const [depreciateForm] = Form.useForm()

  const fetchData = async () => {
    setLoading(true)
    try {
      const [assetsRes, categoriesRes, periodsRes] = await Promise.all([
        fixedAssetApi.list({ page_size: 1000 }),
        fixedAssetCategoryApi.list({ page_size: 1000 }),
        accountingPeriodApi.list({ page_size: 1000 }),
      ])
      setData(assetsRes.results)
      setCategories(categoriesRes.results)
      setPeriods(periodsRes.results)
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
    form.setFieldsValue({
      purchase_date: dayjs(),
      unit: '台',
      quantity: 1,
      useful_life: 360,
      residual_rate: 5,
      depreciation_method: 'straight_line',
      status: 'in_use',
      is_depreciating: true,
    })
    setModalVisible(true)
  }

  const handleEdit = (record: FixedAsset) => {
    if (['disposed', 'scrapped'].includes(record.status)) {
      message.warning('已处置或已报废的资产不能编辑')
      return
    }
    setEditRecord(record)
    form.setFieldsValue({
      ...record,
      category: record.category?.id,
      department: record.department?.id,
      employee: record.employee?.id,
      supplier: record.supplier?.id,
      purchase_date: dayjs(record.purchase_date),
      depreciation_start_date: record.depreciation_start_date ? dayjs(record.depreciation_start_date) : null,
      depreciation_end_date: record.depreciation_end_date ? dayjs(record.depreciation_end_date) : null,
    })
    setModalVisible(true)
  }

  const handleView = (record: FixedAsset) => {
    setViewRecord(record)
    setDetailVisible(true)
  }

  const handleDelete = async (id: number) => {
    try {
      await fixedAssetApi.delete(id)
      message.success('删除成功')
      fetchData()
    } catch (error) {
      message.error('删除失败')
    }
  }

  const handleSubmit = async () => {
    try {
      const values = await form.validateFields()
      const { purchase_date, depreciation_start_date, depreciation_end_date, ...rest } = values
      
      const submitData = {
        ...rest,
        purchase_date: purchase_date?.format('YYYY-MM-DD'),
        depreciation_start_date: depreciation_start_date ? depreciation_start_date.format('YYYY-MM-DD') : null,
        depreciation_end_date: depreciation_end_date ? depreciation_end_date.format('YYYY-MM-DD') : null,
      }

      if (editRecord) {
        await fixedAssetApi.update(editRecord.id, submitData)
        message.success('更新成功')
      } else {
        await fixedAssetApi.create(submitData)
        message.success('创建成功')
      }
      setModalVisible(false)
      fetchData()
    } catch (error) {
      message.error('操作失败')
    }
  }

  const handleDepreciate = (record: FixedAsset) => {
    if (!record.is_depreciating) {
      message.warning('该资产不计提折旧')
      return
    }
    if (['disposed', 'scrapped'].includes(record.status)) {
      message.warning('已处置或已报废的资产不能计提折旧')
      return
    }
    setDepreciateRecord(record)
    depreciateForm.resetFields()
    setDepreciateModalVisible(true)
  }

  const handleDepreciateSubmit = async () => {
    if (!depreciateRecord) return
    try {
      const values = await depreciateForm.validateFields()
      await fixedAssetApi.depreciate(depreciateRecord.id, values)
      message.success('折旧计提成功')
      setDepreciateModalVisible(false)
      fetchData()
    } catch (error) {
      message.error('折旧计提失败')
    }
  }

  const handleDispose = async (id: number) => {
    try {
      await fixedAssetApi.dispose(id)
      message.success('资产处置成功')
      fetchData()
    } catch (error) {
      message.error('处置失败')
    }
  }

  const handleScrap = async (id: number) => {
    try {
      await fixedAssetApi.scrap(id)
      message.success('资产报废成功')
      fetchData()
    } catch (error) {
      message.error('报废失败')
    }
  }

  const statusMap: Record<string, { text: string; color: string }> = {
    in_use: { text: '使用中', color: 'green' },
    idle: { text: '闲置', color: 'orange' },
    rented: { text: '出租', color: 'processing' },
    disposed: { text: '已处置', color: 'default' },
    scrapped: { text: '已报废', color: 'error' },
  }

  const columns: ColumnsType<FixedAsset> = [
    {
      title: '资产编号',
      dataIndex: 'asset_no',
      key: 'asset_no',
    },
    {
      title: '资产名称',
      dataIndex: 'name',
      key: 'name',
    },
    {
      title: '分类',
      dataIndex: 'category',
      key: 'category',
      render: (cat: FixedAssetCategory) => cat?.name || '-',
    },
    {
      title: '规格型号',
      dataIndex: 'specification',
      key: 'specification',
    },
    {
      title: '数量',
      dataIndex: 'quantity',
      key: 'quantity',
    },
    {
      title: '原值',
      dataIndex: 'original_value',
      key: 'original_value',
      render: (value: number) => `¥${value.toLocaleString()}`,
    },
    {
      title: '累计折旧',
      dataIndex: 'accumulated_depreciation',
      key: 'accumulated_depreciation',
      render: (value: number) => `¥${value.toLocaleString()}`,
    },
    {
      title: '净值',
      dataIndex: 'net_value',
      key: 'net_value',
      render: (value: number) => (
        <span style={{ color: value > 0 ? '#1890ff' : '#ff4d4f', fontWeight: 'bold' }}>
          ¥{value.toLocaleString()}
        </span>
      ),
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => {
        const info = statusMap[status] || { text: status, color: 'default' }
        return <span className={`ant-tag ant-tag-${info.color}`}>{info.text}</span>
      },
    },
    {
      title: '操作',
      key: 'action',
      render: (_, record) => (
        <Space size="small" wrap>
          <Button type="link" size="small" icon={<EyeOutlined />} onClick={() => handleView(record)}>
            查看
          </Button>
          {!['disposed', 'scrapped'].includes(record.status) && (
            <Button type="link" size="small" icon={<EditOutlined />} onClick={() => handleEdit(record)}>
              编辑
            </Button>
          )}
          {record.is_depreciating && !['disposed', 'scrapped'].includes(record.status) && (
            <Button type="link" size="small" icon={<CalendarOutlined />} onClick={() => handleDepreciate(record)}>
              计提折旧
            </Button>
          )}
          {!['disposed', 'scrapped'].includes(record.status) && (
            <>
              <Popconfirm title="确定要处置该资产吗？" onConfirm={() => handleDispose(record.id)}>
                <Button type="link" size="small">处置</Button>
              </Popconfirm>
              <Popconfirm title="确定要报废该资产吗？" onConfirm={() => handleScrap(record.id)}>
                <Button type="link" size="small" danger>报废</Button>
              </Popconfirm>
            </>
          )}
          <Popconfirm title="确定要删除吗？" onConfirm={() => handleDelete(record.id)}>
            <Button type="link" size="small" danger icon={<DeleteOutlined />}>
              删除
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ]

  return (
    <div>
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h2 className="page-header-title">固定资产</h2>
        <Space>
          <Button icon={<ReloadOutlined />} onClick={fetchData}>
            刷新
          </Button>
          <Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>
            新增
          </Button>
        </Space>
      </div>

      <Card bordered={false}>
        <Table columns={columns} dataSource={data} rowKey="id" loading={loading} bordered scroll={{ x: 1200 }} />
      </Card>

      <Modal
        title={editRecord ? '编辑固定资产' : '新增固定资产'}
        open={modalVisible}
        onOk={handleSubmit}
        onCancel={() => setModalVisible(false)}
        destroyOnClose
        width={700}
      >
        <Form form={form} layout="vertical">
          <Form.Item name="category" label="资产分类" rules={[{ required: true, message: '请选择资产分类' }]}>
            <Select placeholder="请选择">
              {categories.map((cat) => (
                <Option key={cat.id} value={cat.id}>
                  {cat.name}
                </Option>
              ))}
            </Select>
          </Form.Item>
          <Form.Item name="name" label="资产名称" rules={[{ required: true, message: '请输入资产名称' }]}>
            <Input placeholder="例如：办公电脑" />
          </Form.Item>
          <Form.Item name="specification" label="规格型号">
            <Input placeholder="例如：Lenovo ThinkPad X1" />
          </Form.Item>
          <Form.Item name="unit" label="计量单位" initialValue="台">
            <Input placeholder="例如：台、套、辆" />
          </Form.Item>
          <Form.Item name="quantity" label="数量" initialValue={1}>
            <InputNumber min={1} style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="purchase_date" label="购入日期" rules={[{ required: true, message: '请选择购入日期' }]}>
            <DatePicker style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="purchase_price" label="购入价值" initialValue={0}>
            <InputNumber min={0} precision={2} style={{ width: '100%' }} placeholder="请输入购入价值" />
          </Form.Item>
          <Form.Item name="original_value" label="原值" initialValue={0}>
            <InputNumber min={0} precision={2} style={{ width: '100%' }} placeholder="请输入原值" />
          </Form.Item>
          <Form.Item name="useful_life" label="使用年限(月)" initialValue={360}>
            <InputNumber min={1} style={{ width: '100%' }} placeholder="例如：360个月" />
          </Form.Item>
          <Form.Item name="residual_rate" label="残值率(%)" initialValue={5}>
            <InputNumber min={0} max={100} precision={2} style={{ width: '100%' }} placeholder="例如：5%" />
          </Form.Item>
          <Form.Item name="depreciation_method" label="折旧方法" initialValue="straight_line">
            <Select>
              <Option value="straight_line">平均年限法</Option>
              <Option value="double_declining">双倍余额递减法</Option>
              <Option value="sum_of_years">年数总和法</Option>
              <Option value="units_of_production">工作量法</Option>
            </Select>
          </Form.Item>
          <Form.Item name="location" label="存放地点">
            <Input placeholder="例如：财务部办公室" />
          </Form.Item>
          <Form.Item name="status" label="状态" initialValue="in_use">
            <Select>
              <Option value="in_use">使用中</Option>
              <Option value="idle">闲置</Option>
              <Option value="rented">出租</Option>
            </Select>
          </Form.Item>
          <Form.Item name="is_depreciating" label="是否计提折旧" valuePropName="checked" initialValue={true}>
            <Select>
              <Option value={true}>是</Option>
              <Option value={false}>否</Option>
            </Select>
          </Form.Item>
          <Form.Item name="description" label="备注">
            <TextArea rows={2} placeholder="请输入备注" />
          </Form.Item>
        </Form>
      </Modal>

      <Modal
        title="计提折旧"
        open={depreciateModalVisible}
        onOk={handleDepreciateSubmit}
        onCancel={() => setDepreciateModalVisible(false)}
        destroyOnClose
      >
        {depreciateRecord && (
          <div>
            <p style={{ marginBottom: 16 }}>
              资产：<strong>{depreciateRecord.asset_no} - {depreciateRecord.name}</strong>
            </p>
            <p style={{ marginBottom: 16 }}>
              当前净值：<strong style={{ color: '#1890ff' }}>¥{depreciateRecord.net_value.toLocaleString()}</strong>
            </p>
            <Form form={depreciateForm} layout="vertical">
              <Form.Item name="period" label="会计期间" rules={[{ required: true, message: '请选择会计期间' }]}>
                <Select placeholder="请选择">
                  {periods.filter(p => !p.is_closed).map((p) => (
                    <Option key={p.id} value={p.id}>
                      {p.name}
                    </Option>
                  ))}
                </Select>
              </Form.Item>
              <Form.Item name="description" label="说明">
                <TextArea rows={2} placeholder="请输入说明" />
              </Form.Item>
            </Form>
          </div>
        )}
      </Modal>

      <Modal
        title="资产详情"
        open={detailVisible}
        onCancel={() => setDetailVisible(false)}
        footer={null}
        width={700}
      >
        {viewRecord && (
          <Descriptions bordered column={2}>
            <Descriptions.Item label="资产编号">{viewRecord.asset_no}</Descriptions.Item>
            <Descriptions.Item label="资产名称">{viewRecord.name}</Descriptions.Item>
            <Descriptions.Item label="分类">{viewRecord.category?.name}</Descriptions.Item>
            <Descriptions.Item label="规格型号">{viewRecord.specification || '-'}</Descriptions.Item>
            <Descriptions.Item label="数量">{viewRecord.quantity} {viewRecord.unit}</Descriptions.Item>
            <Descriptions.Item label="购入日期">{dayjs(viewRecord.purchase_date).format('YYYY-MM-DD')}</Descriptions.Item>
            <Descriptions.Item label="原值" span={2}>
              <strong>¥{viewRecord.original_value.toLocaleString()}</strong>
            </Descriptions.Item>
            <Descriptions.Item label="累计折旧" span={2}>
              <strong style={{ color: '#ff4d4f' }}>¥{viewRecord.accumulated_depreciation.toLocaleString()}</strong>
            </Descriptions.Item>
            <Descriptions.Item label="净值" span={2}>
              <strong style={{ color: '#1890ff' }}>¥{viewRecord.net_value.toLocaleString()}</strong>
            </Descriptions.Item>
            <Descriptions.Item label="使用年限(月)">{viewRecord.useful_life}</Descriptions.Item>
            <Descriptions.Item label="残值率">{viewRecord.residual_rate}%</Descriptions.Item>
            <Descriptions.Item label="存放地点">{viewRecord.location || '-'}</Descriptions.Item>
            <Descriptions.Item label="状态">
              {(() => {
                const info = statusMap[viewRecord.status] || { text: viewRecord.status, color: 'default' }
                return <span className={`ant-tag ant-tag-${info.color}`}>{info.text}</span>
              })()}
            </Descriptions.Item>
          </Descriptions>
        )}
      </Modal>
    </div>
  )
}

export default FixedAsset
