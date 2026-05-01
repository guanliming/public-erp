import React, { useEffect, useState } from 'react'
import { Button, Table, Modal, Form, Input, Select, Space, message, Popconfirm, Card, InputNumber, Switch, Tabs } from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined, ReloadOutlined, CheckCircleOutlined, CloseCircleOutlined } from '@ant-design/icons'
import type { ColumnsType } from 'antd/es/table'
import { productApi, productCategoryApi, supplierApi, warehouseApi, inventoryApi } from '@/services/supplyChain'
import type { Product, ProductCategory, Inventory } from '@/types'

const { Option } = Select
const { TabPane } = Tabs

const ProductManagement: React.FC = () => {
  const [data, setData] = useState<Product[]>([])
  const [categories, setCategories] = useState<ProductCategory[]>([])
  const [suppliers, setSuppliers] = useState<any[]>([])
  const [warehouses, setWarehouses] = useState<any[]>([])
  const [loading, setLoading] = useState(false)
  const [modalVisible, setModalVisible] = useState(false)
  const [editRecord, setEditRecord] = useState<Product | null>(null)
  const [form] = Form.useForm()

  const [inventoryModalVisible, setInventoryModalVisible] = useState(false)
  const [selectedProduct, setSelectedProduct] = useState<Product | null>(null)
  const [inventoryList, setInventoryList] = useState<Inventory[]>([])

  const fetchData = async () => {
    setLoading(true)
    try {
      const [productsRes, categoriesRes, suppliersRes, warehousesRes] = await Promise.all([
        productApi.list({ page_size: 1000 }),
        productCategoryApi.list({ page_size: 1000 }),
        supplierApi.getActive(),
        warehouseApi.getActive(),
      ])
      setData(productsRes.results)
      setCategories(categoriesRes.results)
      setSuppliers(Array.isArray(suppliersRes) ? suppliersRes : [])
      setWarehouses(Array.isArray(warehousesRes) ? warehousesRes : [])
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

  const handleEdit = (record: Product) => {
    setEditRecord(record)
    form.setFieldsValue({
      ...record,
      category: record.category?.id,
      default_warehouse: record.default_warehouse?.id,
      default_supplier: record.default_supplier?.id,
    })
    setModalVisible(true)
  }

  const handleDelete = async (id: number) => {
    try {
      await productApi.softDelete(id)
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
        await productApi.update(editRecord.id, values)
        message.success('更新成功')
      } else {
        await productApi.create(values)
        message.success('创建成功')
      }
      setModalVisible(false)
      fetchData()
    } catch (error) {
      message.error('操作失败')
    }
  }

  const handleViewInventory = async (record: Product) => {
    setSelectedProduct(record)
    try {
      const res = await inventoryApi.getByProduct(record.id)
      setInventoryList(Array.isArray(res) ? res : [])
    } catch (error) {
      setInventoryList([])
    }
    setInventoryModalVisible(true)
  }

  const productTypeMap: Record<string, { text: string; color: string }> = {
    finished: { text: '产成品', color: 'blue' },
    raw: { text: '原材料', color: 'green' },
    semi: { text: '半成品', color: 'orange' },
    purchased: { text: '外购件', color: 'purple' },
    packaging: { text: '包装物', color: 'cyan' },
    tool: { text: '工具', color: 'magenta' },
    equipment: { text: '设备', color: 'gold' },
    other: { text: '其他', color: 'default' },
  }

  const statusMap: Record<string, { text: string; color: string }> = {
    active: { text: '正常', color: 'green' },
    inactive: { text: '停用', color: 'red' },
    obsolete: { text: '淘汰', color: 'orange' },
  }

  const columns: ColumnsType<Product> = [
    {
      title: '产品编码',
      dataIndex: 'code',
      key: 'code',
      width: 120,
      fixed: 'left',
    },
    {
      title: '产品名称',
      dataIndex: 'name',
      key: 'name',
      width: 150,
      ellipsis: true,
      fixed: 'left',
    },
    {
      title: '规格型号',
      dataIndex: 'specification',
      key: 'specification',
      width: 120,
      ellipsis: true,
    },
    {
      title: '分类',
      dataIndex: 'category_name',
      key: 'category_name',
      width: 100,
    },
    {
      title: '产品类型',
      dataIndex: 'product_type',
      key: 'product_type',
      width: 80,
      render: (type: string) => {
        const info = productTypeMap[type] || { text: type, color: 'default' }
        return <span className={`ant-tag ant-tag-${info.color}`}>{info.text}</span>
      },
    },
    {
      title: '计量单位',
      dataIndex: 'unit',
      key: 'unit',
      width: 80,
    },
    {
      title: '采购单价',
      dataIndex: 'purchase_price',
      key: 'purchase_price',
      width: 100,
      render: (val: number) => val?.toLocaleString(),
    },
    {
      title: '销售单价',
      dataIndex: 'sales_price',
      key: 'sales_price',
      width: 100,
      render: (val: number) => val?.toLocaleString(),
    },
    {
      title: '成本价',
      dataIndex: 'cost_price',
      key: 'cost_price',
      width: 100,
      render: (val: number) => val?.toLocaleString(),
    },
    {
      title: '安全库存',
      dataIndex: 'safety_stock',
      key: 'safety_stock',
      width: 90,
    },
    {
      title: '批次管理',
      dataIndex: 'is_batch_managed',
      key: 'is_batch_managed',
      width: 80,
      render: (val: boolean) => val ? '是' : '否',
    },
    {
      title: '序列号管理',
      dataIndex: 'is_serial_managed',
      key: 'is_serial_managed',
      width: 90,
      render: (val: boolean) => val ? '是' : '否',
    },
    {
      title: '有效期管理',
      dataIndex: 'is_expiry_managed',
      key: 'is_expiry_managed',
      width: 90,
      render: (val: boolean) => val ? '是' : '否',
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 70,
      render: (status: string) => {
        const info = statusMap[status] || { text: status, color: 'default' }
        return <span className={`ant-tag ant-tag-${info.color}`}>{info.text}</span>
      },
    },
    {
      title: '操作',
      key: 'action',
      width: 180,
      fixed: 'right',
      render: (_, record) => (
        <Space size="small">
          <Button type="link" size="small" icon={<EditOutlined />} onClick={() => handleEdit(record)}>
            编辑
          </Button>
          <Button type="link" size="small" onClick={() => handleViewInventory(record)}>
            库存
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

  const inventoryColumns: ColumnsType<Inventory> = [
    {
      title: '仓库',
      dataIndex: 'warehouse_name',
      key: 'warehouse_name',
    },
    {
      title: '库位',
      dataIndex: 'location_code',
      key: 'location_code',
    },
    {
      title: '批次',
      dataIndex: 'batch_no',
      key: 'batch_no',
    },
    {
      title: '库存数量',
      dataIndex: 'quantity',
      key: 'quantity',
    },
    {
      title: '预留数量',
      dataIndex: 'reserved_quantity',
      key: 'reserved_quantity',
    },
    {
      title: '可用数量',
      dataIndex: 'available_quantity',
      key: 'available_quantity',
    },
    {
      title: '单位成本',
      dataIndex: 'unit_cost',
      key: 'unit_cost',
      render: (val: number) => val?.toLocaleString(),
    },
    {
      title: '总成本',
      dataIndex: 'total_cost',
      key: 'total_cost',
      render: (val: number) => val?.toLocaleString(),
    },
  ]

  const buildCategoryTree = (categories: ProductCategory[], parentId?: number): ProductCategory[] => {
    return categories
      .filter((cat) => (parentId ? cat.parent?.id === parentId : !cat.parent))
      .sort((a, b) => (a.sort || 0) - (b.sort || 0))
  }

  return (
    <div>
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h2 className="page-header-title">产品管理</h2>
        <Space>
          <Button icon={<ReloadOutlined />} onClick={fetchData}>
            刷新
          </Button>
          <Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>
            新增产品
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
          scroll={{ x: 1800 }}
        />
      </Card>

      <Modal
        title={editRecord ? '编辑产品' : '新增产品'}
        open={modalVisible}
        onOk={handleSubmit}
        onCancel={() => setModalVisible(false)}
        destroyOnClose
        width={900}
      >
        <Form form={form} layout="vertical">
          <Tabs defaultActiveKey="basic">
            <TabPane tab="基本信息" key="basic">
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '16px' }}>
                <Form.Item name="code" label="产品编码" rules={[{ required: true, message: '请输入' }]}>
                  <Input placeholder="例如：PROD001" />
                </Form.Item>
                <Form.Item name="name" label="产品名称" rules={[{ required: true, message: '请输入' }]}>
                  <Input placeholder="请输入产品名称" />
                </Form.Item>
                <Form.Item name="short_name" label="简称">
                  <Input placeholder="请输入简称" />
                </Form.Item>
                <Form.Item name="category" label="产品分类">
                  <Select placeholder="请选择" allowClear>
                    {categories.map((cat) => (
                      <Option key={cat.id} value={cat.id}>
                        {cat.name}
                      </Option>
                    ))}
                  </Select>
                </Form.Item>
                <Form.Item name="product_type" label="产品类型" rules={[{ required: true, message: '请选择' }]} initialValue="finished">
                  <Select>
                    <Option value="finished">产成品</Option>
                    <Option value="raw">原材料</Option>
                    <Option value="semi">半成品</Option>
                    <Option value="purchased">外购件</Option>
                    <Option value="packaging">包装物</Option>
                    <Option value="tool">工具</Option>
                    <Option value="equipment">设备</Option>
                    <Option value="other">其他</Option>
                  </Select>
                </Form.Item>
                <Form.Item name="specification" label="规格型号">
                  <Input placeholder="请输入规格型号" />
                </Form.Item>
                <Form.Item name="unit" label="计量单位" rules={[{ required: true, message: '请输入' }]} initialValue="个">
                  <Input placeholder="例如：个、件、台、kg" />
                </Form.Item>
                <Form.Item name="auxiliary_unit" label="辅助单位">
                  <Input placeholder="请输入辅助单位" />
                </Form.Item>
                <Form.Item name="conversion_factor" label="换算系数" initialValue={1}>
                  <InputNumber style={{ width: '100%' }} min={0} placeholder="辅助单位与主单位的换算系数" />
                </Form.Item>
                <Form.Item name="brand" label="品牌">
                  <Input placeholder="请输入品牌" />
                </Form.Item>
                <Form.Item name="origin" label="产地">
                  <Input placeholder="请输入产地" />
                </Form.Item>
                <Form.Item name="weight" label="重量">
                  <InputNumber style={{ width: '100%' }} min={0} placeholder="单位：kg" />
                </Form.Item>
                <Form.Item name="volume" label="体积">
                  <InputNumber style={{ width: '100%' }} min={0} placeholder="单位：m³" />
                </Form.Item>
              </div>
            </TabPane>
            <TabPane tab="价格信息" key="price">
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '16px' }}>
                <Form.Item name="purchase_price" label="采购单价" initialValue={0}>
                  <InputNumber style={{ width: '100%' }} min={0} placeholder="请输入采购单价" />
                </Form.Item>
                <Form.Item name="sales_price" label="销售单价" initialValue={0}>
                  <InputNumber style={{ width: '100%' }} min={0} placeholder="请输入销售单价" />
                </Form.Item>
                <Form.Item name="cost_price" label="成本价" initialValue={0}>
                  <InputNumber style={{ width: '100%' }} min={0} placeholder="请输入成本价" />
                </Form.Item>
              </div>
            </TabPane>
            <TabPane tab="库存管理" key="inventory">
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '16px' }}>
                <Form.Item name="safety_stock" label="安全库存" initialValue={0}>
                  <InputNumber style={{ width: '100%' }} min={0} placeholder="安全库存阈值" />
                </Form.Item>
                <Form.Item name="minimum_order_qty" label="最小订货量" initialValue={0}>
                  <InputNumber style={{ width: '100%' }} min={0} placeholder="最小采购/生产数量" />
                </Form.Item>
                <Form.Item name="maximum_order_qty" label="最大订货量" initialValue={0}>
                  <InputNumber style={{ width: '100%' }} min={0} placeholder="最大采购/生产数量" />
                </Form.Item>
                <Form.Item name="lead_time" label="提前期(天)">
                  <InputNumber style={{ width: '100%' }} min={0} placeholder="采购/生产提前期" />
                </Form.Item>
                <Form.Item name="shelf_life" label="保质期(天)">
                  <InputNumber style={{ width: '100%' }} min={0} placeholder="仅在有效期管理时使用" />
                </Form.Item>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '16px' }}>
                <Form.Item name="default_warehouse" label="默认仓库">
                  <Select placeholder="请选择" allowClear>
                    {warehouses.map((wh) => (
                      <Option key={wh.id} value={wh.id}>
                        {wh.name}
                      </Option>
                    ))}
                  </Select>
                </Form.Item>
                <Form.Item name="default_supplier" label="默认供应商">
                  <Select placeholder="请选择" allowClear>
                    {suppliers.map((sup) => (
                      <Option key={sup.id} value={sup.id}>
                        {sup.name}
                      </Option>
                    ))}
                  </Select>
                </Form.Item>
              </div>
              <Form.Item label="库存管理选项">
                <Space wrap>
                  <Form.Item name="is_batch_managed" valuePropName="checked" noStyle initialValue={false}>
                    <Switch checkedChildren="批次管理" unCheckedChildren="批次管理" />
                  </Form.Item>
                  <Form.Item name="is_serial_managed" valuePropName="checked" noStyle initialValue={false}>
                    <Switch checkedChildren="序列号管理" unCheckedChildren="序列号管理" />
                  </Form.Item>
                  <Form.Item name="is_expiry_managed" valuePropName="checked" noStyle initialValue={false}>
                    <Switch checkedChildren="有效期管理" unCheckedChildren="有效期管理" />
                  </Form.Item>
                </Space>
              </Form.Item>
            </TabPane>
            <TabPane tab="状态" key="status">
              <Form.Item name="status" label="状态" rules={[{ required: true, message: '请选择' }]} initialValue="active">
                <Select>
                  <Option value="active">正常</Option>
                  <Option value="inactive">停用</Option>
                  <Option value="obsolete">淘汰</Option>
                </Select>
              </Form.Item>
              <Form.Item name="description" label="描述">
                <Input.TextArea rows={4} placeholder="请输入描述" />
              </Form.Item>
            </TabPane>
          </Tabs>
        </Form>
      </Modal>

      <Modal
        title={`库存查询 - ${selectedProduct?.name || ''}`}
        open={inventoryModalVisible}
        onCancel={() => setInventoryModalVisible(false)}
        footer={null}
        destroyOnClose
        width={900}
      >
        <Table
          columns={inventoryColumns}
          dataSource={inventoryList}
          rowKey="id"
          bordered
          pagination={false}
        />
      </Modal>
    </div>
  )
}

export default ProductManagement
