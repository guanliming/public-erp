import React, { useEffect, useState } from 'react'
import { Button, Table, Modal, Form, Input, Select, Space, message, Popconfirm, Card, InputNumber } from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined, ReloadOutlined } from '@ant-design/icons'
import type { ColumnsType } from 'antd/es/table'
import { costCategoryApi } from '@/services/finance'
import type { CostCategory } from '@/types'

const { Option } = Select

const CostCategory: React.FC = () => {
  const [data, setData] = useState<CostCategory[]>([])
  const [loading, setLoading] = useState(false)
  const [modalVisible, setModalVisible] = useState(false)
  const [editRecord, setEditRecord] = useState<CostCategory | null>(null)
  const [form] = Form.useForm()

  const fetchData = async () => {
    setLoading(true)
    try {
      const res = await costCategoryApi.list({ page_size: 1000 })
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
      sort: 0,
      is_active: true,
    })
    setModalVisible(true)
  }

  const handleEdit = (record: CostCategory) => {
    setEditRecord(record)
    form.setFieldsValue(record)
    setModalVisible(true)
  }

  const handleDelete = async (id: number) => {
    try {
      await costCategoryApi.delete(id)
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
        await costCategoryApi.update(editRecord.id, values)
        message.success('更新成功')
      } else {
        await costCategoryApi.create(values)
        message.success('创建成功')
      }
      setModalVisible(false)
      fetchData()
    } catch (error) {
      message.error('操作失败')
    }
  }

  const costTypeMap: Record<string, { text: string; color: string }> = {
    direct_material: { text: '直接材料', color: 'blue' },
    direct_labor: { text: '直接人工', color: 'green' },
    manufacturing_overhead: { text: '制造费用', color: 'orange' },
    other: { text: '其他成本', color: 'default' },
  }

  const columns: ColumnsType<CostCategory> = [
    {
      title: '成本分类编码',
      dataIndex: 'code',
      key: 'code',
    },
    {
      title: '成本分类名称',
      dataIndex: 'name',
      key: 'name',
    },
    {
      title: '成本类型',
      dataIndex: 'cost_type',
      key: 'cost_type',
      render: (type: string) => {
        const info = costTypeMap[type] || { text: type, color: 'default' }
        return <span className={`ant-tag ant-tag-${info.color}`}>{info.text}</span>
      },
    },
    {
      title: '排序',
      dataIndex: 'sort',
      key: 'sort',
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
        <h2 className="page-header-title">成本分类</h2>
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
        title={editRecord ? '编辑成本分类' : '新增成本分类'}
        open={modalVisible}
        onOk={handleSubmit}
        onCancel={() => setModalVisible(false)}
        destroyOnClose
      >
        <Form form={form} layout="vertical">
          <Form.Item name="code" label="成本分类编码" rules={[{ required: true, message: '请输入成本分类编码' }]}>
            <Input placeholder="例如：CC001" />
          </Form.Item>
          <Form.Item name="name" label="成本分类名称" rules={[{ required: true, message: '请输入成本分类名称' }]}>
            <Input placeholder="例如：原材料" />
          </Form.Item>
          <Form.Item name="cost_type" label="成本类型" rules={[{ required: true, message: '请选择成本类型' }]}>
            <Select>
              <Option value="direct_material">直接材料</Option>
              <Option value="direct_labor">直接人工</Option>
              <Option value="manufacturing_overhead">制造费用</Option>
              <Option value="other">其他成本</Option>
            </Select>
          </Form.Item>
          <Form.Item name="sort" label="排序" initialValue={0}>
            <InputNumber style={{ width: '100%' }} placeholder="数字越小越靠前" />
          </Form.Item>
          <Form.Item name="is_active" label="是否启用" valuePropName="checked" initialValue={true}>
            <Select>
              <Option value={true}>启用</Option>
              <Option value={false}>禁用</Option>
            </Select>
          </Form.Item>
          <Form.Item name="description" label="描述">
            <Input.TextArea rows={3} placeholder="请输入描述" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default CostCategory
