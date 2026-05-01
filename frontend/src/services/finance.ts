import { request } from './request'
import type {
  AccountingPeriod,
  AccountCategory,
  Account,
  VoucherType,
  Voucher,
  AccountBalance,
  CustomerReceivable,
  SupplierPayable,
  FixedAssetCategory,
  FixedAsset,
  DepreciationRecord,
  CostCenter,
  CostCategory,
  BankAccount,
  BankTransaction,
  FinancialReportTemplate,
  FinancialReport,
  FinancialReportItem,
  FinancialReportData,
  BalanceSummary,
  PaginationParams,
  PaginationResponse,
} from '@/types'

export const accountingPeriodApi = {
  list(params?: PaginationParams) {
    return request.get<PaginationResponse<AccountingPeriod>>('/finance/accounting-periods/', { params })
  },

  get(id: number) {
    return request.get<AccountingPeriod>(`/finance/accounting-periods/${id}/`)
  },

  create(data: Partial<AccountingPeriod>) {
    return request.post<AccountingPeriod>('/finance/accounting-periods/', data)
  },

  update(id: number, data: Partial<AccountingPeriod>) {
    return request.put<AccountingPeriod>(`/finance/accounting-periods/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/finance/accounting-periods/${id}/`)
  },

  close(id: number) {
    return request.post(`/finance/accounting-periods/${id}/close/`)
  },

  reopen(id: number) {
    return request.post(`/finance/accounting-periods/${id}/reopen/`)
  },

  getCurrent() {
    return request.get<AccountingPeriod>('/finance/accounting-periods/current/')
  },
}

export const accountCategoryApi = {
  list(params?: PaginationParams) {
    return request.get<PaginationResponse<AccountCategory>>('/finance/account-categories/', { params })
  },

  get(id: number) {
    return request.get<AccountCategory>(`/finance/account-categories/${id}/`)
  },

  create(data: Partial<AccountCategory>) {
    return request.post<AccountCategory>('/finance/account-categories/', data)
  },

  update(id: number, data: Partial<AccountCategory>) {
    return request.put<AccountCategory>(`/finance/account-categories/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/finance/account-categories/${id}/`)
  },
}

export const accountApi = {
  list(params?: PaginationParams & { simple?: boolean; show_inactive?: boolean }) {
    return request.get<PaginationResponse<Account>>('/finance/accounts/', { params })
  },

  get(id: number) {
    return request.get<Account>(`/finance/accounts/${id}/`)
  },

  create(data: Partial<Account>) {
    return request.post<Account>('/finance/accounts/', data)
  },

  update(id: number, data: Partial<Account>) {
    return request.put<Account>(`/finance/accounts/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/finance/accounts/${id}/`)
  },

  getTree() {
    return request.get<Account[]>('/finance/accounts/tree/')
  },

  getByType(type: string) {
    return request.get<Account[]>(`/finance/accounts/by-type/?type=${type}`)
  },
}

export const voucherTypeApi = {
  list(params?: PaginationParams) {
    return request.get<PaginationResponse<VoucherType>>('/finance/voucher-types/', { params })
  },

  get(id: number) {
    return request.get<VoucherType>(`/finance/voucher-types/${id}/`)
  },

  create(data: Partial<VoucherType>) {
    return request.post<VoucherType>('/finance/voucher-types/', data)
  },

  update(id: number, data: Partial<VoucherType>) {
    return request.put<VoucherType>(`/finance/voucher-types/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/finance/voucher-types/${id}/`)
  },
}

export const voucherApi = {
  list(params?: PaginationParams) {
    return request.get<PaginationResponse<Voucher>>('/finance/vouchers/', { params })
  },

  get(id: number) {
    return request.get<Voucher>(`/finance/vouchers/${id}/`)
  },

  create(data: Partial<Voucher>) {
    return request.post<Voucher>('/finance/vouchers/', data)
  },

  update(id: number, data: Partial<Voucher>) {
    return request.put<Voucher>(`/finance/vouchers/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/finance/vouchers/${id}/`)
  },

  submit(id: number) {
    return request.post(`/finance/vouchers/${id}/submit/`)
  },

  approve(id: number) {
    return request.post(`/finance/vouchers/${id}/approve/`)
  },

  reject(id: number) {
    return request.post(`/finance/vouchers/${id}/reject/`)
  },

  post(id: number) {
    return request.post(`/finance/vouchers/${id}/post/`)
  },

  void(id: number) {
    return request.post(`/finance/vouchers/${id}/void/`)
  },

  getPendingApproval() {
    return request.get<Voucher[]>('/finance/vouchers/pending-approval/')
  },
}

