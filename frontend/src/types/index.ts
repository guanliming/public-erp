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
  id: number | null
  name: string
  start_date: string | null
  end_date: string | null
  year: number
  period: number
  status: string
  is_closed: boolean
  closed_at?: string | null
  closed_by?: User | null
  created_at?: string
  updated_at?: string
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


export interface Supplier {
  id: number
  code: string
  name: string
  short_name?: string
  supplier_type: string
  status: string
  contact_person?: string
  phone?: string
  mobile?: string
  email?: string
  fax?: string
  country?: string
  province?: string
  city?: string
  address?: string
  zip_code?: string
  tax_no?: string
  bank_name?: string
  bank_account?: string
  credit_limit: number
  credit_days: number
  discount_rate: number
  rating: string
  quality_rating: number
  delivery_rating: number
  description?: string
  is_deleted: boolean
  created_at: string
  updated_at: string
}

export interface ProductCategory {
  id: number
  parent?: ProductCategory
  parent_name?: string
  code: string
  name: string
  description?: string
  sort: number
  is_active: boolean
  children?: ProductCategory[]
  created_at: string
  updated_at: string
}

export interface Product {
  id: number
  code: string
  name: string
  short_name?: string
  specification?: string
  category: ProductCategory
  category_name?: string
  product_type: string
  unit: string
  auxiliary_unit?: string
  conversion_factor: number
  brand?: string
  origin?: string
  weight?: number
  volume?: number
  purchase_price: number
  sales_price: number
  cost_price: number
  last_purchase_price: number
  safety_stock: number
  minimum_order_qty: number
  maximum_order_qty: number
  lead_time?: number
  is_batch_managed: boolean
  is_serial_managed: boolean
  is_expiry_managed: boolean
  shelf_life?: number
  default_warehouse?: { id: number; name: string }
  default_warehouse_name?: string
  default_location?: { id: number; code: string }
  default_supplier?: { id: number; name: string }
  default_supplier_name?: string
  status: string
  description?: string
  is_deleted: boolean
  created_at: string
  updated_at: string
}

export interface SupplierEvaluation {
  id: number
  supplier: Supplier
  supplier_name?: string
  evaluation_no: string
  evaluation_type: string
  evaluation_date: string
  quality_score: number
  delivery_score: number
  price_score: number
  service_score: number
  quality_weight: number
  delivery_weight: number
  price_weight: number
  service_weight: number
  total_score: number
  result: string
  evaluator?: User
  evaluator_name?: string
  description?: string
  improvement_suggestions?: string
  is_deleted: boolean
  created_at: string
  updated_at: string
}

export interface PurchaseRequisitionItem {
  id: number
  requisition: number
  line_no: number
  product: Product
  product_name?: string
  product_code?: string
  description?: string
  quantity: number
  unit: string
  unit_price: number
  amount: number
  required_date?: string
  remark?: string
  created_at: string
  updated_at: string
}

export interface PurchaseRequisition {
  id: number
  requisition_no: string
  subject?: string
  department?: { id: number; name: string }
  department_name?: string
  requester?: User
  requester_name?: string
  required_date?: string
  urgent_level: string
  total_amount: number
  status: string
  description?: string
  approved_by?: User
  approved_by_name?: string
  approved_at?: string
  approval_comment?: string
  is_deleted: boolean
  items: PurchaseRequisitionItem[]
  created_at: string
  updated_at: string
}

export interface PurchaseOrderItem {
  id: number
  order: number
  line_no: number
  product: Product
  product_name?: string
  product_code?: string
  description?: string
  quantity: number
  unit: string
  unit_price: number
  amount: number
  received_qty: number
  returned_qty: number
  delivery_date?: string
  remark?: string
  created_at: string
  updated_at: string
}

