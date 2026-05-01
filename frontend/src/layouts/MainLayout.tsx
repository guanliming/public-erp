import React, { useEffect, useState } from 'react'
import { Layout, Menu, theme, Dropdown, Avatar, Button, Badge } from 'antd'
import type { MenuProps } from 'antd'
import {
  MenuFoldOutlined,
  MenuUnfoldOutlined,
  DashboardOutlined,
  SettingOutlined,
  FileTextOutlined,
  AccountBookOutlined,
  SwapOutlined,
  WalletOutlined,
  BankOutlined,
  BarChartOutlined,
  UserOutlined,
  LogoutOutlined,
  CalendarOutlined,
  TagOutlined,
  FundProjectionScreenOutlined,
  CreditCardOutlined,
  ApartmentOutlined,
  TransactionOutlined,
  ShoppingOutlined,
  ShopOutlined,
  InventoryOutlined,
  CarOutlined,
} from '@ant-design/icons'
import { Outlet, useNavigate, useLocation } from 'react-router-dom'
import { useAuthStore, useSidebarStore } from '@/store/authStore'

const { Header, Sider, Content } = Layout

const menuItems: MenuProps['items'] = [
  {
    key: '/',
    icon: <DashboardOutlined />,
    label: '财务首页',
  },
  {
    key: 'basic',
    icon: <SettingOutlined />,
    label: '基础设置',
    children: [
      {
        key: '/basic/accounting-period',
        icon: <CalendarOutlined />,
        label: '会计期间',
      },
      {
        key: '/basic/account-category',
        icon: <TagOutlined />,
        label: '科目分类',
      },
      {
        key: '/basic/account',
        icon: <AccountBookOutlined />,
        label: '会计科目',
      },
    ],
  },
  {
    key: 'voucher',
    icon: <FileTextOutlined />,
    label: '凭证管理',
    children: [
      {
        key: '/voucher/type',
        icon: <TagOutlined />,
        label: '凭证类型',
      },
      {
        key: '/voucher/list',
        icon: <FileTextOutlined />,
        label: '记账凭证',
      },
    ],
  },
  {
    key: 'receivable',
    icon: <SwapOutlined />,
    label: '往来管理',
    children: [
      {
        key: '/receivable/customer',
        icon: <CreditCardOutlined />,
        label: '应收账款',
      },
      {
        key: '/payable/supplier',
        icon: <WalletOutlined />,
        label: '应付账款',
      },
    ],
  },
  {
    key: 'asset',
    icon: <ApartmentOutlined />,
    label: '资产管理',
    children: [
      {
        key: '/asset/category',
        icon: <TagOutlined />,
        label: '资产分类',
      },
      {
        key: '/asset/list',
        icon: <ApartmentOutlined />,
        label: '固定资产',
      },
    ],
  },
  {
    key: 'cost',
    icon: <FundProjectionScreenOutlined />,
    label: '成本管理',
    children: [
      {
        key: '/cost/center',
        icon: <ApartmentOutlined />,
        label: '成本中心',
      },
      {
        key: '/cost/category',
        icon: <TagOutlined />,
        label: '成本分类',
      },
    ],
  },
  {
    key: 'bank',
    icon: <BankOutlined />,
    label: '银行管理',
    children: [
      {
        key: '/bank/account',
        icon: <CreditCardOutlined />,
        label: '银行账户',
      },
      {
        key: '/bank/transaction',
        icon: <TransactionOutlined />,
        label: '交易记录',
      },
    ],
  },
  {
    key: '/report',
    icon: <BarChartOutlined />,
    label: '财务报表',
  },
  {
    key: 'supply-chain',
    icon: <ShopOutlined />,
    label: '供应链管理',
    children: [
      {
        key: '/supply-chain/supplier',
        icon: <UserOutlined />,
        label: '供应商管理',
      },
      {
        key: '/supply-chain/product',
        icon: <ShoppingOutlined />,
        label: '产品管理',
      },
      {
        key: '/supply-chain/purchase-order',
        icon: <CarOutlined />,
        label: '采购订单',
      },
      {
        key: '/supply-chain/inventory',
        icon: <InventoryOutlined />,
        label: '库存查询',
      },
      {
        key: '/supply-chain/sales-order',
        icon: <ShopOutlined />,
        label: '销售订单',
      },
    ],
  },
]