export const accountBalanceApi = {
  list(params?: PaginationParams) {
    return request.get<PaginationResponse<AccountBalance>>('/finance/account-balances/', { params })
  },

  get(id: number) {
    return request.get<AccountBalance>(`/finance/account-balances/${id}/`)
  },

  getSummary(periodId: number) {
    return request.get<BalanceSummary>(`/finance/account-balances/summary/?period=${periodId}`)
  },
}

export const customerReceivableApi = {
  list(params?: PaginationParams) {
    return request.get<PaginationResponse<CustomerReceivable>>('/finance/customer-receivables/', { params })
  },

  get(id: number) {
    return request.get<CustomerReceivable>(`/finance/customer-receivables/${id}/`)
  },

  create(data: Partial<CustomerReceivable>) {
    return request.post<CustomerReceivable>('/finance/customer-receivables/', data)
  },

  update(id: number, data: Partial<CustomerReceivable>) {
    return request.put<CustomerReceivable>(`/finance/customer-receivables/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/finance/customer-receivables/${id}/`)
  },

  receive(id: number, data: { amount: number; payment_method: string; payment_date: string }) {
    return request.post(`/finance/customer-receivables/${id}/receive/`, data)
  },

  getOverdue() {
    return request.get<CustomerReceivable[]>('/finance/customer-receivables/overdue/')
  },
}

export const supplierPayableApi = {
  list(params?: PaginationParams) {
    return request.get<PaginationResponse<SupplierPayable>>('/finance/supplier-payables/', { params })
  },

  get(id: number) {
    return request.get<SupplierPayable>(`/finance/supplier-payables/${id}/`)
  },

  create(data: Partial<SupplierPayable>) {
    return request.post<SupplierPayable>('/finance/supplier-payables/', data)
  },

  update(id: number, data: Partial<SupplierPayable>) {
    return request.put<SupplierPayable>(`/finance/supplier-payables/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/finance/supplier-payables/${id}/`)
  },

  pay(id: number, data: { amount: number; payment_method: string; payment_date: string }) {
    return request.post(`/finance/supplier-payables/${id}/pay/`, data)
  },

  getOverdue() {
    return request.get<SupplierPayable[]>('/finance/supplier-payables/overdue/')
  },
}

export const fixedAssetCategoryApi = {
  list(params?: PaginationParams) {
    return request.get<PaginationResponse<FixedAssetCategory>>('/finance/fixed-asset-categories/', { params })
  },

  get(id: number) {
    return request.get<FixedAssetCategory>(`/finance/fixed-asset-categories/${id}/`)
  },

  create(data: Partial<FixedAssetCategory>) {
    return request.post<FixedAssetCategory>('/finance/fixed-asset-categories/', data)
  },

  update(id: number, data: Partial<FixedAssetCategory>) {
    return request.put<FixedAssetCategory>(`/finance/fixed-asset-categories/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/finance/fixed-asset-categories/${id}/`)
  },

  getTree() {
    return request.get<FixedAssetCategory[]>('/finance/fixed-asset-categories/tree/')
  },
}

export const fixedAssetApi = {
  list(params?: PaginationParams) {
    return request.get<PaginationResponse<FixedAsset>>('/finance/fixed-assets/', { params })
  },

  get(id: number) {
    return request.get<FixedAsset>(`/finance/fixed-assets/${id}/`)
  },

  create(data: Partial<FixedAsset>) {
    return request.post<FixedAsset>('/finance/fixed-assets/', data)
  },

  update(id: number, data: Partial<FixedAsset>) {
    return request.put<FixedAsset>(`/finance/fixed-assets/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/finance/fixed-assets/${id}/`)
  },

  depreciate(id: number, data: { period: number }) {
    return request.post(`/finance/fixed-assets/${id}/depreciate/`, data)
  },

  dispose(id: number) {
    return request.post(`/finance/fixed-assets/${id}/dispose/`)
  },

  scrap(id: number) {
    return request.post(`/finance/fixed-assets/${id}/scrap/`)
  },
}

export const depreciationRecordApi = {
  list(params?: PaginationParams) {
    return request.get<PaginationResponse<DepreciationRecord>>('/finance/depreciation-records/', { params })
  },

  get(id: number) {
    return request.get<DepreciationRecord>(`/finance/depreciation-records/${id}/`)
  },
}