export interface PurchaseOrder {
  id: number
  order_no: string
  subject?: string
  supplier: Supplier
  supplier_name?: string
  supplier_contact?: string
  supplier_phone?: string
  requisition?: PurchaseRequisition
  requisition_no?: string
  order_date: string
  delivery_date?: string
  actual_delivery_date?: string
  warehouse?: { id: number; name: string }
  warehouse_name?: string
  payment_terms?: string
  delivery_terms?: string
  shipping_method?: string
  currency: string
  exchange_rate: number
  subtotal: number
  tax_rate: number
  tax_amount: number
  freight: number
  discount: number
  total_amount: number
  received_qty: number
  returned_qty: number
  invoiced_amount: number
  paid_amount: number
  status: string
  description?: string
  created_by?: User
  created_by_name?: string
  approved_by?: User
  approved_by_name?: string
  approved_at?: string
  is_deleted: boolean
  items: PurchaseOrderItem[]
  created_at: string
  updated_at: string
}

export interface Warehouse {
  id: number
  code: string
  name: string
  warehouse_type: string
  country?: string
  province?: string
  city?: string
  address?: string
  manager?: User
  manager_name?: string
  contact_person?: string
  phone?: string
  is_active: boolean
  description?: string
  is_deleted: boolean
  created_at: string
  updated_at: string
}

export interface WarehouseLocation {
  id: number
  warehouse: Warehouse
  warehouse_name?: string
  warehouse_code?: string
  code: string
  name: string
  location_type: string
  area?: string
  aisle?: string
  rack?: string
  layer?: string
  position?: string
  max_capacity?: number
  capacity_unit?: string
  is_active: boolean
  is_locked: boolean
  description?: string
  is_deleted: boolean
  created_at: string
  updated_at: string
}

export interface InventoryBatch {
  id: number
  batch_no: string
  product: Product
  product_name?: string
  product_code?: string
  supplier?: Supplier
  supplier_name?: string
  manufacture_date?: string
  expiry_date?: string
  initial_quantity: number
  current_quantity: number
  purchase_order?: PurchaseOrder
  order_no?: string
  is_active: boolean
  description?: string
  created_at: string
  updated_at: string
}

export interface InventorySerial {
  id: number
  serial_no: string
  product: Product
  product_name?: string
  product_code?: string
  batch?: InventoryBatch
  batch_no?: string
  warehouse?: Warehouse
  warehouse_name?: string
  location?: WarehouseLocation
  location_code?: string
  supplier?: Supplier
  supplier_name?: string
  customer?: { id: number; name: string }
  customer_name?: string
  manufacture_date?: string
  expiry_date?: string
  status: string
  purchase_order?: PurchaseOrder
  purchase_order_no?: string
  sales_order?: SalesOrder
  sales_order_no?: string
  is_active: boolean
  description?: string
  created_at: string
  updated_at: string
}

