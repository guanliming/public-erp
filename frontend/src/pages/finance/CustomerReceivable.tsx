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
} from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined, ReloadOutlined, CheckCircleOutlined } from '@ant-design/icons'
import type { ColumnsType } from 'antd/es/table'
import dayjs from 'dayjs'
import { customerReceivableApi } from '@/services/finance'
import type { CustomerReceivable } from '@/types'

const { Option } = Select
const { TextArea } = Input

const CustomerReceivable: React.FC = () => {
  const [data, setData] = useState<CustomerReceivable[]>([])
  const [loading, setLoading] = useState(false)
  const [modalVisible, setModalVisible] = useState(false)
  const [paymentModalVisible, setPaymentModalVisible] = useState(false)
  const [editRecord, setEditRecord] = useState<CustomerReceivable | null>(null)
  const [paymentRecord, setPaymentRecord] = useState<CustomerReceivable | null>(null)
  const [form] = Form.useForm()
  const [paymentForm] = Form.useForm()

  const fetchData = async () => {
    setLoading(true)
    try {
      const res = await customerReceivableApi.list({ page_size: 1000 })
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
    form.setFieldsValue({
      document_date: dayjs(),
      business_type: 'sales',
    })
    setModalVisible(true)
  }

  const handleEdit = (record: CustomerReceivable) => {
    if (record.status === 'completed') {
      message.warning('已结清的记录不能编辑')
      return
    }
    setEditRecord(record)
    form.setFieldsValue({
      ...record,
      customer: record.customer?.id,
      document_date: dayjs(record.document_date),
      due_date: record.due_date ? dayjs(record.due_date) : null,
    })
    setModalVisible(true)
  }

  const handleDelete = async (id: number) => {
    try {
      await customerReceivableApi.delete(id)
      message.success('删除成功')
      fetchData()
    } catch (error) {
      message.error('删除失败')
    }
  }

  const handleSubmit = async () => {
    try {
      const values = await form.validateFields()
      const { document_date, due_date, ...rest } = values
      
      const submitData = {
        ...rest,
        document_date: document_date?.format('YYYY-MM-DD'),
        due_date: due_date ? due_date.format('YYYY-MM-DD') : null,
      }

      if (editRecord) {
        await customerReceivableApi.update(editRecord.id, submitData)
        message.success('更新成功')
      } else {
        await customerReceivableApi.create(submitData)
        message.success('创建成功')
      }
      setModalVisible(false)
      fetchData()
    } catch (error) {
      message.error('操作失败')
    }
  }

  const handlePayment = (record: CustomerReceivable) => {
    if (record.status === 'completed') {
      message.warning('该记录已结清')
      return
    }
    setPaymentRecord(record)
    paymentForm.resetFields()
    paymentForm.setFieldsValue({
      payment_date: dayjs(),
      payment_method: 'bank',
      amount: record.pending_amount,
    })
    setPaymentModalVisible(true)
  }

  const handlePaymentSubmit = async () => {
    if (!paymentRecord) return
    try {
      const values = await paymentForm.validateFields()
      const { payment_date, ...rest } = values
      
      await customerReceivableApi.receive(paymentRecord.id, {
        ...rest,
        payment_date: payment_date.format('YYYY-MM-DD'),
      })
      message.success('收款成功')
      setPaymentModalVisible(false)
      fetchData()
    } catch (error) {
      message.error('收款失败')
    }
  }

  const statusMap: Record<string, { text: string; color: string }> = {
    pending: { text: '待收款', color: 'orange' },
    partial: { text: '部分收款', color: 'processing' },
    completed: { text: '已结清', color: 'success' },
    overdue: { text: '已逾期', color: 'error' },
    bad_debt: { text: '坏账', color: 'default' },
  }

  const columns: ColumnsType<CustomerReceivable> = [
    {
      title: '业务单号',
      dataIndex: 'business_no',
      key: 'business_no',
    },
    {
      title: '客户',
      dataIndex: 'customer',
      key: 'customer',
      render: (customer: { name: string }) => customer?.name || '-',
    },
    {
      title: '业务类型',
      dataIndex: 'business_type',
      key: 'business_type',
    },
    {
      title: '单据日期',
      dataIndex: 'document_date',
      key: 'document_date',
      render: (date: string) => dayjs(date).format('YYYY-MM-DD'),
    },
    {
      title: '到期日期',
      dataIndex: 'due_date',
      key: 'due_date',
      render: (date: string) => (date ? dayjs(date).format('YYYY-MM-DD') : '-'),
    },
    {
      title: '应收总额',
      dataIndex: 'total_amount',
      key: 'total_amount',
      render: (value: number) => `¥${value.toLocaleString()}`,
    },
    {
      title: '已收金额',
      dataIndex: 'received_amount',
      key: 'received_amount',
      render: (value: number) => `¥${value.toLocaleString()}`,
    },
    {
      title: '待收金额',
      dataIndex: 'pending_amount',
      key: 'pending_amount',
      render: (value: number) => (
        <span style={{ color: value > 0 ? '#ff4d4f' : '#52c41a', fontWeight: 'bold' }}>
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
        <Space size="small">
          <Button type="link" size="small" icon={<EditOutlined />} onClick={() => handleEdit(record)}>
            编辑
          </Button>
          {record.status !== 'completed' && (
            <Button type="link" size="small" icon={<CheckCircleOutlined />} onClick={() => handlePayment(record)}>
              收款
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
        <h2 className="page-header-title">应收账款</h2>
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
        title={editRecord ? '编辑应收账款' : '新增应收账款'}
        open={modalVisible}
        onOk={handleSubmit}
        onCancel={() => setModalVisible(false)}
        destroyOnClose
        width={600}
      >
        <Form form={form} layout="vertical">
          <Form.Item name="business_no" label="业务单号" rules={[{ required: true, message: '请输入业务单号' }]}>
            <Input placeholder="系统自动生成或手动输入" />
          </Form.Item>
          <Form.Item name="business_type" label="业务类型" rules={[{ required: true, message: '请选择业务类型' }]}>
            <Select>
              <Option value="sales">销售</Option>
              <Option value="service">服务</Option>
              <Option value="other">其他</Option>
            </Select>
          </Form.Item>
          <Form.Item name="document_date" label="单据日期" rules={[{ required: true, message: '请选择单据日期' }]}>
            <DatePicker style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="due_date" label="到期日期">
            <DatePicker style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="total_amount" label="应收总额" rules={[{ required: true, message: '请输入应收总额' }]}>
            <InputNumber min={0} precision={2} style={{ width: '100%' }} placeholder="请输入金额" />
          </Form.Item>
          <Form.Item name="source_document" label="来源单据">
            <Input placeholder="可选" />
          </Form.Item>
          <Form.Item name="description" label="说明">
            <TextArea rows={3} placeholder="请输入说明" />
          </Form.Item>
        </Form>
      </Modal>

      <Modal
        title="收款登记"
        open={paymentModalVisible}
        onOk={handlePaymentSubmit}
        onCancel={() => setPaymentModalVisible(false)}
        destroyOnClose
      >
        {paymentRecord && (
          <div>
            <p style={{ marginBottom: 16 }}>
              待收金额：<strong style={{ color: '#ff4d4f' }}>¥{paymentRecord.pending_amount.toLocaleString()}</strong>
            </p>
            <Form form={paymentForm} layout="vertical">
              <Form.Item name="amount" label="收款金额" rules={[{ required: true, message: '请输入收款金额' }]}>
                <InputNumber min={0} max={paymentRecord.pending_amount} precision={2} style={{ width: '100%' }} />
              </Form.Item>
              <Form.Item name="payment_method" label="收款方式" rules={[{ required: true, message: '请选择收款方式' }]}>
                <Select>
                  <Option value="cash">现金</Option>
                  <Option value="bank">银行转账</Option>
                  <Option value="check">支票</Option>
                  <Option value="electronic">电子支付</Option>
                  <Option value="other">其他</Option>
                </Select>
              </Form.Item>
              <Form.Item name="payment_date" label="收款日期" rules={[{ required: true, message: '请选择收款日期' }]}>
                <DatePicker style={{ width: '100%' }} />
              </Form.Item>
              <Form.Item name="reference_no" label="参考号">
                <Input placeholder="支票号/流水号等" />
              </Form.Item>
              <Form.Item name="description" label="说明">
                <TextArea rows={2} placeholder="请输入说明" />
              </Form.Item>
            </Form>
          </div>
        )}
      </Modal>
    </div>
  )
}

export default CustomerReceivable
