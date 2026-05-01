import React, { useEffect, useState } from 'react'
import { Row, Col, Card, Statistic, Table, message, Spin } from 'antd'
import {
  RiseOutlined,
  FallOutlined,
  AccountBookOutlined,
  FileTextOutlined,
  WarningOutlined,
} from '@ant-design/icons'
import { Line, Column } from '@ant-design/charts'
import {
  customerReceivableApi,
  supplierPayableApi,
  voucherApi,
  bankAccountApi,
  accountingPeriodApi,
} from '@/services/finance'
import type { CustomerReceivable, SupplierPayable, Voucher, BankAccount, AccountingPeriod } from '@/types'
import dayjs from 'dayjs'

const Dashboard: React.FC = () => {
  const [loading, setLoading] = useState(false)
  const [stats, setStats] = useState({
    totalReceivable: 0,
    totalPayable: 0,
    pendingVouchers: 0,
    totalBankBalance: 0,
  })
  const [overdueReceivables, setOverdueReceivables] = useState<CustomerReceivable[]>([])
  const [overduePayables, setOverduePayables] = useState<SupplierPayable[]>([])
  const [recentVouchers, setRecentVouchers] = useState<Voucher[]>([])
  const [currentPeriod, setCurrentPeriod] = useState<AccountingPeriod | null>(null)

  const fetchData = async () => {
    setLoading(true)
    try {
      const [
        receivablesRes,
        payablesRes,
        pendingVouchersRes,
        bankAccountsRes,
        periodRes,
      ] = await Promise.all([
        customerReceivableApi.list({ page_size: 1000 }),
        supplierPayableApi.list({ page_size: 1000 }),
        voucherApi.getPendingApproval(),
        bankAccountApi.list({ page_size: 1000 }),
        accountingPeriodApi.getCurrent(),
      ])

      const totalReceivable = receivablesRes.results.reduce((sum, item) => sum + item.pending_amount, 0)
      const totalPayable = payablesRes.results.reduce((sum, item) => sum + item.pending_amount, 0)
      const totalBankBalance = bankAccountsRes.results.reduce((sum, item) => sum + item.current_balance, 0)

      setStats({
        totalReceivable,
        totalPayable,
        pendingVouchers: pendingVouchersRes.length || 0,
        totalBankBalance,
      })

      const overdueReceivablesRes = await customerReceivableApi.getOverdue()
      const overduePayablesRes = await supplierPayableApi.getOverdue()
      const vouchersRes = await voucherApi.list({ page_size: 10, ordering: '-created_at' })

      setOverdueReceivables(overdueReceivablesRes.slice(0, 5))
      setOverduePayables(overduePayablesRes.slice(0, 5))
      setRecentVouchers(vouchersRes.results)
      setCurrentPeriod(periodRes)
    } catch (error) {
      message.error('获取数据失败')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchData()
  }, [])

  const chartData = Array.from({ length: 12 }, (_, i) => ({
    month: `${i + 1}月`,
    收入: Math.floor(Math.random() * 1000000) + 500000,
    支出: Math.floor(Math.random() * 800000) + 300000,
  }))

  const balanceData = [
    { type: '资产', value: stats.totalBankBalance + stats.totalReceivable, color: '#1890ff' },
    { type: '负债', value: stats.totalPayable, color: '#ff4d4f' },
    { type: '权益', value: stats.totalBankBalance + stats.totalReceivable - stats.totalPayable, color: '#52c41a' },
  ]

  const voucherColumns = [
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
        const statusMap: Record<string, { text: string; color: string }> = {
          draft: { text: '草稿', color: 'default' },
          submitted: { text: '已提交', color: 'processing' },
          approved: { text: '已审核', color: 'success' },
          posted: { text: '已记账', color: 'cyan' },
          voided: { text: '已作废', color: 'error' },
        }
        const info = statusMap[status] || { text: status, color: 'default' }
        return <span className={`ant-tag ant-tag-${info.color}`}>{info.text}</span>
      },
    },
  ]

  const overdueColumns = [
    {
      title: '业务单号',
      dataIndex: 'business_no',
      key: 'business_no',
    },
    {
      title: '金额',
      dataIndex: 'pending_amount',
      key: 'pending_amount',
      render: (value: number) => `¥${value.toLocaleString()}`,
    },
    {
      title: '到期日期',
      dataIndex: 'due_date',
      key: 'due_date',
      render: (date: string) => (date ? dayjs(date).format('YYYY-MM-DD') : '-'),
    },
  ]

  return (
    <Spin spinning={loading}>
      <div>
        <div className="page-header">
          <h2 className="page-header-title">财务首页</h2>
          {currentPeriod && (
            <p style={{ color: 'rgba(0,0,0,0.45)', marginTop: 4 }}>
              当前会计期间：{currentPeriod.name} ({currentPeriod.status === 'active' ? '活动中' : '已结账'})
            </p>
          )}
        </div>

        <Row gutter={[16, 16]}>
          <Col xs={24} sm={12} lg={6}>
            <Card bordered={false} className="stat-card">
              <Statistic
                title="应收账款"
                value={stats.totalReceivable}
                prefix={<RiseOutlined style={{ color: '#ff4d4f' }} />}
                precision={2}
                valueStyle={{ color: '#ff4d4f' }}
                suffix="元"
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} lg={6}>
            <Card bordered={false} className="stat-card">
              <Statistic
                title="应付账款"
                value={stats.totalPayable}
                prefix={<FallOutlined style={{ color: '#1890ff' }} />}
                precision={2}
                valueStyle={{ color: '#1890ff' }}
                suffix="元"
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} lg={6}>
            <Card bordered={false} className="stat-card">
              <Statistic
                title="待审核凭证"
                value={stats.pendingVouchers}
                prefix={<FileTextOutlined />}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} lg={6}>
            <Card bordered={false} className="stat-card">
              <Statistic
                title="银行余额"
                value={stats.totalBankBalance}
                prefix={<AccountBookOutlined />}
                precision={2}
                suffix="元"
              />
            </Card>
          </Col>
        </Row>

        <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
          <Col xs={24} lg={16}>
            <Card title="收支趋势" bordered={false}>
              <div className="chart-container">
                <Line
                  data={chartData}
                  xField="month"
                  yField={['收入', '支出']}
                  color={['#52c41a', '#ff4d4f']}
                  point={{ size: 5, shape: 'diamond' }}
                  label={{ style: { fill: '#aaa' } }}
                  tooltip={{ shared: true, showMarkers: false }}
                  state={{ active: { shadow: false } }}
                  interaction={{ type: 'active-region' }}
                />
              </div>
            </Card>
          </Col>
          <Col xs={24} lg={8}>
            <Card title="财务结构" bordered={false}>
              <div className="chart-container" style={{ height: 280 }}>
                <Column
                  data={balanceData}
                  xField="type"
                  yField="value"
                  colorField="type"
                  columnStyle={{ radius: [4, 4, 0, 0] }}
                  label={{
                    position: 'top',
                    formatter: (datum: Record<string, unknown>) => `¥${(Number(datum.value) / 10000).toFixed(1)}万`,
                  }}
                />
              </div>
            </Card>
          </Col>
        </Row>

        <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
          <Col xs={24} lg={12}>
            <Card title="最近凭证" bordered={false}>
              <Table
                columns={voucherColumns}
                dataSource={recentVouchers}
                rowKey="id"
                pagination={false}
                size="small"
              />
            </Card>
          </Col>
          <Col xs={24} lg={12}>
            {overdueReceivables.length > 0 && (
              <Card
                title={
                  <span>
                    <WarningOutlined style={{ color: '#ff4d4f', marginRight: 8 }} />
                    逾期应收账款
                  </span>
                }
                bordered={false}
                style={{ marginBottom: 16 }}
              >
                <Table
                  columns={overdueColumns}
                  dataSource={overdueReceivables}
                  rowKey="id"
                  pagination={false}
                  size="small"
                />
              </Card>
            )}
            {overduePayables.length > 0 && (
              <Card
                title={
                  <span>
                    <WarningOutlined style={{ color: '#faad14', marginRight: 8 }} />
                    逾期应付账款
                  </span>
                }
                bordered={false}
              >
                <Table
                  columns={overdueColumns}
                  dataSource={overduePayables}
                  rowKey="id"
                  pagination={false}
                  size="small"
                />
              </Card>
            )}
          </Col>
        </Row>
      </div>
    </Spin>
  )
}

export default Dashboard
