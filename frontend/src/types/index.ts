export interface User {
  id: number
  username: string
  email?: string
  first_name?: string
  last_name?: string
  is_active?: boolean
}

export interface ApiResponse<T> {
  code: number
  message: string
  data: T
}

export interface LoginResponse {
  access: string
  refresh: string
  user: User
}

export interface RefreshTokenResponse {
  access: string
}

export interface PaginationParams {
  page?: number
  page_size?: number
  search?: string
  ordering?: string
}

export interface PaginationResponse<T> {
  count: number
  next?: string
  previous?: string
  results: T[]
}

export interface AccountingPeriod {
  id: number
  name: string
  start_date: string
  end_date: string
  year: number
  period: number
  status: string
  is_closed: boolean
  closed_at?: string
  closed_by?: User
  created_at: string
  updated_at: string
}

export interface AccountCategory {
  id: number
  name: string
  code: string
  category_type: string
  balance_direction: string
  description?: string
  sort: number
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface Account {
  id: number
  parent?: Account
  category: AccountCategory
  code: string
  name: string
  account_type: string
  level: number
  balance_direction: string
  description?: string
  is_bank_account: boolean
  is_cash_account: boolean
  is_customer_account: boolean
  is_supplier_account: boolean
  is_employee_account: boolean
  is_project_account: boolean
  is_department_account: boolean
  is_quantity_account: boolean
  unit?: string
  sort: number
  is_active: boolean
  children?: Account[]
  created_at: string
  updated_at: string
}

export interface VoucherType {
  id: number
  name: string
  code: string
  prefix?: string
  description?: string
  sort: number
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface VoucherEntry {
  id: number
  voucher: number
  account: Account
  line_no: number
  direction: string
  description?: string
  amount: number
  quantity?: number
  price?: number
  created_at: string
  updated_at: string
}

export interface Voucher {
  id: number
  period: AccountingPeriod
  voucher_type: VoucherType
  voucher_no: string
  voucher_date: string
  attachment_count: number
  description?: string
  status: string
  total_debit: number
  total_credit: number
  created_by?: User
  submitted_by?: User
  approved_by?: User
  posted_by?: User
  voided_by?: User
  submitted_at?: string
  approved_at?: string
  posted_at?: string
  voided_at?: string
  entries: VoucherEntry[]
  created_at: string
  updated_at: string
}

export interface CustomerReceivable {
  id: number
  customer: { id: number; name: string }
  business_no: string
  business_type: string
  source_document?: string
  document_date: string
  due_date?: string
  total_amount: number
  received_amount: number
  pending_amount: number
  description?: string
  status: string
  created_by?: User
  created_at: string
  updated_at: string
}

export interface SupplierPayable {
  id: number
  supplier: { id: number; name: string }
  business_no: string
  business_type: string
  source_document?: string
  document_date: string
  due_date?: string
  total_amount: number
  paid_amount: number
  pending_amount: number
  description?: string
  status: string
  created_by?: User
  created_at: string
  updated_at: string
}

export interface FixedAssetCategory {
  id: number
  parent?: FixedAssetCategory
  name: string
  code: string
  description?: string
  default_useful_life: number
  default_residual_rate: number
  sort: number
  is_active: boolean
  children?: FixedAssetCategory[]
  created_at: string
  updated_at: string
}

export interface FixedAsset {
  id: number
  category: FixedAssetCategory
  asset_no: string
  name: string
  specification?: string
  unit: string
  quantity: number
  purchase_date: string
  purchase_price: number
  original_value: number
  accumulated_depreciation: number
  net_value: number
  residual_value: number
  useful_life: number
  residual_rate: number
  depreciation_method: string
  depreciation_start_date?: string
  depreciation_end_date?: string
  location?: string
  department?: { id: number; name: string }
  employee?: { id: number; name: string }
  supplier?: { id: number; name: string }
  invoice_no?: string
  description?: string
  status: string
  is_depreciating: boolean
  created_by?: User
  created_at: string
  updated_at: string
}

export interface CostCenter {
  id: number
  parent?: CostCenter
  code: string
  name: string
  description?: string
  department?: { id: number; name: string }
  sort: number
  is_active: boolean
  children?: CostCenter[]
  created_at: string
  updated_at: string
}

export interface CostCategory {
  id: number
  name: string
  code: string
  cost_type: string
  description?: string
  sort: number
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface BankAccount {
  id: number
  bank_name: string
  branch_name?: string
  account_name: string
  account_no: string
  account_type: string
  currency: string
  initial_balance: number
  current_balance: number
  account?: Account
  department?: { id: number; name: string }
  description?: string
  is_active: boolean
  is_default: boolean
  created_by?: User
  created_at: string
  updated_at: string
}

export interface BankTransaction {
  id: number
  bank_account: BankAccount
  transaction_no: string
  transaction_date: string
  transaction_type: string
  amount: number
  balance_before: number
  balance_after: number
  counterparty_name?: string
  counterparty_account?: string
  counterparty_bank?: string
  reference_no?: string
  description?: string
  is_reconciled: boolean
  reconciled_at?: string
  created_by?: User
  created_at: string
}

export interface FinancialReportTemplate {
  id: number
  name: string
  code: string
  report_type: string
  description?: string
  is_active: boolean
  is_default: boolean
  created_at: string
  updated_at: string
}

export interface FinancialReport {
  id: number
  template: FinancialReportTemplate
  period: AccountingPeriod
  report_no: string
  report_name: string
  start_date: string
  end_date: string
  is_compared: boolean
  compare_period?: AccountingPeriod
  description?: string
  created_by?: User
  approved_by?: User
  approved_at?: string
  created_at: string
  updated_at: string
}

export interface BalanceSummary {
  asset_debit: number
  asset_credit: number
  liability_debit: number
  liability_credit: number
  equity_debit: number
  equity_credit: number
}
