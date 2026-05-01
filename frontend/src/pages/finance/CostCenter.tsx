import React, { useEffect, useState } from 'react'
import { Button, Table, Modal, Form, Input, Select, Space, message, Popconfirm, Card, InputNumber, TreeSelect } from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined, ReloadOutlined } from '@ant-design/icons'
import type { ColumnsType } from 'antd/es/table'
import { costCenterApi } from '@/services/finance'
import type { CostCenter } from '@/types'

const { Option } = Select

const CostCenter: React.FC = () => {
  const [data, setData] = useState<CostCenter[]>([])
  const [loading, setLoading] = useState(false)
  const [modalVisible, setModalVisible] = useState(false)
  const [editRecord, setEditRecord] = useState<CostCenter | null>(null)
  const [form] = Form.useForm()

  const fetchData = async () => {
    setLoading(true)
    try {
      const res = await costCenterApi.list({ page_size: 1000 })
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

  const handleEdit = (record: CostCenter) => {
    setEditRecord(record)
    form.setFieldsValue({
      ...record,
      parent: record.parent?.id,
      department: record.department?.id,
    })
    setModalVisible(true)
  }

  const handleDelete = async (id: number) => {
    try {
      await costCenterApi.delete(id)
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
        await costCenterApi.update(editRecord.id, values)
        message.success('更新成功')
      } else {
        await costCenterApi.create(values)
        message.success('创建成功')
      }
      setModalVisible(false)
      fetchData()
    } catch (error) {
      message.error('操作失败')
    }
  }

  const treeData = data.map((item) => ({
    title: `${item.code} - ${item.name}`,
    value: item.id,
    key: item.id,
  }))

  const columns: ColumnsType<CostCenter> = [
    {
      title: '成本中心编码',
      dataIndex: 'code',
      key: 'code',
    },
    {
      title: '成本中心名称',
      dataIndex: 'name',
      key: 'name',
    },
    {
      title: '上级成本中心',
      dataIndex: 'parent',
      key: 'parent',
      render: (parent: CostCenter) => parent?.name || '-',
    },
    {
      title: '关联部门',
      dataIndex: 'department',
      key: 'department',
      render: (dept: { name: string }) => dept?.name || '-',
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
        <h2 className="page-header-title">成本中心</h2>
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
        title={editRecord ? '编辑成本中心' : '新增成本中心'}
        open={modalVisible}
        onOk={handleSubmit}
        onCancel={() => setModalVisible(false)}
        destroyOnClose
      >
        <Form form={form} layout="vertical">
          <Form.Item name="parent" label="上级成本中心">
            <TreeSelect
              treeData={treeData}
              placeholder="选择上级成本中心（可选）"
              allowClear
              treeDefaultExpandAll
            />
          </Form.Item>
          <Form.Item name="code" label="成本中心编码" rules={[{ required: true, message: '请输入成本中心编码' }]}>
            <Input placeholder="例如：CC001" />
          </Form.Item>
          <Form.Item name="name" label="成本中心名称" rules={[{ required: true, message: '请输入成本中心名称' }]}>
            <Input placeholder="例如：财务部" />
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

export default CostCenter
