import React, { useEffect, useState } from 'react'
import { Button, Table, Modal, Form, Input, Select, Space, message, Popconfirm, Card, InputNumber, DatePicker, Descriptions, Tag, Drawer, Divider } from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined, ReloadOutlined, EyeOutlined, CheckCircleOutlined } from '@ant-design/icons'
import type { ColumnsType } from 'antd/es/table'
import dayjs from 'dayjs'
import { salesOrderApi, warehouseApi, productApi } from '@/services/supplyChain'
import type { SalesOrder, SalesOrderItem, Warehouse, Product } from '@/types'

const { Option } = Select
const { TextArea } = Input

const SalesOrderManagement: React.FC = () => {
  const [data, setData] = useState<SalesOrder[]>([])
  const [warehouses, setWarehouses] = useState<Warehouse[]>([])
  const [products, setProducts] = useState<Product[]>([])
  const [loading, setLoading] = useState(false)
  const [modalVisible, setModalVisible] = useState(false)
  const [editRecord, setEditRecord] = useState<SalesOrder | null>(null)
  const [form] = Form.useForm()

  const [detailDrawerVisible, setDetailDrawerVisible] = useState(false)
  const [selectedOrder, setSelectedOrder] = useState<SalesOrder | null>(null)

  const fetchData = async () => {
    setLoading(true)
    try {
      const [ordersRes, warehousesRes, productsRes] = await Promise.all([
        salesOrderApi.list({ page_size: 1000 }),
        warehouseApi.getActive(),
        productApi.getActive(),
      ])
      setData(ordersRes.results)
      setWarehouses(Array.isArray(warehousesRes) ? warehousesRes : [])
      setProducts(Array.isArray(productsRes) ? productsRes : [])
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
      order_date: dayjs(),
      currency: 'CNY',
      exchange_rate: 1,
      tax_rate: 13,
      subtotal: 0,
      tax_amount: 0,
      freight: 0,
      discount: 0,
      total_amount: 0,
    })
    setModalVisible(true)
  }

  const handleEdit = (record: SalesOrder) => {
    if (!['draft', 'submitted'].includes(record.status)) {
      message.warning('该状态的销售订单不可编辑')
      return
    }
    setEditRecord(record)
    form.setFieldsValue({
      ...record,
      customer: record.customer?.id,
      warehouse: record.warehouse?.id,
      order_date: record.order_date ? dayjs(record.order_date) : undefined,
      delivery_date: record.delivery_date ? dayjs(record.delivery_date) : undefined,
    })
    setModalVisible(true)
  }

  const handleDelete = async (id: number) => {
    try {
      await salesOrderApi.softDelete(id)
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
        await salesOrderApi.update(editRecord.id, values)
        message.success('更新成功')
      } else {
        await salesOrderApi.create(values)
        message.success('创建成功')
      }
      setModalVisible(false)
      fetchData()
    } catch (error) {
      message.error('操作失败')
    }
  }

  const handleViewDetail = (record: SalesOrder) => {
    setSelectedOrder(record)
    setDetailDrawerVisible(true)
  }

  const handleStatusChange = async (record: SalesOrder, action: string) => {
    try {
      switch (action) {
        case 'submit':
          await salesOrderApi.submit(record.id)
          break
        case 'approve':
          await salesOrderApi.approve(record.id)
          break
        case 'confirm':
          await salesOrderApi.confirm(record.id)
          break
        case 'close':
          await salesOrderApi.close(record.id)
          break
        case 'cancel':
          await salesOrderApi.cancel(record.id)
          break
      }
      message.success('操作成功')
      fetchData()
    } catch (error) {
      message.error('操作失败')
    }
  }

  const statusMap: Record<string, { text: string; color: string; actions: string[] }> = {
    draft: {
      text: '草稿',
      color: 'default',
      actions: ['submit', 'edit', 'cancel', 'delete'],
    },
    submitted: {
      text: '已提交',
      color: 'blue',
      actions: ['approve', 'cancel', 'edit'],
    },
    approved: {
      text: '已审核',
      color: 'green',
      actions: ['confirm', 'cancel'],
    },
    rejected: {
      text: '已驳回',
      color: 'red',
      actions: ['edit'],
    },
    confirmed: {
      text: '已确认',
      color: 'orange',
      actions: ['cancel'],
    },
    partial_shipped: {
      text: '部分发货',
      color: 'cyan',
      actions: ['close'],
    },
    shipped: {
      text: '全部发货',
      color: 'green',
      actions: ['close'],
    },
    invoiced: {
      text: '已开票',
      color: 'purple',
      actions: ['close'],
    },
    paid: {
      text: '已收款',
      color: 'gold',
      actions: ['close'],
    },
    closed: {
      text: '已关闭',
      color: 'default',
      actions: [],
    },
    cancelled: {
      text: '已取消',
      color: 'red',
      actions: [],
    },
  }

  const getStatusActions = (record: SalesOrder) => {
    const statusInfo = statusMap[record.status] || statusMap.draft
    const actions: React.ReactNode[] = []

    actions.push(
      <Button type="link" size="small" icon={<EyeOutlined />} onClick={() => handleViewDetail(record)}>
        详情
      </Button>
    )

    if (statusInfo.actions.includes('edit')) {
      actions.push(
        <Button type="link" size="small" icon={<EditOutlined />} onClick={() => handleEdit(record)}>
          编辑
        </Button>
      )
    }
    if (statusInfo.actions.includes('submit')) {
      actions.push(
        <Button type="link" size="small" onClick={() => handleStatusChange(record, 'submit')}>
          提交
        </Button>
      )
    }
    if (statusInfo.actions.includes('approve')) {
      actions.push(
        <Button type="link" size="small" onClick={() => handleStatusChange(record, 'approve')}>
          审核
        </Button>
      )
    }
    if (statusInfo.actions.includes('confirm')) {
      actions.push(
        <Button type="link" size="small" onClick={() => handleStatusChange(record, 'confirm')}>
          确认
        </Button>
      )
    }
    if (statusInfo.actions.includes('close')) {
      actions.push(
        <Button type="link" size="small" onClick={() => handleStatusChange(record, 'close')}>
          关闭
        </Button>
      )
    }
    if (statusInfo.actions.includes('cancel')) {
      actions.push(
        <Popconfirm title="确定要取消吗？" onConfirm={() => handleStatusChange(record, 'cancel')}>
          <Button type="link" size="small" danger>
            取消
          </Button>
        </Popconfirm>
      )
    }
    if (statusInfo.actions.includes('delete')) {
      actions.push(
        <Popconfirm title="确定要删除吗？" onConfirm={() => handleDelete(record.id)}>
          <Button type="link" size="small" danger icon={<DeleteOutlined />}>
            删除
          </Button>
        </Popconfirm>
      )
    }

    return actions
  }

  const columns: ColumnsType<SalesOrder> = [
    {
      title: '销售订单号',
      dataIndex: 'order_no',
      key: 'order_no',
      width: 140,
      fixed: 'left',
    },
    {
      title: '主题',
      dataIndex: 'subject',
      key: 'subject',
      width: 150,
      ellipsis: true,
    },
    {
      title: '客户',
      dataIndex: 'customer_name',
      key: 'customer_name',
      width: 120,
    },
    {
      title: '订单日期',
      dataIndex: 'order_date',
      key: 'order_date',
      width: 100,
    },
    {
      title: '要求交货日期',
      dataIndex: 'delivery_date',
      key: 'delivery_date',
      width: 120,
    },
    {
      title: '实际交货日期',
      dataIndex: 'actual_delivery_date',
      key: 'actual_delivery_date',
      width: 120,
    },
    {
      title: '发货仓库',
      dataIndex: 'warehouse_name',
      key: 'warehouse_name',
      width: 100,
    },
    {
      title: '订单金额',
      dataIndex: 'total_amount',
      key: 'total_amount',
      width: 100,
      align: 'right',
      render: (val: number) => val?.toLocaleString(),
    },
    {
      title: '已发货',
      dataIndex: 'shipped_qty',
      key: 'shipped_qty',
      width: 80,
      align: 'right',
    },
    {
      title: '已退货',
      dataIndex: 'returned_qty',
      key: 'returned_qty',
      width: 80,
      align: 'right',
    },
    {
      title: '已开票',
      dataIndex: 'invoiced_amount',
      key: 'invoiced_amount',
      width: 90,
      align: 'right',
      render: (val: number) => val?.toLocaleString(),
    },
    {
      title: '已收款',
      dataIndex: 'received_amount',
      key: 'received_amount',
      width: 90,
      align: 'right',
      render: (val: number) => val?.toLocaleString(),
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (status: string) => {
        const info = statusMap[status] || statusMap.draft
        return <Tag color={info.color}>{info.text}</Tag>
      },
    },
    {
      title: '操作',
      key: 'action',
      width: 220,
      fixed: 'right',
      render: (_, record) => (
        <Space size="small" wrap>
          {getStatusActions(record)}
        </Space>
      ),
    },
  ]

  const itemColumns: ColumnsType<SalesOrderItem> = [
    {
      title: '行号',
      dataIndex: 'line_no',
      key: 'line_no',
      width: 60,
    },
    {
      title: '产品编码',
      dataIndex: 'product_code',
      key: 'product_code',
      width: 100,
    },
    {
      title: '产品名称',
      dataIndex: 'product_name',
      key: 'product_name',
      width: 150,
    },
    {
      title: '描述',
      dataIndex: 'description',
      key: 'description',
      width: 150,
    },
    {
      title: '数量',
      dataIndex: 'quantity',
      key: 'quantity',
      width: 80,
      align: 'right',
    },
    {
      title: '单位',
      dataIndex: 'unit',
      key: 'unit',
      width: 60,
    },
    {
      title: '单价',
      dataIndex: 'unit_price',
      key: 'unit_price',
      width: 100,
      align: 'right',
      render: (val: number) => val?.toLocaleString(),
    },
    {
      title: '折扣率(%)',
      dataIndex: 'discount_rate',
      key: 'discount_rate',
      width: 90,
      align: 'right',
    },
    {
      title: '金额',
      dataIndex: 'amount',
      key: 'amount',
      width: 100,
      align: 'right',
      render: (val: number) => val?.toLocaleString(),
    },
    {
      title: '已发货',
      dataIndex: 'shipped_qty',
      key: 'shipped_qty',
      width: 70,
      align: 'right',
    },
    {
      title: '已退货',
      dataIndex: 'returned_qty',
      key: 'returned_qty',
      width: 70,
      align: 'right',
    },
    {
      title: '交货日期',
      dataIndex: 'delivery_date',
      key: 'delivery_date',
      width: 100,
    },
    {
      title: '发货仓库',
      dataIndex: 'warehouse_name',
      key: 'warehouse_name',
      width: 100,
    },
    {
      title: '备注',
      dataIndex: 'remark',
      key: 'remark',
      width: 80,
    },
  ]

  return (
    <div>
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h2 className="page-header-title">销售订单管理</h2>
        <Space>
          <Button icon={<ReloadOutlined />} onClick={fetchData}>
            刷新
          </Button>
          <Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>
            新增销售订单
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
          pagination={{
            showSizeChanger: true,
            showQuickJumper: true,
            showTotal: (total) => `共 ${total} 条记录`,
            defaultPageSize: 20,
          }}
        />
      </Card>

      <Modal
        title={editRecord ? '编辑销售订单' : '新增销售订单'}
        open={modalVisible}
        onOk={handleSubmit}
        onCancel={() => setModalVisible(false)}
        destroyOnClose
        width={900}
      >
        <Form form={form} layout="vertical">
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
            <Form.Item name="subject" label="主题" rules={[{ required: true, message: '请输入' }]}>
              <Input placeholder="请输入订单主题" />
            </Form.Item>
            <Form.Item name="customer" label="客户">
              <Select placeholder="请选择客户" showSearch optionFilterProp="children">
                {/* 客户列表 - 从crm模块获取 */}
              </Select>
            </Form.Item>
            <Form.Item name="customer_contact" label="客户联系人">
              <Input placeholder="请输入客户联系人" />
            </Form.Item>
            <Form.Item name="customer_phone" label="客户联系电话">
              <Input placeholder="请输入客户联系电话" />
            </Form.Item>
            <Form.Item name="order_date" label="订单日期" rules={[{ required: true, message: '请选择' }]}>
              <DatePicker style={{ width: '100%' }} />
            </Form.Item>
            <Form.Item name="delivery_date" label="要求交货日期">
              <DatePicker style={{ width: '100%' }} />
            </Form.Item>
            <Form.Item name="warehouse" label="发货仓库">
              <Select placeholder="请选择仓库">
                {warehouses.map((wh) => (
                  <Option key={wh.id} value={wh.id}>
                    {wh.name}
                  </Option>
                ))}
              </Select>
            </Form.Item>
            <Form.Item name="currency" label="币种" initialValue="CNY">
              <Select>
                <Option value="CNY">人民币 (CNY)</Option>
                <Option value="USD">美元 (USD)</Option>
                <Option value="EUR">欧元 (EUR)</Option>
              </Select>
            </Form.Item>
            <Form.Item name="exchange_rate" label="汇率" initialValue={1}>
              <InputNumber style={{ width: '100%' }} min={0} precision={4} />
            </Form.Item>
            <Form.Item name="tax_rate" label="税率(%)" initialValue={13}>
              <InputNumber style={{ width: '100%' }} min={0} max={100} />
            </Form.Item>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
            <Form.Item name="payment_terms" label="付款条款">
              <Input placeholder="例如：月结30天" />
            </Form.Item>
            <Form.Item name="delivery_terms" label="交货条款">
              <Input placeholder="例如：FOB" />
            </Form.Item>
            <Form.Item name="shipping_method" label="运输方式">
              <Input placeholder="例如：海运、空运、陆运" />
            </Form.Item>
            <Form.Item name="carrier" label="承运人">
              <Input placeholder="请输入承运人" />
            </Form.Item>
          </div>
          <Form.Item label="交货信息">
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
              <Form.Item name="delivery_address" label="交货地址" noStyle>
                <Input placeholder="请输入交货地址" />
              </Form.Item>
              <Form.Item name="delivery_contact" label="交货联系人" noStyle>
                <Input placeholder="请输入交货联系人" />
              </Form.Item>
            </div>
          </Form.Item>
          <Form.Item name="description" label="备注说明">
            <TextArea rows={3} placeholder="请输入备注说明" />
          </Form.Item>
        </Form>
      </Modal>

      <Drawer
        title="销售订单详情"
        open={detailDrawerVisible}
        onClose={() => setDetailDrawerVisible(false)}
        width={1000}
        destroyOnClose
      >
        {selectedOrder && (
          <>
            <Descriptions bordered column={2} size="small">
              <Descriptions.Item label="销售订单号">{selectedOrder.order_no}</Descriptions.Item>
              <Descriptions.Item label="状态">
                <Tag color={statusMap[selectedOrder.status]?.color || 'default'}>
                  {statusMap[selectedOrder.status]?.text || selectedOrder.status}
                </Tag>
              </Descriptions.Item>
              <Descriptions.Item label="主题">{selectedOrder.subject}</Descriptions.Item>
              <Descriptions.Item label="客户">{selectedOrder.customer_name}</Descriptions.Item>
              <Descriptions.Item label="订单日期">{selectedOrder.order_date}</Descriptions.Item>
              <Descriptions.Item label="要求交货日期">{selectedOrder.delivery_date || '-'}</Descriptions.Item>
              <Descriptions.Item label="实际交货日期">{selectedOrder.actual_delivery_date || '-'}</Descriptions.Item>
              <Descriptions.Item label="发货仓库">{selectedOrder.warehouse_name}</Descriptions.Item>
              <Descriptions.Item label="币种">{selectedOrder.currency}</Descriptions.Item>
              <Descriptions.Item label="汇率">{selectedOrder.exchange_rate}</Descriptions.Item>
              <Descriptions.Item label="付款条款">{selectedOrder.payment_terms || '-'}</Descriptions.Item>
              <Descriptions.Item label="运输方式">{selectedOrder.shipping_method || '-'}</Descriptions.Item>
            </Descriptions>

            <Divider orientation="left">交货信息</Divider>
            <Descriptions bordered column={2} size="small">
              <Descriptions.Item label="交货地址">{selectedOrder.delivery_address || '-'}</Descriptions.Item>
              <Descriptions.Item label="交货联系人">{selectedOrder.delivery_contact || '-'}</Descriptions.Item>
              <Descriptions.Item label="交货电话">{selectedOrder.delivery_phone || '-'}</Descriptions.Item>
              <Descriptions.Item label="承运人">{selectedOrder.carrier || '-'}</Descriptions.Item>
              <Descriptions.Item label="运单号">{selectedOrder.tracking_no || '-'}</Descriptions.Item>
            </Descriptions>

            <Divider orientation="left">金额明细</Divider>
            <Descriptions bordered column={4} size="small">
              <Descriptions.Item label="不含税金额">{selectedOrder.subtotal?.toLocaleString()}</Descriptions.Item>
              <Descriptions.Item label="税额">{selectedOrder.tax_amount?.toLocaleString()}</Descriptions.Item>
              <Descriptions.Item label="运费">{selectedOrder.freight?.toLocaleString()}</Descriptions.Item>
              <Descriptions.Item label="折扣">{selectedOrder.discount?.toLocaleString()}</Descriptions.Item>
              <Descriptions.Item label="订单总金额" className="text-blue-600 font-bold" span={4}>
                {selectedOrder.total_amount?.toLocaleString()}
              </Descriptions.Item>
            </Descriptions>

            <Divider orientation="left">执行情况</Divider>
            <Descriptions bordered column={4} size="small">
              <Descriptions.Item label="已发货数量">{selectedOrder.shipped_qty}</Descriptions.Item>
              <Descriptions.Item label="已退货数量">{selectedOrder.returned_qty}</Descriptions.Item>
              <Descriptions.Item label="已开票金额">{selectedOrder.invoiced_amount?.toLocaleString()}</Descriptions.Item>
              <Descriptions.Item label="已收款金额">{selectedOrder.received_amount?.toLocaleString()}</Descriptions.Item>
            </Descriptions>

            <Divider orientation="left">订单明细</Divider>
            <Table
              columns={itemColumns}
              dataSource={selectedOrder.items || []}
              rowKey="id"
              bordered
              size="small"
              scroll={{ x: 1200 }}
              pagination={false}
            />
          </>
        )}
      </Drawer>
    </div>
  )
}

export default SalesOrderManagement