const MainLayout: React.FC = () => {
  const {
    token: { colorBgContainer },
  } = theme.useToken()
  const navigate = useNavigate()
  const location = useLocation()
  const collapsed = useSidebarStore((state) => state.collapsed)
  const toggleCollapsed = useSidebarStore((state) => state.toggleCollapsed)
  const user = useAuthStore((state) => state.user)
  const currentPeriod = useAuthStore((state) => state.currentPeriod)
  const logout = useAuthStore((state) => state.logout)
  const refreshCurrentPeriod = useAuthStore((state) => state.refreshCurrentPeriod)

  const [selectedKeys, setSelectedKeys] = useState<string[]>([location.pathname])
  const [openKeys, setOpenKeys] = useState<string[]>([])

  useEffect(() => {
    setSelectedKeys([location.pathname])
    const pathParts = location.pathname.split('/').filter(Boolean)
    if (pathParts.length > 0) {
      setOpenKeys([pathParts[0]])
    }
  }, [location.pathname])

  useEffect(() => {
    refreshCurrentPeriod()
  }, [refreshCurrentPeriod])

  const handleMenuClick: MenuProps['onClick'] = ({ key }) => {
    navigate(key)
  }

  const handleOpenChange: MenuProps['onOpenChange'] = (keys) => {
    const latestOpenKey = keys.find((key) => openKeys.indexOf(key) === -1)
    if (latestOpenKey) {
      setOpenKeys([latestOpenKey])
    } else {
      setOpenKeys([])
    }
  }

  const userMenuItems: MenuProps['items'] = [
    {
      key: 'profile',
      icon: <UserOutlined />,
      label: '个人信息',
    },
    {
      key: 'logout',
      icon: <LogoutOutlined />,
      label: '退出登录',
      danger: true,
    },
  ]

  const handleUserMenuClick: MenuProps['onClick'] = ({ key }) => {
    if (key === 'logout') {
      logout()
      navigate('/login')
    }
  }

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Sider trigger={null} collapsible collapsed={collapsed} theme="dark">
        <div style={{ height: 64, display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '0 16px' }}>
          {collapsed ? (
            <FundProjectionScreenOutlined style={{ fontSize: 24, color: '#fff' }} />
          ) : (
            <h2 style={{ color: '#fff', margin: 0, fontSize: 18 }}>Public ERP</h2>
          )}
        </div>
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={selectedKeys}
          openKeys={openKeys}
          onOpenChange={handleOpenChange}
          onClick={handleMenuClick}
          items={menuItems}
        />
      </Sider>
      <Layout>
        <Header style={{ padding: '0 24px', background: colorBgContainer }}>
          <div style={{ display: 'flex', alignItems: 'center' }}>
            <Button
              type="text"
              icon={collapsed ? <MenuUnfoldOutlined /> : <MenuFoldOutlined />}
              onClick={toggleCollapsed}
              style={{ fontSize: '16px', width: 64, height: 64 }}
            />
            {currentPeriod && (
              <Badge.Ribbon text={`当前期间: ${currentPeriod.name}`} color="blue">
                <div style={{ padding: '8px 16px' }}></div>
              </Badge.Ribbon>
            )}
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
            <Dropdown menu={{ items: userMenuItems, onClick: handleUserMenuClick }} placement="bottomRight">
              <div style={{ display: 'flex', alignItems: 'center', cursor: 'pointer', gap: 8 }}>
                <Avatar icon={<UserOutlined />} />
                <span>{user?.username || '用户'}</span>
              </div>
            </Dropdown>
          </div>
        </Header>
        <Content
          style={{
            margin: '24px',
            padding: 24,
            minHeight: 280,
            background: colorBgContainer,
            borderRadius: 8,
          }}
        >
          <Outlet />
        </Content>
      </Layout>
    </Layout>
  )
}

export default MainLayout
