import React, { useEffect, useState } from 'react'
import { Button, Table, Modal, Form, Input, Select, Space, message, Card, Tag, Badge, Statistic, Row, Col, Descriptions, Tabs } from 'antd'
import { ReloadOutlined, SearchOutlined, WarningOutlined, ExclamationCircleOutlined, ClockCircleOutlined } from '@ant-design/icons'
import type { ColumnsType } from 'antd/es/table'
import { inventoryApi, inventoryAlertApi, inventoryTransactionApi, warehouseApi, productApi } from '@/services/supplyChain'
import type { Inventory, InventoryAlert, InventoryTransaction, Warehouse, Product } from '@/types'

const { Option } = Select
const { RangePicker } = Input
const { TabPane } = Tabs

const InventoryQuery: React.FC = () => {
  const [data, setData] = useState<Inventory[]>([])
  const [warehouses, setWarehouses] = useState<Warehouse[]>([])
  const [products, setProducts] = useState<Product[]>([])
  const [loading, setLoading] = useState(false)
  const [form] = Form.useForm()

  const [alerts, setAlerts] = useState<InventoryAlert[]>([])
  const [transactions, setTransactions] = useState<InventoryTransaction[]>([])
  const [detailModalVisible, setDetailModalVisible] = useState(false)
  const [selectedInventory, setSelectedInventory] = useState<Inventory | null>(null)
  const [stats, setStats] = useState({
    totalItems: 0,
    totalQty: 0,
    lowStock: 0,
    expiringSoon: 0,
  })

  const fetchData = async (params?: any) => {
    setLoading(true)
    try {
      const [inventoryRes, warehousesRes, productsRes, alertsRes] = await Promise.all([
        inventoryApi.list({ page_size: 1000, ...params }),
        warehouseApi.getActive(),
        productApi.getActive(),
        inventoryAlertApi.getActive(),
      ])
      setData(inventoryRes.results)
      setWarehouses(Array.isArray(warehousesRes) ? warehousesRes : [])
      setProducts(Array.isArray(productsRes) ? productsRes : [])
      setAlerts(Array.isArray(alertsRes) ? alertsRes : [])
      
      const totalQty = inventoryRes.results.reduce((sum: number, item: Inventory) => sum + Number(item.quantity), 0)
      const lowStock = inventoryRes.results.filter((item: Inventory) => Number(item.quantity) <= Number(item.product?.safety_stock || 0)).length
      
      setStats({
        totalItems: inventoryRes.results.length,
        totalQty: totalQty,
        lowStock: lowStock,
        expiringSoon: alertsRes?.filter((a: InventoryAlert) => a.alert_type === 'expiry').length || 0,
      })
    } catch (error) {
      message.error('获取数据失败')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchData()
  }, [])

  const handleSearch = () => {
    const values = form.getFieldsValue()
    fetchData(values)
  }

  const handleReset = () => {
    form.resetFields()
    fetchData()
  }

  const handleViewDetail = async (record: Inventory) => {
    setSelectedInventory(record)
    try {
      const transactionsRes = await inventoryTransactionApi.getByProduct(record.product.id)
      setTransactions(Array.isArray(transactionsRes) ? transactionsRes : [])
    } catch (error) {
      setTransactions([])
    }
    setDetailModalVisible(true)
  }

  const alertTypeMap: Record<string, { icon: React.ReactNode; color: string; text: string }> = {
    low_stock: { icon: <WarningOutlined />, color: 'orange', text: '库存不足' },
    over_stock: { icon: <ExclamationCircleOutlined />, color: 'blue', text: '库存积压' },
    expiry: { icon: <ClockCircleOutlined />, color: 'red', text: '即将过期' },
  }

  const columns: ColumnsType<Inventory> = [
    {
      title: '产品编码',
      dataIndex: ['product', 'code'],
      key: 'product_code',
      width: 100,
      fixed: 'left',
    },
    {
      title: '产品名称',
      dataIndex: ['product', 'name'],
      key: 'product_name',
      width: 150,
      fixed: 'left',
      ellipsis: true,
    },
    {
      title: '规格型号',
      dataIndex: ['product', 'specification'],
      key: 'specification',
      width: 100,
      ellipsis: true,
    },
    {
      title: '仓库',
      dataIndex: 'warehouse_name',
      key: 'warehouse_name',
      width: 100,
    },
    {
      title: '库位',
      dataIndex: 'location_code',
      key: 'location_code',
      width: 80,
    },
    {
      title: '批次号',
      dataIndex: 'batch_no',
      key: 'batch_no',
      width: 120,
    },
    {
      title: '库存数量',
      dataIndex: 'quantity',
      key: 'quantity',
      width: 100,
      align: 'right',
      render: (val: number, record) => {
        const safetyStock = record.product?.safety_stock || 0
        if (Number(val) <= safetyStock) {
          return <span className="text-red-500 font-bold">{val?.toLocaleString()}</span>
        }
        return val?.toLocaleString()
      },
    },
    {
      title: '预留数量',
      dataIndex: 'reserved_quantity',
      key: 'reserved_quantity',
      width: 100,
      align: 'right',
      render: (val: number) => val?.toLocaleString(),
    },
    {
      title: '可用数量',
      dataIndex: 'available_quantity',
      key: 'available_quantity',
      width: 100,
      align: 'right',
      render: (val: number) => val?.toLocaleString(),
    },
    {
      title: '在途数量',
      dataIndex: 'on_order_quantity',
      key: 'on_order_quantity',
      width: 100,
      align: 'right',
      render: (val: number) => val?.toLocaleString(),
    },
    {
      title: '单位',
      dataIndex: 'unit',
      key: 'unit',
      width: 60,
    },
    {
      title: '单位成本',
      dataIndex: 'unit_cost',
      key: 'unit_cost',
      width: 100,
      align: 'right',
      render: (val: number) => val?.toLocaleString(),
    },
    {
      title: '库存金额',
      key: 'total_cost',
      width: 120,
      align: 'right',
      render: (_, record) => {
        const total = Number(record.quantity) * Number(record.unit_cost)
        return total.toLocaleString()
      },
    },
    {
      title: '最后入库',
      dataIndex: 'last_receipt_date',
      key: 'last_receipt_date',
      width: 100,
    },
    {
      title: '最后出库',
      dataIndex: 'last_issue_date',
      key: 'last_issue_date',
      width: 100,
    },
    {
      title: '状态',
      dataIndex: 'is_active',
      key: 'is_active',
      width: 70,
      render: (active: boolean) => active ? <Tag color="green">正常</Tag> : <Tag color="red">冻结</Tag>,
    },
    {
      title: '操作',
      key: 'action',
      width: 80,
      fixed: 'right',
      render: (_, record) => (
        <Button type="link" size="small" onClick={() => handleViewDetail(record)}>
          详情
        </Button>
      ),
    },
  ]

  const transactionColumns: ColumnsType<InventoryTransaction> = [
    {
      title: '交易单号',
      dataIndex: 'transaction_no',
      key: 'transaction_no',
      width: 120,
    },
    {
      title: '交易类型',
      dataIndex: 'transaction_type',
      key: 'transaction_type',
      width: 100,
      render: (type: string) => {
        const typeMap: Record<string, { text: string; color: string }> = {
          purchase_receipt: { text: '采购入库', color: 'green' },
          sales_issue: { text: '销售出库', color: 'red' },
          purchase_return: { text: '采购退货', color: 'orange' },
          sales_return: { text: '销售退货', color: 'blue' },
          adjustment: { text: '库存调整', color: 'purple' },
          transfer: { text: '库存调拨', color: 'cyan' },
          production_issue: { text: '生产领用', color: 'gold' },
          production_receipt: { text: '生产入库', color: 'lime' },
        }
        const info = typeMap[type] || { text: type, color: 'default' }
        return <Tag color={info.color}>{info.text}</Tag>
      },
    },
    {
      title: '方向',
      dataIndex: 'direction',
      key: 'direction',
      width: 60,
      render: (dir: string) => dir === 'in' ? <Tag color="green">入库</Tag> : <Tag color="red">出库</Tag>,
    },
    {
      title: '交易日期',
      dataIndex: 'transaction_date',
      key: 'transaction_date',
      width: 100,
    },
    {
      title: '仓库',
      dataIndex: 'warehouse_name',
      key: 'warehouse_name',
      width: 100,
    },
    {
      title: '库位',
      dataIndex: 'location_code',
      key: 'location_code',
      width: 80,
    },
    {
      title: '批次',
      dataIndex: 'batch_no',
      key: 'batch_no',
      width: 100,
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
      title: '单位成本',
      dataIndex: 'unit_cost',
      key: 'unit_cost',
      width: 100,
      align: 'right',
      render: (val: number) => val?.toLocaleString(),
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
      title: '参考单号',
      dataIndex: 'reference_no',
      key: 'reference_no',
      width: 120,
    },
    {
      title: '操作人',
      dataIndex: 'created_by_name',
      key: 'created_by_name',
      width: 80,
    },
  ]

  return (
    <div>
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h2 className="page-header-title">库存查询</h2>
        <Space>
          <Button icon={<ReloadOutlined />} onClick={handleSearch}>
            刷新
          </Button>
        </Space>
      </div>

      <Card bordered={false} style={{ marginBottom: 16 }}>
        <Row gutter={16}>
          <Col span={6}>
            <Statistic
              title="库存物料种类"
              value={stats.totalItems}
              valueStyle={{ color: '#3f8600' }}
              prefix={<SearchOutlined />}
            />
          </Col>
          <Col span={6}>
            <Statistic
              title="库存总数量"
              value={stats.totalQty}
              valueStyle={{ color: '#1890ff' }}
            />
          </Col>
          <Col span={6}>
            <Statistic
              title="库存不足"
              value={stats.lowStock}
              valueStyle={{ color: '#faad14' }}
              prefix={<WarningOutlined />}
            />
          </Col>
          <Col span={6}>
            <Statistic
              title="即将过期"
              value={stats.expiringSoon}
              valueStyle={{ color: '#cf1322' }}
              prefix={<ClockCircleOutlined />}
            />
          </Col>
        </Row>
      </Card>

      {alerts.length > 0 && (
        <Card bordered={false} style={{ marginBottom: 16 }} title="库存预警">
          <Row gutter={[16, 8]}>
            {alerts.slice(0, 10).map((alert) => {
              const typeInfo = alertTypeMap[alert.alert_type] || alertTypeMap.low_stock
              return (
                <Col span={6} key={alert.id}>
                  <div className="p-3 rounded bg-white border">
                    <div className="flex items-center gap-2 mb-2">
                      <Badge status={typeInfo.color === 'red' ? 'error' : typeInfo.color === 'orange' ? 'warning' : 'processing'} />
                      <span className="font-medium">{typeInfo.text}</span>
                    </div>
                    <div className="text-sm text-gray-600">
                      {alert.product_name} - {alert.warehouse_name}
                    </div>
                    <div className="text-sm">
                      当前数量: <span className="text-red-500 font-bold">{alert.current_quantity}</span>
                      {alert.threshold_quantity && (
                        <span className="text-gray-500"> / 阈值: {alert.threshold_quantity}</span>
                      )}
                    </div>
                  </div>
                </Col>
              )
            })}
          </Row>
        </Card>
      )}

      <Card bordered={false}>
        <Form form={form} layout="inline" style={{ marginBottom: 16 }}>
          <Form.Item name="warehouse" label="仓库">
            <Select placeholder="全部" allowClear style={{ width: 150 }}>
              {warehouses.map((wh) => (
                <Option key={wh.id} value={wh.id}>
                  {wh.name}
                </Option>
              ))}
            </Select>
          </Form.Item>
          <Form.Item name="search" label="关键词">
            <Input placeholder="产品编码/名称" style={{ width: 200 }} />
          </Form.Item>
          <Form.Item>
            <Space>
              <Button type="primary" icon={<SearchOutlined />} onClick={handleSearch}>
                查询
              </Button>
              <Button onClick={handleReset}>重置</Button>
            </Space>
          </Form.Item>
        </Form>

        <Table
          columns={columns}
          dataSource={data}
          rowKey="id"
          loading={loading}
          bordered
          scroll={{ x: 2000 }}
          pagination={{
            showSizeChanger: true,
            showQuickJumper: true,
            showTotal: (total) => `共 ${total} 条记录`,
            defaultPageSize: 20,
          }}
        />
      </Card>

      <Modal
        title="库存详情"
        open={detailModalVisible}
        onCancel={() => setDetailModalVisible(false)}
        footer={null}
        destroyOnClose
        width={1200}
      >
        {selectedInventory && (
          <>
            <Descriptions bordered column={4} size="small">
              <Descriptions.Item label="产品编码">{selectedInventory.product?.code}</Descriptions.Item>
              <Descriptions.Item label="产品名称">{selectedInventory.product?.name}</Descriptions.Item>
              <Descriptions.Item label="规格型号">{selectedInventory.product?.specification || '-'}</Descriptions.Item>
              <Descriptions.Item label="计量单位">{selectedInventory.unit}</Descriptions.Item>
              <Descriptions.Item label="仓库">{selectedInventory.warehouse_name}</Descriptions.Item>
              <Descriptions.Item label="库位">{selectedInventory.location_code || '-'}</Descriptions.Item>
              <Descriptions.Item label="批次号">{selectedInventory.batch_no || '-'}</Descriptions.Item>
              <Descriptions.Item label="状态">
                {selectedInventory.is_active ? <Tag color="green">正常</Tag> : <Tag color="red">冻结</Tag>}
              </Descriptions.Item>
              <Descriptions.Item label="库存数量" className="text-blue-600 font-bold">
                {selectedInventory.quantity?.toLocaleString()}
              </Descriptions.Item>
              <Descriptions.Item label="预留数量">{selectedInventory.reserved_quantity?.toLocaleString()}</Descriptions.Item>
              <Descriptions.Item label="可用数量">{selectedInventory.available_quantity?.toLocaleString()}</Descriptions.Item>
              <Descriptions.Item label="在途数量">{selectedInventory.on_order_quantity?.toLocaleString()}</Descriptions.Item>
              <Descriptions.Item label="单位成本">{selectedInventory.unit_cost?.toLocaleString()}</Descriptions.Item>
              <Descriptions.Item label="库存金额">
                {(Number(selectedInventory.quantity) * Number(selectedInventory.unit_cost)).toLocaleString()}
              </Descriptions.Item>
              <Descriptions.Item label="最后入库">{selectedInventory.last_receipt_date || '-'}</Descriptions.Item>
              <Descriptions.Item label="最后出库">{selectedInventory.last_issue_date || '-'}</Descriptions.Item>
            </Descriptions>

            <div style={{ marginTop: 24 }}>
              <h4 style={{ marginBottom: 16 }}>库存异动记录</h4>
              <Table
                columns={transactionColumns}
                dataSource={transactions}
                rowKey="id"
                bordered
                size="small"
                scroll={{ x: 1200 }}
                pagination={{ pageSize: 5 }}
              />
            </div>
          </>
        )}
      </Modal>
    </div>
  )
}

export default InventoryQuery
