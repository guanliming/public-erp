import React, { useEffect, useState } from 'react'
import { Button, Table, Modal, Form, Input, DatePicker, Select, Tag, Space, message, Popconfirm, Card } from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined, ReloadOutlined, CheckCircleOutlined, UndoOutlined } from '@ant-design/icons'
import type { ColumnsType } from 'antd/es/table'
import dayjs from 'dayjs'
import { accountingPeriodApi } from '@/services/finance'
import type { AccountingPeriod } from '@/types'

const { RangePicker } = DatePicker
const { Option } = Select

const AccountingPeriod: React.FC = () => {
  const [data, setData] = useState<AccountingPeriod[]>([])
  const [loading, setLoading] = useState(false)
  const [modalVisible, setModalVisible] = useState(false)
  const [editRecord, setEditRecord] = useState<AccountingPeriod | null>(null)
  const [form] = Form.useForm()

  const fetchData = async () => {
    setLoading(true)
    try {
      const res = await accountingPeriodApi.list({ page_size: 1000 })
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

  const handleEdit = (record: AccountingPeriod) => {
    setEditRecord(record)
    form.setFieldsValue({
      name: record.name,
      dateRange: [dayjs(record.start_date), dayjs(record.end_date)],
      status: record.status,
    })
    setModalVisible(true)
  }

  const handleDelete = async (id: number) => {
    try {
      await accountingPeriodApi.delete(id)
      message.success('删除成功')
      fetchData()
    } catch (error) {
      message.error('删除失败')
    }
  }

  const handleClose = async (id: number) => {
    try {
      await accountingPeriodApi.close(id)
      message.success('结账成功')
      fetchData()
    } catch (error) {
      message.error('结账失败')
    }
  }

  const handleReopen = async (id: number) => {
    try {
      await accountingPeriodApi.reopen(id)
      message.success('反结账成功')
      fetchData()
    } catch (error) {
      message.error('反结账失败')
    }
  }

  const handleSubmit = async () => {
    try {
      const values = await form.validateFields()
      const { dateRange, ...rest } = values
      const [startDate, endDate] = dateRange

      if (editRecord) {
        await accountingPeriodApi.update(editRecord.id, {
          ...rest,
          start_date: startDate.format('YYYY-MM-DD'),
          end_date: endDate.format('YYYY-MM-DD'),
        })
        message.success('更新成功')
      } else {
        await accountingPeriodApi.create({
          ...rest,
          start_date: startDate.format('YYYY-MM-DD'),
          end_date: endDate.format('YYYY-MM-DD'),
          year: startDate.year(),
          period: startDate.month() + 1,
        })
        message.success('创建成功')
      }
      setModalVisible(false)
      fetchData()
    } catch (error) {
      message.error('操作失败')
    }
  }

  const statusTag = (status: string, isClosed: boolean) => {
    if (isClosed) {
      return <Tag color="default">已结账</Tag>
    }
    const statusMap: Record<string, string> = {
      active: 'green',
      closed: 'default',
      archived: 'gray',
    }
    const textMap: Record<string, string> = {
      active: '活动中',
      closed: '已结账',
      archived: '已归档',
    }
    return <Tag color={statusMap[status] || 'default'}>{textMap[status] || status}</Tag>
  }

  const columns: ColumnsType<AccountingPeriod> = [
    {
      title: '期间名称',
      dataIndex: 'name',
      key: 'name',
    },
    {
      title: '年度',
      dataIndex: 'year',
      key: 'year',
    },
    {
      title: '期间(月)',
      dataIndex: 'period',
      key: 'period',
    },
    {
      title: '开始日期',
      dataIndex: 'start_date',
      key: 'start_date',
      render: (date: string) => dayjs(date).format('YYYY-MM-DD'),
    },
    {
      title: '结束日期',
      dataIndex: 'end_date',
      key: 'end_date',
      render: (date: string) => dayjs(date).format('YYYY-MM-DD'),
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status: string, record) => statusTag(status, record.is_closed),
    },
    {
      title: '操作',
      key: 'action',
      render: (_, record) => (
        <Space size="small">
          <Button type="link" size="small" icon={<EditOutlined />} onClick={() => handleEdit(record)}>
            编辑
          </Button>
          {!record.is_closed ? (
            <Button type="link" size="small" icon={<CheckCircleOutlined />} onClick={() => handleClose(record.id)}>
              结账
            </Button>
          ) : (
            <Button type="link" size="small" icon={<UndoOutlined />} onClick={() => handleReopen(record.id)}>
              反结账
            </Button>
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
        <h2 className="page-header-title">会计期间</h2>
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
        <Table columns={columns} dataSource={data} rowKey="id" loading={loading} bordered />
      </Card>

      <Modal
        title={editRecord ? '编辑会计期间' : '新增会计期间'}
        open={modalVisible}
        onOk={handleSubmit}
        onCancel={() => setModalVisible(false)}
        destroyOnClose
      >
        <Form form={form} layout="vertical">
          <Form.Item name="name" label="期间名称" rules={[{ required: true, message: '请输入期间名称' }]}>
            <Input placeholder="例如：2024年1月" />
          </Form.Item>
          <Form.Item name="dateRange" label="期间范围" rules={[{ required: true, message: '请选择期间范围' }]}>
            <RangePicker style={{ width: '100%' }} />
          </Form.Item>
          {editRecord && (
            <Form.Item name="status" label="状态">
              <Select>
                <Option value="active">活动中</Option>
                <Option value="closed">已结账</Option>
                <Option value="archived">已归档</Option>
              </Select>
            </Form.Item>
          )}
        </Form>
      </Modal>
    </div>
  )
}

export default AccountingPeriod
