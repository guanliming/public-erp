import React, { useEffect, useState } from 'react'
import { Button, Table, Modal, Form, Input, Select, Space, message, Popconfirm, Card, InputNumber, TreeSelect } from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined, ReloadOutlined } from '@ant-design/icons'
import type { ColumnsType } from 'antd/es/table'
import { fixedAssetCategoryApi } from '@/services/finance'
import type { FixedAssetCategory } from '@/types'

const { Option } = Select

const FixedAssetCategory: React.FC = () => {
  const [data, setData] = useState<FixedAssetCategory[]>([])
  const [loading, setLoading] = useState(false)
  const [modalVisible, setModalVisible] = useState(false)
  const [editRecord, setEditRecord] = useState<FixedAssetCategory | null>(null)
  const [form] = Form.useForm()

  const fetchData = async () => {
    setLoading(true)
    try {
      const res = await fixedAssetCategoryApi.list({ page_size: 1000 })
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
      default_useful_life: 360,
      default_residual_rate: 5,
      sort: 0,
      is_active: true,
    })
    setModalVisible(true)
  }

  const handleEdit = (record: FixedAssetCategory) => {
    setEditRecord(record)
    form.setFieldsValue({
      ...record,
      parent: record.parent?.id,
    })
    setModalVisible(true)
  }

  const handleDelete = async (id: number) => {
    try {
      await fixedAssetCategoryApi.delete(id)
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
        await fixedAssetCategoryApi.update(editRecord.id, values)
        message.success('更新成功')
      } else {
        await fixedAssetCategoryApi.create(values)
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

  const columns: ColumnsType<FixedAssetCategory> = [
    {
      title: '分类编码',
      dataIndex: 'code',
      key: 'code',
    },
    {
      title: '分类名称',
      dataIndex: 'name',
      key: 'name',
    },
    {
      title: '上级分类',
      dataIndex: 'parent',
      key: 'parent',
      render: (parent: FixedAssetCategory) => parent?.name || '-',
    },
    {
      title: '默认使用年限(月)',
      dataIndex: 'default_useful_life',
      key: 'default_useful_life',
    },
    {
      title: '默认残值率(%)',
      dataIndex: 'default_residual_rate',
      key: 'default_residual_rate',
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
        <h2 className="page-header-title">固定资产分类</h2>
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
        title={editRecord ? '编辑资产分类' : '新增资产分类'}
        open={modalVisible}
        onOk={handleSubmit}
        onCancel={() => setModalVisible(false)}
        destroyOnClose
      >
        <Form form={form} layout="vertical">
          <Form.Item name="parent" label="上级分类">
            <TreeSelect
              treeData={treeData}
              placeholder="选择上级分类（可选）"
              allowClear
              treeDefaultExpandAll
            />
          </Form.Item>
          <Form.Item name="code" label="分类编码" rules={[{ required: true, message: '请输入分类编码' }]}>
            <Input placeholder="例如：FA001" />
          </Form.Item>
          <Form.Item name="name" label="分类名称" rules={[{ required: true, message: '请输入分类名称' }]}>
            <Input placeholder="例如：房屋及建筑物" />
          </Form.Item>
          <Form.Item name="default_useful_life" label="默认使用年限(月)" initialValue={360}>
            <InputNumber min={1} style={{ width: '100%' }} placeholder="例如：360个月" />
          </Form.Item>
          <Form.Item name="default_residual_rate" label="默认残值率(%)" initialValue={5}>
            <InputNumber min={0} max={100} precision={2} style={{ width: '100%' }} placeholder="例如：5%" />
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

export default FixedAssetCategory
