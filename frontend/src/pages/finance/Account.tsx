import React, { useEffect, useState } from 'react'
import { Button, Table, Modal, Form, Input, Select, Space, message, Popconfirm, Card, Switch, InputNumber, TreeSelect } from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined, ReloadOutlined } from '@ant-design/icons'
import type { ColumnsType } from 'antd/es/table'
import { accountApi, accountCategoryApi } from '@/services/finance'
import type { Account, AccountCategory } from '@/types'

const { Option } = Select

const Account: React.FC = () => {
  const [data, setData] = useState<Account[]>([])
  const [categories, setCategories] = useState<AccountCategory[]>([])
  const [loading, setLoading] = useState(false)
  const [modalVisible, setModalVisible] = useState(false)
  const [editRecord, setEditRecord] = useState<Account | null>(null)
  const [form] = Form.useForm()

  const fetchData = async () => {
    setLoading(true)
    try {
      const [accountsRes, categoriesRes] = await Promise.all([
        accountApi.list({ page_size: 1000, show_inactive: true }),
        accountCategoryApi.list({ page_size: 1000 }),
      ])
      setData(accountsRes.results)
      setCategories(categoriesRes.results)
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

  const handleEdit = (record: Account) => {
    setEditRecord(record)
    form.setFieldsValue({
      ...record,
      category: record.category?.id,
      parent: record.parent?.id,
    })
    setModalVisible(true)
  }

  const handleDelete = async (id: number) => {
    try {
      await accountApi.delete(id)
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
        await accountApi.update(editRecord.id, values)
        message.success('更新成功')
      } else {
        await accountApi.create(values)
        message.success('创建成功')
      }
      setModalVisible(false)
      fetchData()
    } catch (error) {
      message.error('操作失败')
    }
  }

  const accountTypeMap: Record<string, { text: string; color: string }> = {
    asset: { text: '资产类', color: 'blue' },
    liability: { text: '负债类', color: 'red' },
    equity: { text: '权益类', color: 'green' },
    cost: { text: '成本类', color: 'orange' },
    revenue: { text: '收入类', color: 'cyan' },
    expense: { text: '费用类', color: 'purple' },
  }

  const columns: ColumnsType<Account> = [
    {
      title: '科目编码',
      dataIndex: 'code',
      key: 'code',
    },
    {
      title: '科目名称',
      dataIndex: 'name',
      key: 'name',
    },
    {
      title: '科目类型',
      dataIndex: 'account_type',
      key: 'account_type',
      render: (type: string) => {
        const info = accountTypeMap[type] || { text: type, color: 'default' }
        return <span className={`ant-tag ant-tag-${info.color}`}>{info.text}</span>
      },
    },
    {
      title: '级别',
      dataIndex: 'level',
      key: 'level',
      render: (level: number) => `${level}级`,
    },
    {
      title: '余额方向',
      dataIndex: 'balance_direction',
      key: 'balance_direction',
      render: (direction: string) => (direction === 'debit' ? '借方' : '贷方'),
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

  const accountTreeData = data.map((item) => ({
    title: `${item.code} - ${item.name}`,
    value: item.id,
    key: item.id,
  }))

  return (
    <div>
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h2 className="page-header-title">会计科目</h2>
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
        title={editRecord ? '编辑会计科目' : '新增会计科目'}
        open={modalVisible}
        onOk={handleSubmit}
        onCancel={() => setModalVisible(false)}
        destroyOnClose
        width={700}
      >
        <Form form={form} layout="vertical">
          <Form.Item name="parent" label="上级科目">
            <TreeSelect
              treeData={accountTreeData}
              placeholder="选择上级科目（可选）"
              allowClear
              treeDefaultExpandAll
            />
          </Form.Item>
          <Form.Item name="category" label="科目分类" rules={[{ required: true, message: '请选择科目分类' }]}>
            <Select placeholder="请选择">
              {categories.map((cat) => (
                <Option key={cat.id} value={cat.id}>
                  {cat.name}
                </Option>
              ))}
            </Select>
          </Form.Item>
          <Form.Item name="code" label="科目编码" rules={[{ required: true, message: '请输入科目编码' }]}>
            <Input placeholder="例如：1001" />
          </Form.Item>
          <Form.Item name="name" label="科目名称" rules={[{ required: true, message: '请输入科目名称' }]}>
            <Input placeholder="例如：库存现金" />
          </Form.Item>
          <Form.Item name="account_type" label="科目类型" rules={[{ required: true, message: '请选择科目类型' }]}>
            <Select>
              <Option value="asset">资产类</Option>
              <Option value="liability">负债类</Option>
              <Option value="equity">权益类</Option>
              <Option value="cost">成本类</Option>
              <Option value="revenue">收入类</Option>
              <Option value="expense">费用类</Option>
            </Select>
          </Form.Item>
          <Form.Item name="level" label="科目级别" rules={[{ required: true, message: '请选择科目级别' }]} initialValue={1}>
            <Select>
              <Option value={1}>一级科目</Option>
              <Option value={2}>二级科目</Option>
              <Option value={3}>三级科目</Option>
              <Option value={4}>四级科目</Option>
            </Select>
          </Form.Item>
          <Form.Item name="balance_direction" label="余额方向" rules={[{ required: true, message: '请选择余额方向' }]}>
            <Select>
              <Option value="debit">借方</Option>
              <Option value="credit">贷方</Option>
            </Select>
          </Form.Item>
          <Form.Item label="辅助核算">
            <Space wrap>
              <Form.Item name="is_bank_account" valuePropName="checked" noStyle>
                <Switch checkedChildren="银行" unCheckedChildren="银行" />
              </Form.Item>
              <Form.Item name="is_cash_account" valuePropName="checked" noStyle>
                <Switch checkedChildren="现金" unCheckedChildren="现金" />
              </Form.Item>
              <Form.Item name="is_customer_account" valuePropName="checked" noStyle>
                <Switch checkedChildren="客户" unCheckedChildren="客户" />
              </Form.Item>
              <Form.Item name="is_supplier_account" valuePropName="checked" noStyle>
                <Switch checkedChildren="供应商" unCheckedChildren="供应商" />
              </Form.Item>
              <Form.Item name="is_employee_account" valuePropName="checked" noStyle>
                <Switch checkedChildren="个人" unCheckedChildren="个人" />
              </Form.Item>
              <Form.Item name="is_project_account" valuePropName="checked" noStyle>
                <Switch checkedChildren="项目" unCheckedChildren="项目" />
              </Form.Item>
              <Form.Item name="is_department_account" valuePropName="checked" noStyle>
                <Switch checkedChildren="部门" unCheckedChildren="部门" />
              </Form.Item>
              <Form.Item name="is_quantity_account" valuePropName="checked" noStyle>
                <Switch checkedChildren="数量" unCheckedChildren="数量" />
              </Form.Item>
            </Space>
          </Form.Item>
          <Form.Item name="unit" label="计量单位" dependencies={['is_quantity_account']}>
            <Input placeholder="数量核算时填写" />
          </Form.Item>
          <Form.Item name="sort" label="排序" initialValue={0}>
            <InputNumber style={{ width: '100%' }} placeholder="数字越小越靠前" />
          </Form.Item>
          <Form.Item name="is_active" label="是否启用" valuePropName="checked" initialValue={true}>
            <Switch />
          </Form.Item>
          <Form.Item name="description" label="描述">
            <Input.TextArea rows={3} placeholder="请输入描述" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default Account
