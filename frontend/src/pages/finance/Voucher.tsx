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
  Descriptions,
  Tag,
} from 'antd'
import {
  PlusOutlined,
  EditOutlined,
  DeleteOutlined,
  ReloadOutlined,
  EyeOutlined,
  CheckCircleOutlined,
  StopOutlined,
  RollbackOutlined,
  FileTextOutlined,
  MinusCircleOutlined,
} from '@ant-design/icons'
import type { ColumnsType } from 'antd/es/table'
import dayjs from 'dayjs'
import { voucherApi, voucherTypeApi, accountingPeriodApi, accountApi } from '@/services/finance'
import type { Voucher, VoucherType, AccountingPeriod, Account } from '@/types'

const { Option } = Select
const { TextArea } = Input

const Voucher: React.FC = () => {
  const [data, setData] = useState<Voucher[]>([])
  const [voucherTypes, setVoucherTypes] = useState<VoucherType[]>([])
  const [periods, setPeriods] = useState<AccountingPeriod[]>([])
  const [accounts, setAccounts] = useState<Account[]>([])
  const [loading, setLoading] = useState(false)
  const [modalVisible, setModalVisible] = useState(false)
  const [detailVisible, setDetailVisible] = useState(false)
  const [editRecord, setEditRecord] = useState<Voucher | null>(null)
  const [viewRecord, setViewRecord] = useState<Voucher | null>(null)
  const [form] = Form.useForm()

  const fetchData = async () => {
    setLoading(true)
    try {
      const [vouchersRes, typesRes, periodsRes, accountsRes] = await Promise.all([
        voucherApi.list({ page_size: 1000 }),
        voucherTypeApi.list({ page_size: 1000 }),
        accountingPeriodApi.list({ page_size: 1000 }),
        accountApi.list({ page_size: 1000, simple: true }),
      ])
      setData(vouchersRes.results)
      setVoucherTypes(typesRes.results)
      setPeriods(periodsRes.results)
      setAccounts(accountsRes.results)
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
      voucher_date: dayjs(),
      entries: [{ direction: 'debit', amount: 0 }],
    })
    setModalVisible(true)
  }

  const handleEdit = (record: Voucher) => {
    if (record.status !== 'draft') {
      message.warning('只能编辑草稿状态的凭证')
      return
    }
    setEditRecord(record)
    form.setFieldsValue({
      ...record,
      period: record.period?.id,
      voucher_type: record.voucher_type?.id,
      voucher_date: dayjs(record.voucher_date),
      entries: record.entries || [],
    })
    setModalVisible(true)
  }

  const handleView = (record: Voucher) => {
    setViewRecord(record)
    setDetailVisible(true)
  }

  const handleDelete = async (id: number) => {
    try {
      await voucherApi.delete(id)
      message.success('删除成功')
      fetchData()
    } catch (error) {
      message.error('删除失败')
    }
  }

  const handleSubmit = async () => {
    try {
      const values = await form.validateFields()
      const { voucher_date, ...rest } = values
      
      const submitData = {
        ...rest,
        voucher_date: voucher_date?.format('YYYY-MM-DD'),
      }

      if (editRecord) {
        await voucherApi.update(editRecord.id, submitData)
        message.success('更新成功')
      } else {
        await voucherApi.create(submitData)
        message.success('创建成功')
      }
      setModalVisible(false)
      fetchData()
    } catch (error) {
      message.error('操作失败')
    }
  }

  const handleSubmitVoucher = async (id: number) => {
    try {
      await voucherApi.submit(id)
      message.success('提交成功')
      fetchData()
    } catch (error) {
      message.error('提交失败')
    }
  }

  const handleApprove = async (id: number) => {
    try {
      await voucherApi.approve(id)
      message.success('审核成功')
      fetchData()
    } catch (error) {
      message.error('审核失败')
    }
  }

  const handleReject = async (id: number) => {
    try {
      await voucherApi.reject(id)
      message.success('已驳回')
      fetchData()
    } catch (error) {
      message.error('驳回失败')
    }
  }

  const handlePost = async (id: number) => {
    try {
      await voucherApi.post(id)
      message.success('记账成功')
      fetchData()
    } catch (error) {
      message.error('记账失败')
    }
  }

  const statusMap: Record<string, { text: string; color: string }> = {
    draft: { text: '草稿', color: 'default' },
    submitted: { text: '已提交', color: 'processing' },
    approved: { text: '已审核', color: 'success' },
    posted: { text: '已记账', color: 'cyan' },
    voided: { text: '已作废', color: 'error' },
  }

  const columns: ColumnsType<Voucher> = [
    {
      title: '凭证编号',
      dataIndex: 'voucher_no',
      key: 'voucher_no',
    },
    {
      title: '凭证日期',
      dataIndex: 'voucher_date',
      key: 'voucher_date',
      render: (date: string) => dayjs(date).format('YYYY-MM-DD'),
    },
    {
      title: '凭证类型',
      dataIndex: 'voucher_type',
      key: 'voucher_type',
      render: (type: VoucherType) => type?.name || '-',
    },
    {
      title: '会计期间',
      dataIndex: 'period',
      key: 'period',
      render: (period: AccountingPeriod) => period?.name || '-',
    },
    {
      title: '借方合计',
      dataIndex: 'total_debit',
      key: 'total_debit',
      render: (value: number) => `¥${value.toLocaleString()}`,
    },
    {
      title: '贷方合计',
      dataIndex: 'total_credit',
      key: 'total_credit',
      render: (value: number) => `¥${value.toLocaleString()}`,
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => {
        const info = statusMap[status] || { text: status, color: 'default' }
        return <span className={`ant-tag ant-tag-${info.color}`}>{info.text}</span>
      },
    },
    {
      title: '操作',
      key: 'action',
      render: (_, record) => (
        <Space size="small" wrap>
          <Button type="link" size="small" icon={<EyeOutlined />} onClick={() => handleView(record)}>
            查看
          </Button>
          {record.status === 'draft' && (
            <Button type="link" size="small" icon={<EditOutlined />} onClick={() => handleEdit(record)}>
              编辑
            </Button>
          )}
          {record.status === 'draft' && (
            <Button type="link" size="small" icon={<FileTextOutlined />} onClick={() => handleSubmitVoucher(record.id)}>
              提交
            </Button>
          )}
          {record.status === 'submitted' && (
            <Button type="link" size="small" icon={<CheckCircleOutlined />} onClick={() => handleApprove(record.id)}>
              审核
            </Button>
          )}
          {record.status === 'submitted' && (
            <Button type="link" size="small" icon={<RollbackOutlined />} onClick={() => handleReject(record.id)}>
              驳回
            </Button>
          )}
          {record.status === 'approved' && (
            <Button type="link" size="small" icon={<CheckCircleOutlined />} onClick={() => handlePost(record.id)}>
              记账
            </Button>
          )}
          {record.status === 'draft' && (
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
        <h2 className="page-header-title">记账凭证</h2>
        <Space>
          <Button icon={<ReloadOutlined />} onClick={fetchData}>
            刷新
          </Button>
          <Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>
            新增凭证
          </Button>
        </Space>
      </div>

      <Card bordered={false}>
        <Table columns={columns} dataSource={data} rowKey="id" loading={loading} bordered />
      </Card>

      <Modal
        title={editRecord ? '编辑凭证' : '新增凭证'}
        open={modalVisible}
        onOk={handleSubmit}
        onCancel={() => setModalVisible(false)}
        destroyOnClose
        width={900}
      >
        <Form form={form} layout="vertical">
          <Form.Item name="period" label="会计期间" rules={[{ required: true, message: '请选择会计期间' }]}>
            <Select placeholder="请选择">
              {periods.map((p) => (
                <Option key={p.id} value={p.id}>
                  {p.name}
                </Option>
              ))}
            </Select>
          </Form.Item>
          <Form.Item name="voucher_type" label="凭证类型" rules={[{ required: true, message: '请选择凭证类型' }]}>
            <Select placeholder="请选择">
              {voucherTypes.map((t) => (
                <Option key={t.id} value={t.id}>
                  {t.name}
                </Option>
              ))}
            </Select>
          </Form.Item>
          <Form.Item name="voucher_date" label="凭证日期" rules={[{ required: true, message: '请选择凭证日期' }]}>
            <DatePicker style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="description" label="摘要">
            <TextArea rows={2} placeholder="请输入摘要" />
          </Form.Item>
          <Form.Item name="attachment_count" label="附件数量" initialValue={0}>
            <InputNumber min={0} style={{ width: '100%' }} />
          </Form.Item>
          
          <Form.List name="entries">
            {(fields, { add, remove }) => (
              <>
                <div style={{ marginBottom: 8, fontWeight: 'bold' }}>凭证明细</div>
                {fields.map(({ key, name, ...restField }) => (
                  <Space key={key} style={{ display: 'flex', marginBottom: 8 }} align="baseline">
                    <Form.Item
                      {...restField}
                      name={[name, 'account']}
                      rules={[{ required: true, message: '请选择科目' }]}
                    >
                      <Select placeholder="科目" style={{ width: 200 }}>
                        {accounts.map((a) => (
                          <Option key={a.id} value={a.id}>
                            {a.code} - {a.name}
                          </Option>
                        ))}
                      </Select>
                    </Form.Item>
                    <Form.Item
                      {...restField}
                      name={[name, 'direction']}
                      rules={[{ required: true, message: '请选择方向' }]}
                      initialValue="debit"
                    >
                      <Select style={{ width: 80 }}>
                        <Option value="debit">借</Option>
                        <Option value="credit">贷</Option>
                      </Select>
                    </Form.Item>
                    <Form.Item
                      {...restField}
                      name={[name, 'amount']}
                      rules={[{ required: true, message: '请输入金额' }]}
                    >
                      <InputNumber min={0} precision={2} placeholder="金额" style={{ width: 150 }} />
                    </Form.Item>
                    <Form.Item {...restField} name={[name, 'description']}>
                      <Input placeholder="摘要" style={{ width: 150 }} />
                    </Form.Item>
                    <MinusCircleOutlined onClick={() => remove(name)} />
                  </Space>
                ))}
                <Form.Item>
                  <Button type="dashed" onClick={() => add()} block icon={<PlusOutlined />}>
                    添加行
                  </Button>
                </Form.Item>
              </>
            )}
          </Form.List>
        </Form>
      </Modal>

      <Modal
        title="凭证详情"
        open={detailVisible}
        onCancel={() => setDetailVisible(false)}
        footer={null}
        width={900}
      >
        {viewRecord && (
          <div>
            <Descriptions bordered column={2}>
              <Descriptions.Item label="凭证编号">{viewRecord.voucher_no}</Descriptions.Item>
              <Descriptions.Item label="凭证日期">
                {dayjs(viewRecord.voucher_date).format('YYYY-MM-DD')}
              </Descriptions.Item>
              <Descriptions.Item label="凭证类型">{viewRecord.voucher_type?.name}</Descriptions.Item>
              <Descriptions.Item label="会计期间">{viewRecord.period?.name}</Descriptions.Item>
              <Descriptions.Item label="状态" span={2}>
                {(() => {
                  const info = statusMap[viewRecord.status] || { text: viewRecord.status, color: 'default' }
                  return <span className={`ant-tag ant-tag-${info.color}`}>{info.text}</span>
                })()}
              </Descriptions.Item>
              <Descriptions.Item label="借方合计" span={2}>
                <span style={{ color: '#ff4d4f', fontWeight: 'bold' }}>
                  ¥{viewRecord.total_debit.toLocaleString()}
                </span>
              </Descriptions.Item>
              <Descriptions.Item label="贷方合计" span={2}>
                <span style={{ color: '#1890ff', fontWeight: 'bold' }}>
                  ¥{viewRecord.total_credit.toLocaleString()}
                </span>
              </Descriptions.Item>
              <Descriptions.Item label="摘要" span={2}>
                {viewRecord.description || '-'}
              </Descriptions.Item>
            </Descriptions>

            <h4 style={{ marginTop: 16 }}>凭证明细</h4>
            <Table
              dataSource={viewRecord.entries || []}
              rowKey="id"
              size="small"
              pagination={false}
              columns={[
                { title: '行号', dataIndex: 'line_no', key: 'line_no' },
                {
                  title: '科目',
                  dataIndex: 'account',
                  key: 'account',
                  render: (acc: Account) => `${acc?.code} - ${acc?.name}`,
                },
                {
                  title: '方向',
                  dataIndex: 'direction',
                  key: 'direction',
                  render: (d: string) => (d === 'debit' ? '借' : '贷'),
                },
                {
                  title: '金额',
                  dataIndex: 'amount',
                  key: 'amount',
                  render: (v: number) => `¥${v.toLocaleString()}`,
                },
                { title: '摘要', dataIndex: 'description', key: 'description' },
              ]}
            />
          </div>
        )}
      </Modal>
    </div>
  )
}

export default Voucher
