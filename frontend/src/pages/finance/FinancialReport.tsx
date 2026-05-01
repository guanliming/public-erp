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
  Descriptions,
  Tag,
} from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined, ReloadOutlined, EyeOutlined, FileTextOutlined } from '@ant-design/icons'
import type { ColumnsType } from 'antd/es/table'
import dayjs from 'dayjs'
import {
  financialReportApi,
  financialReportTemplateApi,
  accountingPeriodApi,
  financialReportDataApi,
} from '@/services/finance'
import type {
  FinancialReport,
  FinancialReportTemplate,
  AccountingPeriod,
  FinancialReportData,
} from '@/types'

const { Option } = Select
const { RangePicker } = DatePicker

const FinancialReport: React.FC = () => {
  const [data, setData] = useState<FinancialReport[]>([])
  const [templates, setTemplates] = useState<FinancialReportTemplate[]>([])
  const [periods, setPeriods] = useState<AccountingPeriod[]>([])
  const [reportData, setReportData] = useState<FinancialReportData[]>([])
  const [loading, setLoading] = useState(false)
  const [modalVisible, setModalVisible] = useState(false)
  const [detailVisible, setDetailVisible] = useState(false)
  const [editRecord, setEditRecord] = useState<FinancialReport | null>(null)
  const [viewRecord, setViewRecord] = useState<FinancialReport | null>(null)
  const [form] = Form.useForm()

  const fetchData = async () => {
    setLoading(true)
    try {
      const [reportsRes, templatesRes, periodsRes] = await Promise.all([
        financialReportApi.list({ page_size: 1000 }),
        financialReportTemplateApi.list({ page_size: 1000 }),
        accountingPeriodApi.list({ page_size: 1000 }),
      ])
      setData(reportsRes.results)
      setTemplates(templatesRes.results)
      setPeriods(periodsRes.results)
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
      is_compared: false,
    })
    setModalVisible(true)
  }

  const handleEdit = (record: FinancialReport) => {
    setEditRecord(record)
    form.setFieldsValue({
      ...record,
      template: record.template?.id,
      period: record.period?.id,
      compare_period: record.compare_period?.id,
    })
    setModalVisible(true)
  }

  const handleView = async (record: FinancialReport) => {
    setViewRecord(record)
    try {
      const res = await financialReportDataApi.list({ report: record.id, page_size: 1000 })
      setReportData(res.results)
    } catch (error) {
      console.error('Failed to fetch report data:', error)
      setReportData([])
    }
    setDetailVisible(true)
  }

  const handleDelete = async (id: number) => {
    try {
      await financialReportApi.delete(id)
      message.success('删除成功')
      fetchData()
    } catch (error) {
      message.error('删除失败')
    }
  }

  const handleSubmit = async () => {
    try {
      const values = await form.validateFields()
      const { start_date, end_date, ...rest } = values
      
      const submitData = {
        ...rest,
        start_date: start_date?.format('YYYY-MM-DD'),
        end_date: end_date?.format('YYYY-MM-DD'),
      }

      if (editRecord) {
        await financialReportApi.update(editRecord.id, submitData)
        message.success('更新成功')
      } else {
        await financialReportApi.create(submitData)
        message.success('创建成功')
      }
      setModalVisible(false)
      fetchData()
    } catch (error) {
      message.error('操作失败')
    }
  }

  const handleGenerate = async (id: number) => {
    try {
      await financialReportApi.generate(id)
      message.success('报表生成成功')
      fetchData()
    } catch (error) {
      message.error('报表生成失败')
    }
  }

  const reportTypeMap: Record<string, { text: string; color: string }> = {
    balance_sheet: { text: '资产负债表', color: 'blue' },
    income_statement: { text: '利润表', color: 'green' },
    cash_flow: { text: '现金流量表', color: 'orange' },
    custom: { text: '自定义报表', color: 'default' },
  }

  const columns: ColumnsType<FinancialReport> = [
    {
      title: '报表编号',
      dataIndex: 'report_no',
      key: 'report_no',
    },
    {
      title: '报表名称',
      dataIndex: 'report_name',
      key: 'report_name',
    },
    {
      title: '报表类型',
      dataIndex: 'template',
      key: 'report_type',
      render: (template: FinancialReportTemplate) => {
        if (!template) return '-'
        const info = reportTypeMap[template.report_type] || { text: template.name, color: 'default' }
        return <span className={`ant-tag ant-tag-${info.color}`}>{info.text}</span>
      },
    },
    {
      title: '会计期间',
      dataIndex: 'period',
      key: 'period',
      render: (period: AccountingPeriod) => period?.name || '-',
    },
    {
      title: '开始日期',
      dataIndex: 'start_date',
      key: 'start_date',
      render: (date: string) => dayjs(date).format('YYYY-MM-DD'),
    },
    {
      title: '结束日期',
      dataIndex: 'end_date',
      key: 'end_date',
      render: (date: string) => dayjs(date).format('YYYY-MM-DD'),
    },
    {
      title: '创建人',
      dataIndex: 'created_by',
      key: 'created_by',
      render: (user: { username: string }) => user?.username || '-',
    },
    {
      title: '操作',
      key: 'action',
      render: (_, record) => (
        <Space size="small" wrap>
          <Button type="link" size="small" icon={<EyeOutlined />} onClick={() => handleView(record)}>
            查看
          </Button>
          <Button type="link" size="small" icon={<EditOutlined />} onClick={() => handleEdit(record)}>
            编辑
          </Button>
          <Button type="link" size="small" icon={<FileTextOutlined />} onClick={() => handleGenerate(record.id)}>
            生成报表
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

  const reportDataColumns: ColumnsType<FinancialReportData> = [
    {
      title: '项目编码',
      dataIndex: 'report_item',
      key: 'item_code',
      render: (item: { code: string }) => item?.code || '-',
    },
    {
      title: '项目名称',
      dataIndex: 'report_item',
      key: 'item_name',
      render: (item: { name: string; is_bold?: boolean }) => (
        <span style={{ fontWeight: item?.is_bold ? 'bold' : 'normal' }}>
          {item?.name || '-'}
        </span>
      ),
    },
    {
      title: '本期金额',
      dataIndex: 'current_amount',
      key: 'current_amount',
      render: (value: number) => `¥${value.toLocaleString()}`,
      align: 'right',
    },
    {
      title: '本年累计',
      dataIndex: 'year_amount',
      key: 'year_amount',
      render: (value: number) => `¥${value.toLocaleString()}`,
      align: 'right',
    },
    {
      title: '对比金额',
      dataIndex: 'compare_amount',
      key: 'compare_amount',
      render: (value: number) => (value ? `¥${value.toLocaleString()}` : '-'),
      align: 'right',
    },
  ]

  return (
    <div>
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h2 className="page-header-title">财务报表</h2>
        <Space>
          <Button icon={<ReloadOutlined />} onClick={fetchData}>
            刷新
          </Button>
          <Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>
            新增报表
          </Button>
        </Space>
      </div>

      <Card bordered={false}>
        <Table columns={columns} dataSource={data} rowKey="id" loading={loading} bordered scroll={{ x: 1200 }} />
      </Card>

      <Modal
        title={editRecord ? '编辑财务报表' : '新增财务报表'}
        open={modalVisible}
        onOk={handleSubmit}
        onCancel={() => setModalVisible(false)}
        destroyOnClose
        width={600}
      >
        <Form form={form} layout="vertical">
          <Form.Item name="template" label="报表模板" rules={[{ required: true, message: '请选择报表模板' }]}>
            <Select placeholder="请选择">
              {templates.map((t) => (
                <Option key={t.id} value={t.id}>
                  {t.name}
                </Option>
              ))}
            </Select>
          </Form.Item>
          <Form.Item name="period" label="会计期间" rules={[{ required: true, message: '请选择会计期间' }]}>
            <Select placeholder="请选择">
              {periods.map((p) => (
                <Option key={p.id} value={p.id}>
                  {p.name}
                </Option>
              ))}
            </Select>
          </Form.Item>
          <Form.Item name="report_name" label="报表名称" rules={[{ required: true, message: '请输入报表名称' }]}>
            <Input placeholder="例如：2024年1月资产负债表" />
          </Form.Item>
          <Form.Item name="dateRange" label="日期范围" dependencies={['start_date', 'end_date']}>
            <RangePicker style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="is_compared" label="是否对比" valuePropName="checked" initialValue={false}>
            <Select>
              <Option value={true}>是</Option>
              <Option value={false}>否</Option>
            </Select>
          </Form.Item>
          <Form.Item name="compare_period" label="对比期间" dependencies={['is_compared']}>
            <Select placeholder="选择对比期间（可选）" allowClear>
              {periods.map((p) => (
                <Option key={p.id} value={p.id}>
                  {p.name}
                </Option>
              ))}
            </Select>
          </Form.Item>
          <Form.Item name="description" label="说明">
            <Input.TextArea rows={2} placeholder="请输入说明" />
          </Form.Item>
        </Form>
      </Modal>

      <Modal
        title="报表详情"
        open={detailVisible}
        onCancel={() => setDetailVisible(false)}
        footer={null}
        width={900}
      >
        {viewRecord && (
          <div>
            <Descriptions bordered column={2} size="small">
              <Descriptions.Item label="报表编号">{viewRecord.report_no}</Descriptions.Item>
              <Descriptions.Item label="报表名称">{viewRecord.report_name}</Descriptions.Item>
              <Descriptions.Item label="报表类型">
                {(() => {
                  const info = reportTypeMap[viewRecord.template?.report_type || ''] || {
                    text: viewRecord.template?.name || '-',
                    color: 'default',
                  }
                  return <span className={`ant-tag ant-tag-${info.color}`}>{info.text}</span>
                })()}
              </Descriptions.Item>
              <Descriptions.Item label="会计期间">{viewRecord.period?.name}</Descriptions.Item>
              <Descriptions.Item label="日期范围">
                {dayjs(viewRecord.start_date).format('YYYY-MM-DD')} ~ {dayjs(viewRecord.end_date).format('YYYY-MM-DD')}
              </Descriptions.Item>
              <Descriptions.Item label="创建人">{viewRecord.created_by?.username || '-'}</Descriptions.Item>
            </Descriptions>

            <h4 style={{ marginTop: 16, marginBottom: 8 }}>报表数据</h4>
            <Table
              columns={reportDataColumns}
              dataSource={reportData}
              rowKey="id"
              size="small"
              pagination={false}
              bordered
            />
          </div>
        )}
      </Modal>
    </div>
  )
}

export default FinancialReport
