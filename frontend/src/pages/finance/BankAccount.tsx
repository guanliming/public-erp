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
  InputNumber,
  Switch,
} from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined, ReloadOutlined } from '@ant-design/icons'
import type { ColumnsType } from 'antd/es/table'
import { bankAccountApi } from '@/services/finance'
import type { BankAccount } from '@/types'

const { Option } = Select
const { TextArea } = Input

const BankAccount: React.FC = () => {
  const [data, setData] = useState<BankAccount[]>([])
  const [loading, setLoading] = useState(false)
  const [modalVisible, setModalVisible] = useState(false)
  const [editRecord, setEditRecord] = useState<BankAccount | null>(null)
  const [form] = Form.useForm()

  const fetchData = async () => {
    setLoading(true)
    try {
      const res = await bankAccountApi.list({ page_size: 1000 })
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
      currency: 'CNY',
      account_type: 'basic',
      initial_balance: 0,
      is_active: true,
      is_default: false,
    })
    setModalVisible(true)
  }

  const handleEdit = (record: BankAccount) => {
    setEditRecord(record)
    form.setFieldsValue({
      ...record,
      account: record.account?.id,
      department: record.department?.id,
    })
    setModalVisible(true)
  }

  const handleDelete = async (id: number) => {
    try {
      await bankAccountApi.delete(id)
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
        await bankAccountApi.update(editRecord.id, values)
        message.success('更新成功')
      } else {
        await bankAccountApi.create(values)
        message.success('创建成功')
      }
      setModalVisible(false)
      fetchData()
    } catch (error) {
      message.error('操作失败')
    }
  }

  const accountTypeMap: Record<string, { text: string; color: string }> = {
    basic: { text: '基本账户', color: 'blue' },
    general: { text: '一般账户', color: 'green' },
    special: { text: '专用账户', color: 'orange' },
    temporary: { text: '临时账户', color: 'default' },
  }

  const columns: ColumnsType<BankAccount> = [
    {
      title: '银行名称',
      dataIndex: 'bank_name',
      key: 'bank_name',
    },
    {
      title: '分行名称',
      dataIndex: 'branch_name',
      key: 'branch_name',
    },
    {
      title: '账户名称',
      dataIndex: 'account_name',
      key: 'account_name',
    },
    {
      title: '银行账号',
      dataIndex: 'account_no',
      key: 'account_no',
    },
    {
      title: '账户类型',
      dataIndex: 'account_type',
      key: 'account_type',
      render: (type: string) => {
        const info = accountTypeMap[type] || { text: type, color: 'default' }
        return <span className={`ant-tag ant-tag-${info.color}`}>{info.text}</span>
      },
    },
    {
      title: '币种',
      dataIndex: 'currency',
      key: 'currency',
    },
    {
      title: '当前余额',
      dataIndex: 'current_balance',
      key: 'current_balance',
      render: (value: number) => (
        <span style={{ color: value >= 0 ? '#52c41a' : '#ff4d4f', fontWeight: 'bold' }}>
          {value >= 0 ? '+' : ''}¥{value.toLocaleString()}
        </span>
      ),
    },
    {
      title: '默认账户',
      dataIndex: 'is_default',
      key: 'is_default',
      render: (isDefault: boolean) => (isDefault ? <span className="ant-tag ant-tag-green">是</span> : <span className="ant-tag ant-tag-default">否</span>),
    },
    {
      title: '状态',
      dataIndex: 'is_active',
      key: 'is_active',
      render: (active: boolean) => (active ? <span className="ant-tag ant-tag-green">启用</span> : <span className="ant-tag ant-tag-red">禁用</span>),
    },
    {
      title: '操作',
      key: 'action',
      render: (_, record) => (
        <Space size="small">
          <Button type="link" size="small" icon={<EditOutlined />} onClick={() => handleEdit(record)}>
            编辑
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

  return (
    <div>
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h2 className="page-header-title">银行账户</h2>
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
        title={editRecord ? '编辑银行账户' : '新增银行账户'}
        open={modalVisible}
        onOk={handleSubmit}
        onCancel={() => setModalVisible(false)}
        destroyOnClose
        width={600}
      >
        <Form form={form} layout="vertical">
          <Form.Item name="bank_name" label="银行名称" rules={[{ required: true, message: '请输入银行名称' }]}>
            <Input placeholder="例如：中国工商银行" />
          </Form.Item>
          <Form.Item name="branch_name" label="分行名称">
            <Input placeholder="例如：北京朝阳支行" />
          </Form.Item>
          <Form.Item name="account_name" label="账户名称" rules={[{ required: true, message: '请输入账户名称' }]}>
            <Input placeholder="例如：公司基本户" />
          </Form.Item>
          <Form.Item name="account_no" label="银行账号" rules={[{ required: true, message: '请输入银行账号' }]}>
            <Input placeholder="请输入银行账号" />
          </Form.Item>
          <Form.Item name="account_type" label="账户类型" initialValue="basic">
            <Select>
              <Option value="basic">基本账户</Option>
              <Option value="general">一般账户</Option>
              <Option value="special">专用账户</Option>
              <Option value="temporary">临时账户</Option>
            </Select>
          </Form.Item>
          <Form.Item name="currency" label="币种" initialValue="CNY">
            <Input placeholder="例如：CNY、USD" />
          </Form.Item>
          <Form.Item name="initial_balance" label="初始余额" initialValue={0}>
            <InputNumber precision={2} style={{ width: '100%' }} placeholder="请输入初始余额" />
          </Form.Item>
          <Form.Item name="is_default" label="是否默认账户" valuePropName="checked" initialValue={false}>
            <Switch />
          </Form.Item>
          <Form.Item name="is_active" label="是否启用" valuePropName="checked" initialValue={true}>
            <Switch />
          </Form.Item>
          <Form.Item name="description" label="说明">
            <TextArea rows={2} placeholder="请输入说明" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default BankAccount