export interface Inventory {
  id: number
  product: Product
  product_name?: string
  product_code?: string
  warehouse: Warehouse
  warehouse_name?: string
  location?: WarehouseLocation
  location_code?: string
  batch?: InventoryBatch
  batch_no?: string
  quantity: number
  reserved_quantity: number
  available_quantity: number
  on_order_quantity: number
  unit: string
  unit_cost: number
  total_cost: number
  last_receipt_date?: string
  last_issue_date?: string
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface InventoryAlert {
  id: number
  alert_type: string
  alert_no: string
  product: Product
  product_name?: string
  product_code?: string
  warehouse?: Warehouse
  warehouse_name?: string
  location?: WarehouseLocation
  location_code?: string
  batch?: InventoryBatch
  batch_no?: string
  current_quantity: number
  threshold_quantity?: number
  expiry_date?: string
  days_until_expiry?: number
  status: string
  priority: string
  assigned_to?: User
  assigned_to_name?: string
  description?: string
  resolution_notes?: string
  resolved_at?: string
  created_at: string
  updated_at: string
}

export interface InventoryTransaction {
  id: number
  transaction_no: string
  transaction_type: string
  direction: string
  transaction_date: string
  product: Product
  product_name?: string
  product_code?: string
  warehouse: Warehouse
  warehouse_name?: string
  location?: WarehouseLocation
  location_code?: string
  batch?: InventoryBatch
  batch_no?: string
  serial?: InventorySerial
  serial_no?: string
  quantity: number
  unit: string
  unit_cost?: number
  amount?: number
  reference_no?: string
  reference_type?: string
  before_qty?: number
  after_qty?: number
  description?: string
  created_by?: User
  created_by_name?: string
  created_at: string
  updated_at: string
}

export interface WarehouseReceiptItem {
  id: number
  receipt: number
  line_no: number
  product: Product
  product_name?: string
  product_code?: string
  description?: string
  quantity: number
  received_quantity: number
  rejected_quantity: number
  unit: string
  unit_price: number
  amount: number
  batch?: string
  batch_no?: string
  manufacture_date?: string
  expiry_date?: string
  warehouse?: Warehouse
  warehouse_name?: string
  location?: WarehouseLocation
  location_code?: string
  inspection_result?: string
  inspection_remark?: string
  remark?: string
  created_at: string
  updated_at: string
}

export interface WarehouseReceipt {
  id: number
  receipt_no: string
  receipt_type: string
  subject?: string
  warehouse: Warehouse
  warehouse_name?: string
  location?: WarehouseLocation
  location_code?: string
  supplier?: Supplier
  supplier_name?: string
  purchase_order?: PurchaseOrder
  purchase_order_no?: string
  production_order?: { id: number; production_no: string }
  delivery_no?: string
  delivery_date?: string
  total_quantity: number
  total_amount: number
  inspection_status: string
  status: string
  description?: string
  created_by?: User
  created_by_name?: string
  received_by?: User
  received_by_name?: string
  received_at?: string
  is_deleted: boolean
  items: WarehouseReceiptItem[]
  created_at: string
  updated_at: string
}

export interface ReceiptInspection {
  id: number
  inspection_no: string
  receipt: WarehouseReceipt
  receipt_no?: string
  receipt_item?: WarehouseReceiptItem
  product: Product
  product_name?: string
  product_code?: string
  inspection_type: string
  inspection_date: string
  total_qty: number
  sample_qty: number
  passed_qty: number
  rejected_qty: number
  result: string
  inspector?: User
  inspector_name?: string
  description?: string
  defects?: string
  is_deleted: boolean
  created_at: string
  updated_at: string
}

export interface SalesOrderItem {
  id: number
  order: number
  line_no: number
  product: Product
  product_name?: string
  product_code?: string
  description?: string
  quantity: number
  unit: string
  unit_price: number
  discount_rate: number
  amount: number
  shipped_qty: number
  returned_qty: number
  delivery_date?: string
  warehouse?: Warehouse
  warehouse_name?: string
  remark?: string
  created_at: string
  updated_at: string
}

export interface SalesOrder {
  id: number
  order_no: string
  subject?: string
  customer: { id: number; name: string }
  customer_name?: string
  customer_contact?: string
  customer_phone?: string
  order_date: string
  delivery_date?: string
  actual_delivery_date?: string
  warehouse?: Warehouse
  warehouse_name?: string
  delivery_address?: string
  delivery_contact?: string
  delivery_phone?: string
  payment_terms?: string
  delivery_terms?: string
  shipping_method?: string
  carrier?: string
  tracking_no?: string
  currency: string
  exchange_rate: number
  subtotal: number
  tax_rate: number
  tax_amount: number
  freight: number
  discount: number
  total_amount: number
  shipped_qty: number
  returned_qty: number
  invoiced_amount: number
  received_amount: number
  status: string
  description?: string
  created_by?: User
  created_by_name?: string
  approved_by?: User
  approved_by_name?: string
  approved_at?: string
  is_deleted: boolean
  items: SalesOrderItem[]
  created_at: string
  updated_at: string
}

export interface DeliveryNoteItem {
  id: number
  delivery_note: number
  sales_order_item?: SalesOrderItem
  line_no: number
  product: Product
  product_name?: string
  product_code?: string
  description?: string
  quantity: number
  picked_quantity: number
  shipped_quantity: number
  unit: string
  unit_price: number
  amount: number
  warehouse?: Warehouse
  warehouse_name?: string
  location?: WarehouseLocation
  location_code?: string
  batch?: InventoryBatch
  batch_no?: string
  remark?: string
  created_at: string
  updated_at: string
}

export interface DeliveryNote {
  id: number
  delivery_no: string
  delivery_type: string
  subject?: string
  sales_order?: SalesOrder
  sales_order_no?: string
  customer: { id: number; name: string }
  customer_name?: string
  warehouse?: Warehouse
  warehouse_name?: string
  delivery_date?: string
  actual_delivery_date?: string
  delivery_address?: string
  delivery_contact?: string
  delivery_phone?: string
  shipping_method?: string
  carrier?: string
  tracking_no?: string
  total_quantity: number
  total_amount: number
  status: string
  description?: string
  created_by?: User
  created_by_name?: string
  shipper?: User
  shipper_name?: string
  shipped_at?: string
  receiver_name?: string
  received_at?: string
  is_deleted: boolean
  items: DeliveryNoteItem[]
  created_at: string
  updated_at: string
}

export interface SalesInvoiceItem {
  id: number
  invoice: number
  sales_order_item?: SalesOrderItem
  delivery_item?: DeliveryNoteItem
  line_no: number
  product: Product
  product_name?: string
  product_code?: string
  description?: string
  quantity: number
  unit: string
  unit_price: number
  discount_rate: number
  amount: number
  tax_amount: number
  remark?: string
  created_at: string
  updated_at: string
}

export interface SalesInvoice {
  id: number
  invoice_no: string
  invoice_code?: string
  invoice_type: string
  sales_order?: SalesOrder
  sales_order_no?: string
  delivery_note?: DeliveryNote
  delivery_note_no?: string
  customer: { id: number; name: string }
  customer_name?: string
  invoice_date: string
  period?: { id: number; name: string }
  period_name?: string
  customer_tax_no?: string
  customer_address?: string
  customer_phone?: string
  customer_bank?: string
  customer_bank_account?: string
  subtotal: number
  tax_rate: number
  tax_amount: number
  total_amount: number
  status: string
  description?: string
  created_by?: User
  created_by_name?: string
  approved_by?: User
  approved_by_name?: string
  approved_at?: string
  is_deleted: boolean
  items: SalesInvoiceItem[]
  created_at: string
  updated_at: string
}

export interface SalesReturnItem {
  id: number
  return_order: number
  sales_order_item?: SalesOrderItem
  delivery_item?: DeliveryNoteItem
  line_no: number
  product: Product
  product_name?: string
  product_code?: string
  description?: string
  quantity: number
  received_quantity: number
  unit: string
  unit_price: number
  amount: number
  warehouse?: Warehouse
  warehouse_name?: string
  location?: WarehouseLocation
  location_code?: string
  batch?: InventoryBatch
  batch_no?: string
  return_reason?: string
  inspection_result?: string
  remark?: string
  created_at: string
  updated_at: string
}

export interface SalesReturn {
  id: number
  return_no: string
  return_type: string
  subject?: string
  sales_order?: SalesOrder
  sales_order_no?: string
  delivery_note?: DeliveryNote
  delivery_note_no?: string
  sales_invoice?: SalesInvoice
  sales_invoice_no?: string
  customer: { id: number; name: string }
  customer_name?: string
  return_date: string
  received_date?: string
  warehouse?: Warehouse
  warehouse_name?: string
  total_quantity: number
  total_amount: number
  refund_amount: number
  reason?: string
  status: string
  description?: string
  created_by?: User
  created_by_name?: string
  approved_by?: User
  approved_by_name?: string
  approved_at?: string
  is_deleted: boolean
  items: SalesReturnItem[]
  created_at: string
  updated_at: string
}
