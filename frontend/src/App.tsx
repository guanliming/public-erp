import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from '@/store/authStore'
import MainLayout from '@/layouts/MainLayout'
import Login from '@/pages/Login'
import Dashboard from '@/pages/Dashboard'

import AccountingPeriod from '@/pages/finance/AccountingPeriod'
import AccountCategory from '@/pages/finance/AccountCategory'
import Account from '@/pages/finance/Account'

import VoucherType from '@/pages/finance/VoucherType'
import Voucher from '@/pages/finance/Voucher'

import CustomerReceivable from '@/pages/finance/CustomerReceivable'
import SupplierPayable from '@/pages/finance/SupplierPayable'

import FixedAssetCategory from '@/pages/finance/FixedAssetCategory'
import FixedAsset from '@/pages/finance/FixedAsset'

import CostCenter from '@/pages/finance/CostCenter'
import CostCategory from '@/pages/finance/CostCategory'

import BankAccount from '@/pages/finance/BankAccount'
import BankTransaction from '@/pages/finance/BankTransaction'

import FinancialReport from '@/pages/finance/FinancialReport'

const ProtectedRoute = ({ children }: { children: React.ReactNode }) => {
  const token = useAuthStore((state) => state.token)
  return token ? <>{children}</> : <Navigate to="/login" replace />
}

function App() {
  const token = useAuthStore((state) => state.token)

  return (
    <Routes>
      <Route path="/login" element={token ? <Navigate to="/" replace /> : <Login />} />
      <Route
        path="/"
        element={
          <ProtectedRoute>
            <MainLayout />
          </ProtectedRoute>
        }
      >
        <Route index element={<Dashboard />} />
        
        <Route path="basic/accounting-period" element={<AccountingPeriod />} />
        <Route path="basic/account-category" element={<AccountCategory />} />
        <Route path="basic/account" element={<Account />} />
        
        <Route path="voucher/type" element={<VoucherType />} />
        <Route path="voucher/list" element={<Voucher />} />
        
        <Route path="receivable/customer" element={<CustomerReceivable />} />
        <Route path="payable/supplier" element={<SupplierPayable />} />
        
        <Route path="asset/category" element={<FixedAssetCategory />} />
        <Route path="asset/list" element={<FixedAsset />} />
        
        <Route path="cost/center" element={<CostCenter />} />
        <Route path="cost/category" element={<CostCategory />} />
        
        <Route path="bank/account" element={<BankAccount />} />
        <Route path="bank/transaction" element={<BankTransaction />} />
        
        <Route path="report" element={<FinancialReport />} />
      </Route>
    </Routes>
  )
}

export default App