export const costCenterApi = {
  list(params?: PaginationParams) {
    return request.get<PaginationResponse<CostCenter>>('/finance/cost-centers/', { params })
  },

  get(id: number) {
    return request.get<CostCenter>(`/finance/cost-centers/${id}/`)
  },

  create(data: Partial<CostCenter>) {
    return request.post<CostCenter>('/finance/cost-centers/', data)
  },

  update(id: number, data: Partial<CostCenter>) {
    return request.put<CostCenter>(`/finance/cost-centers/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/finance/cost-centers/${id}/`)
  },

  getTree() {
    return request.get<CostCenter[]>('/finance/cost-centers/tree/')
  },
}

export const costCategoryApi = {
  list(params?: PaginationParams) {
    return request.get<PaginationResponse<CostCategory>>('/finance/cost-categories/', { params })
  },

  get(id: number) {
    return request.get<CostCategory>(`/finance/cost-categories/${id}/`)
  },

  create(data: Partial<CostCategory>) {
    return request.post<CostCategory>('/finance/cost-categories/', data)
  },

  update(id: number, data: Partial<CostCategory>) {
    return request.put<CostCategory>(`/finance/cost-categories/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/finance/cost-categories/${id}/`)
  },
}

export const bankAccountApi = {
  list(params?: PaginationParams) {
    return request.get<PaginationResponse<BankAccount>>('/finance/bank-accounts/', { params })
  },

  get(id: number) {
    return request.get<BankAccount>(`/finance/bank-accounts/${id}/`)
  },

  create(data: Partial<BankAccount>) {
    return request.post<BankAccount>('/finance/bank-accounts/', data)
  },

  update(id: number, data: Partial<BankAccount>) {
    return request.put<BankAccount>(`/finance/bank-accounts/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/finance/bank-accounts/${id}/`)
  },
}

export const bankTransactionApi = {
  list(params?: PaginationParams) {
    return request.get<PaginationResponse<BankTransaction>>('/finance/bank-transactions/', { params })
  },

  get(id: number) {
    return request.get<BankTransaction>(`/finance/bank-transactions/${id}/`)
  },

  create(data: Partial<BankTransaction>) {
    return request.post<BankTransaction>('/finance/bank-transactions/', data)
  },

  update(id: number, data: Partial<BankTransaction>) {
    return request.put<BankTransaction>(`/finance/bank-transactions/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/finance/bank-transactions/${id}/`)
  },
}

export const financialReportTemplateApi = {
  list(params?: PaginationParams) {
    return request.get<PaginationResponse<FinancialReportTemplate>>('/finance/report-templates/', { params })
  },

  get(id: number) {
    return request.get<FinancialReportTemplate>(`/finance/report-templates/${id}/`)
  },

  create(data: Partial<FinancialReportTemplate>) {
    return request.post<FinancialReportTemplate>('/finance/report-templates/', data)
  },

  update(id: number, data: Partial<FinancialReportTemplate>) {
    return request.put<FinancialReportTemplate>(`/finance/report-templates/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/finance/report-templates/${id}/`)
  },
}

export const financialReportItemApi = {
  list(params?: PaginationParams & { template?: number }) {
    return request.get<PaginationResponse<FinancialReportItem>>('/finance/report-items/', { params })
  },

  get(id: number) {
    return request.get<FinancialReportItem>(`/finance/report-items/${id}/`)
  },

  create(data: Partial<FinancialReportItem>) {
    return request.post<FinancialReportItem>('/finance/report-items/', data)
  },

  update(id: number, data: Partial<FinancialReportItem>) {
    return request.put<FinancialReportItem>(`/finance/report-items/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/finance/report-items/${id}/`)
  },
}

export const financialReportApi = {
  list(params?: PaginationParams) {
    return request.get<PaginationResponse<FinancialReport>>('/finance/financial-reports/', { params })
  },

  get(id: number) {
    return request.get<FinancialReport>(`/finance/financial-reports/${id}/`)
  },

  create(data: Partial<FinancialReport>) {
    return request.post<FinancialReport>('/finance/financial-reports/', data)
  },

  update(id: number, data: Partial<FinancialReport>) {
    return request.put<FinancialReport>(`/finance/financial-reports/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/finance/financial-reports/${id}/`)
  },

  generate(id: number) {
    return request.post(`/finance/financial-reports/${id}/generate/`)
  },
}

export const financialReportDataApi = {
  list(params?: PaginationParams & { report?: number }) {
    return request.get<PaginationResponse<FinancialReportData>>('/finance/report-data/', { params })
  },

  get(id: number) {
    return request.get<FinancialReportData>(`/finance/report-data/${id}/`)
  },
}
