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
import { PlusOutlined, EditOutlined, DeleteOutlined, ReloadOutlined } from '@ant-design/icons'
import type { ColumnsType } from 'antd/es/table'
import dayjs from 'dayjs'
import { bankTransactionApi, bankAccountApi } from '@/services/finance'
import type { BankTransaction, BankAccount } from '@/types'

const { Option } = Select
const { TextArea } = Input

const BankTransaction: React.FC = () => {
  const [data, setData] = useState<BankTransaction[]>([])
  const [bankAccounts, setBankAccounts] = useState<BankAccount[]>([])
  const [loading, setLoading] = useState(false)
  const [modalVisible, setModalVisible] = useState(false)
  const [editRecord, setEditRecord] = useState<BankTransaction | null>(null)
  const [form] = Form.useForm()

  const fetchData = async () => {
    setLoading(true)
    try {
      const [transRes, accountsRes] = await Promise.all([
        bankTransactionApi.list({ page_size: 1000 }),
        bankAccountApi.list({ page_size: 1000 }),
      ])
      setData(transRes.results)
      setBankAccounts(accountsRes.results)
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
      transaction_date: dayjs(),
      transaction_type: 'income',
    })
    setModalVisible(true)
  }

  const handleEdit = (record: BankTransaction) => {
    if (record.is_reconciled) {
      message.warning('已对账的交易记录不能编辑')
      return
    }
    setEditRecord(record)
    form.setFieldsValue({
      ...record,
      bank_account: record.bank_account?.id,
      transaction_date: dayjs(record.transaction_date),
    })
    setModalVisible(true)
  }

  const handleDelete = async (id: number) => {
    try {
      await bankTransactionApi.delete(id)
      message.success('删除成功')
      fetchData()
    } catch (error) {
      message.error('删除失败')
    }
  }

  const handleSubmit = async () => {
    try {
      const values = await form.validateFields()
      const { transaction_date, ...rest } = values
      
      const submitData = {
        ...rest,
        transaction_date: transaction_date?.format('YYYY-MM-DD'),
      }

      if (editRecord) {
        await bankTransactionApi.update(editRecord.id, submitData)
        message.success('更新成功')
      } else {
        await bankTransactionApi.create(submitData)
        message.success('创建成功')
      }
      setModalVisible(false)
      fetchData()
    } catch (error) {
      message.error('操作失败')
    }
  }

  const transactionTypeMap: Record<string, { text: string; color: string }> = {
    income: { text: '收入', color: 'green' },
    expense: { text: '支出', color: 'red' },
    transfer: { text: '转账', color: 'blue' },
  }

  const columns: ColumnsType<BankTransaction> = [
    {
      title: '交易单号',
      dataIndex: 'transaction_no',
      key: 'transaction_no',
    },
    {
      title: '交易日期',
      dataIndex: 'transaction_date',
      key: 'transaction_date',
      render: (date: string) => dayjs(date).format('YYYY-MM-DD'),
    },
    {
      title: '银行账户',
      dataIndex: 'bank_account',
      key: 'bank_account',
      render: (account: BankAccount) => `${account?.bank_name} - ${account?.account_no?.slice(-4) || ''}`,
    },
    {
      title: '交易类型',
      dataIndex: 'transaction_type',
      key: 'transaction_type',
      render: (type: string) => {
        const info = transactionTypeMap[type] || { text: type, color: 'default' }
        return <span className={`ant-tag ant-tag-${info.color}`}>{info.text}</span>
      },
    },
    {
      title: '交易金额',
      dataIndex: 'amount',
      key: 'amount',
      render: (amount: number, record) => {
        const color = record.transaction_type === 'income' ? '#52c41a' : '#ff4d4f'
        const sign = record.transaction_type === 'income' ? '+' : '-'
        return (
          <span style={{ color, fontWeight: 'bold' }}>
            {sign}¥{amount.toLocaleString()}
          </span>
        )
      },
    },
    {
      title: '对方名称',
      dataIndex: 'counterparty_name',
      key: 'counterparty_name',
    },
    {
      title: '对方账号',
      dataIndex: 'counterparty_account',
      key: 'counterparty_account',
    },
    {
      title: '参考号',
      dataIndex: 'reference_no',
      key: 'reference_no',
    },
    {
      title: '是否对账',
      dataIndex: 'is_reconciled',
      key: 'is_reconciled',
      render: (reconciled: boolean) => (reconciled ? <span className="ant-tag ant-tag-green">已对账</span> : <span className="ant-tag ant-tag-orange">未对账</span>),
    },
    {
      title: '操作',
      key: 'action',
      render: (_, record) => (
        <Space size="small">
          {!record.is_reconciled && (
            <Button type="link" size="small" icon={<EditOutlined />} onClick={() => handleEdit(record)}>
              编辑
            </Button>
          )}
          {!record.is_reconciled && (
            <Popconfirm title="确定要删除吗？" onConfirm={() => handleDelete(record.id)}>
              <Button type="link" size="small" danger icon={<DeleteOutlined />}>
                删除
              </Button>
            </Popconfirm>
          )}
        </Space>
      ),
    },
  ]

  return (
    <div>
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h2 className="page-header-title">银行交易记录</h2>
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
        title={editRecord ? '编辑交易记录' : '新增交易记录'}
        open={modalVisible}
        onOk={handleSubmit}
        onCancel={() => setModalVisible(false)}
        destroyOnClose
        width={600}
      >
        <Form form={form} layout="vertical">
          <Form.Item name="bank_account" label="银行账户" rules={[{ required: true, message: '请选择银行账户' }]}>
            <Select placeholder="请选择">
              {bankAccounts.map((acc) => (
                <Option key={acc.id} value={acc.id}>
                  {acc.bank_name} - {acc.account_no}
                </Option>
              ))}
            </Select>
          </Form.Item>
          <Form.Item name="transaction_type" label="交易类型" rules={[{ required: true, message: '请选择交易类型' }]}>
            <Select>
              <Option value="income">收入</Option>
              <Option value="expense">支出</Option>
              <Option value="transfer">转账</Option>
            </Select>
          </Form.Item>
          <Form.Item name="transaction_date" label="交易日期" rules={[{ required: true, message: '请选择交易日期' }]}>
            <DatePicker style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="amount" label="交易金额" rules={[{ required: true, message: '请输入交易金额' }]}>
            <InputNumber min={0} precision={2} style={{ width: '100%' }} placeholder="请输入金额" />
          </Form.Item>
          <Form.Item name="counterparty_name" label="对方名称">
            <Input placeholder="请输入对方名称" />
          </Form.Item>
          <Form.Item name="counterparty_account" label="对方账号">
            <Input placeholder="请输入对方账号" />
          </Form.Item>
          <Form.Item name="counterparty_bank" label="对方银行">
            <Input placeholder="请输入对方银行" />
          </Form.Item>
          <Form.Item name="reference_no" label="参考号">
            <Input placeholder="支票号/流水号等" />
          </Form.Item>
          <Form.Item name="description" label="交易摘要">
            <TextArea rows={2} placeholder="请输入交易摘要" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default BankTransaction
