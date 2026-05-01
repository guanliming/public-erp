import { request } from './request'
import type {
  Supplier,
  ProductCategory,
  Product,
  SupplierEvaluation,
  PurchaseRequisition,
  PurchaseOrder,
  Warehouse,
  WarehouseLocation,
  InventoryBatch,
  InventorySerial,
  Inventory,
  InventoryAlert,
  InventoryTransaction,
  WarehouseReceipt,
  ReceiptInspection,
  SalesOrder,
  DeliveryNote,
  SalesInvoice,
  SalesReturn,
  PaginationParams,
  PaginationResponse,
} from '@/types'

export const supplierApi = {
  list(params?: PaginationParams & { simple?: boolean; show_deleted?: boolean }) {
    return request.get<PaginationResponse<Supplier>>('/supply-chain/suppliers/', { params })
  },

  get(id: number) {
    return request.get<Supplier>(`/supply-chain/suppliers/${id}/`)
  },

  create(data: Partial<Supplier>) {
    return request.post<Supplier>('/supply-chain/suppliers/', data)
  },

  update(id: number, data: Partial<Supplier>) {
    return request.put<Supplier>(`/supply-chain/suppliers/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/supply-chain/suppliers/${id}/`)
  },

  activate(id: number) {
    return request.post(`/supply-chain/suppliers/${id}/activate/`)
  },

  deactivate(id: number) {
    return request.post(`/supply-chain/suppliers/${id}/deactivate/`)
  },

  softDelete(id: number) {
    return request.post(`/supply-chain/suppliers/${id}/delete/`)
  },

  getActive() {
    return request.get<Supplier[]>('/supply-chain/suppliers/active/')
  },
}

export const productCategoryApi = {
  list(params?: PaginationParams & { simple?: boolean; show_inactive?: boolean }) {
    return request.get<PaginationResponse<ProductCategory>>('/supply-chain/product-categories/', { params })
  },

  get(id: number) {
    return request.get<ProductCategory>(`/supply-chain/product-categories/${id}/`)
  },

  create(data: Partial<ProductCategory>) {
    return request.post<ProductCategory>('/supply-chain/product-categories/', data)
  },

  update(id: number, data: Partial<ProductCategory>) {
    return request.put<ProductCategory>(`/supply-chain/product-categories/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/supply-chain/product-categories/${id}/`)
  },

  getTree() {
    return request.get<ProductCategory[]>('/supply-chain/product-categories/tree/')
  },

  getList() {
    return request.get<ProductCategory[]>('/supply-chain/product-categories/list/')
  },
}

export const productApi = {
  list(params?: PaginationParams & { simple?: boolean; show_deleted?: boolean }) {
    return request.get<PaginationResponse<Product>>('/supply-chain/products/', { params })
  },

  get(id: number) {
    return request.get<Product>(`/supply-chain/products/${id}/`)
  },

  create(data: Partial<Product>) {
    return request.post<Product>('/supply-chain/products/', data)
  },

  update(id: number, data: Partial<Product>) {
    return request.put<Product>(`/supply-chain/products/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/supply-chain/products/${id}/`)
  },

  activate(id: number) {
    return request.post(`/supply-chain/products/${id}/activate/`)
  },

  deactivate(id: number) {
    return request.post(`/supply-chain/products/${id}/deactivate/`)
  },

  softDelete(id: number) {
    return request.post(`/supply-chain/products/${id}/delete/`)
  },

  getActive() {
    return request.get<Product[]>('/supply-chain/products/active/')
  },
}

export const supplierEvaluationApi = {
  list(params?: PaginationParams & { show_deleted?: boolean }) {
    return request.get<PaginationResponse<SupplierEvaluation>>('/supply-chain/supplier-evaluations/', { params })
  },

  get(id: number) {
    return request.get<SupplierEvaluation>(`/supply-chain/supplier-evaluations/${id}/`)
  },

  create(data: Partial<SupplierEvaluation>) {
    return request.post<SupplierEvaluation>('/supply-chain/supplier-evaluations/', data)
  },

  update(id: number, data: Partial<SupplierEvaluation>) {
    return request.put<SupplierEvaluation>(`/supply-chain/supplier-evaluations/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/supply-chain/supplier-evaluations/${id}/`)
  },

  softDelete(id: number) {
    return request.post(`/supply-chain/supplier-evaluations/${id}/delete/`)
  },
}

export const purchaseRequisitionApi = {
  list(params?: PaginationParams & { show_deleted?: boolean }) {
    return request.get<PaginationResponse<PurchaseRequisition>>('/supply-chain/purchase-requisitions/', { params })
  },

  get(id: number) {
    return request.get<PurchaseRequisition>(`/supply-chain/purchase-requisitions/${id}/`)
  },

  create(data: Partial<PurchaseRequisition>) {
    return request.post<PurchaseRequisition>('/supply-chain/purchase-requisitions/', data)
  },

  update(id: number, data: Partial<PurchaseRequisition>) {
    return request.put<PurchaseRequisition>(`/supply-chain/purchase-requisitions/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/supply-chain/purchase-requisitions/${id}/`)
  },

  submit(id: number) {
    return request.post(`/supply-chain/purchase-requisitions/${id}/submit/`)
  },

  approve(id: number) {
    return request.post(`/supply-chain/purchase-requisitions/${id}/approve/`)
  },

  reject(id: number, data?: { approval_comment?: string }) {
    return request.post(`/supply-chain/purchase-requisitions/${id}/reject/`, data)
  },

  cancel(id: number) {
    return request.post(`/supply-chain/purchase-requisitions/${id}/cancel/`)
  },

  softDelete(id: number) {
    return request.post(`/supply-chain/purchase-requisitions/${id}/delete/`)
  },
}

export const purchaseOrderApi = {
  list(params?: PaginationParams & { show_deleted?: boolean }) {
    return request.get<PaginationResponse<PurchaseOrder>>('/supply-chain/purchase-orders/', { params })
  },

  get(id: number) {
    return request.get<PurchaseOrder>(`/supply-chain/purchase-orders/${id}/`)
  },

  create(data: Partial<PurchaseOrder>) {
    return request.post<PurchaseOrder>('/supply-chain/purchase-orders/', data)
  },

  update(id: number, data: Partial<PurchaseOrder>) {
    return request.put<PurchaseOrder>(`/supply-chain/purchase-orders/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/supply-chain/purchase-orders/${id}/`)
  },

  submit(id: number) {
    return request.post(`/supply-chain/purchase-orders/${id}/submit/`)
  },

  approve(id: number) {
    return request.post(`/supply-chain/purchase-orders/${id}/approve/`)
  },

  reject(id: number) {
    return request.post(`/supply-chain/purchase-orders/${id}/reject/`)
  },

  confirm(id: number) {
    return request.post(`/supply-chain/purchase-orders/${id}/confirm/`)
  },

  cancel(id: number) {
    return request.post(`/supply-chain/purchase-orders/${id}/cancel/`)
  },

  close(id: number) {
    return request.post(`/supply-chain/purchase-orders/${id}/close/`)
  },

  softDelete(id: number) {
    return request.post(`/supply-chain/purchase-orders/${id}/delete/`)
  },
}

export const warehouseApi = {
  list(params?: PaginationParams & { simple?: boolean; show_deleted?: boolean; show_inactive?: boolean }) {
    return request.get<PaginationResponse<Warehouse>>('/supply-chain/warehouses/', { params })
  },

  get(id: number) {
    return request.get<Warehouse>(`/supply-chain/warehouses/${id}/`)
  },

  create(data: Partial<Warehouse>) {
    return request.post<Warehouse>('/supply-chain/warehouses/', data)
  },

  update(id: number, data: Partial<Warehouse>) {
    return request.put<Warehouse>(`/supply-chain/warehouses/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/supply-chain/warehouses/${id}/`)
  },

  activate(id: number) {
    return request.post(`/supply-chain/warehouses/${id}/activate/`)
  },

  deactivate(id: number) {
    return request.post(`/supply-chain/warehouses/${id}/deactivate/`)
  },

  softDelete(id: number) {
    return request.post(`/supply-chain/warehouses/${id}/delete/`)
  },

  getActive() {
    return request.get<Warehouse[]>('/supply-chain/warehouses/active/')
  },
}

export const warehouseLocationApi = {
  list(params?: PaginationParams & { show_deleted?: boolean; show_inactive?: boolean }) {
    return request.get<PaginationResponse<WarehouseLocation>>('/supply-chain/warehouse-locations/', { params })
  },

  get(id: number) {
    return request.get<WarehouseLocation>(`/supply-chain/warehouse-locations/${id}/`)
  },

  create(data: Partial<WarehouseLocation>) {
    return request.post<WarehouseLocation>('/supply-chain/warehouse-locations/', data)
  },

  update(id: number, data: Partial<WarehouseLocation>) {
    return request.put<WarehouseLocation>(`/supply-chain/warehouse-locations/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/supply-chain/warehouse-locations/${id}/`)
  },

  activate(id: number) {
    return request.post(`/supply-chain/warehouse-locations/${id}/activate/`)
  },

  deactivate(id: number) {
    return request.post(`/supply-chain/warehouse-locations/${id}/deactivate/`)
  },

  lock(id: number) {
    return request.post(`/supply-chain/warehouse-locations/${id}/lock/`)
  },

  unlock(id: number) {
    return request.post(`/supply-chain/warehouse-locations/${id}/unlock/`)
  },
}

export const inventoryBatchApi = {
  list(params?: PaginationParams & { show_inactive?: boolean }) {
    return request.get<PaginationResponse<InventoryBatch>>('/supply-chain/inventory-batches/', { params })
  },

  get(id: number) {
    return request.get<InventoryBatch>(`/supply-chain/inventory-batches/${id}/`)
  },

  create(data: Partial<InventoryBatch>) {
    return request.post<InventoryBatch>('/supply-chain/inventory-batches/', data)
  },

  update(id: number, data: Partial<InventoryBatch>) {
    return request.put<InventoryBatch>(`/supply-chain/inventory-batches/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/supply-chain/inventory-batches/${id}/`)
  },
}

export const inventorySerialApi = {
  list(params?: PaginationParams & { show_inactive?: boolean }) {
    return request.get<PaginationResponse<InventorySerial>>('/supply-chain/inventory-serials/', { params })
  },

  get(id: number) {
    return request.get<InventorySerial>(`/supply-chain/inventory-serials/${id}/`)
  },

  create(data: Partial<InventorySerial>) {
    return request.post<InventorySerial>('/supply-chain/inventory-serials/', data)
  },

  update(id: number, data: Partial<InventorySerial>) {
    return request.put<InventorySerial>(`/supply-chain/inventory-serials/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/supply-chain/inventory-serials/${id}/`)
  },
}

export const inventoryApi = {
  list(params?: PaginationParams & { show_inactive?: boolean }) {
    return request.get<PaginationResponse<Inventory>>('/supply-chain/inventories/', { params })
  },

  get(id: number) {
    return request.get<Inventory>(`/supply-chain/inventories/${id}/`)
  },

  getLowStock() {
    return request.get<Inventory[]>('/supply-chain/inventories/low-stock/')
  },

  getExpiringSoon(days?: number) {
    const params = days ? { days } : {}
    return request.get<Inventory[]>('/supply-chain/inventories/expiring-soon/', { params })
  },

  getByProduct(productId: number) {
    return request.get<Inventory[]>(`/supply-chain/inventories/by-product/?product=${productId}`)
  },

  getByWarehouse(warehouseId: number) {
    return request.get<Inventory[]>(`/supply-chain/inventories/by-warehouse/?warehouse=${warehouseId}`)
  },
}

export const inventoryAlertApi = {
  list(params?: PaginationParams) {
    return request.get<PaginationResponse<InventoryAlert>>('/supply-chain/inventory-alerts/', { params })
  },

  get(id: number) {
    return request.get<InventoryAlert>(`/supply-chain/inventory-alerts/${id}/`)
  },

  resolve(id: number, data?: { resolution_notes?: string }) {
    return request.post(`/supply-chain/inventory-alerts/${id}/resolve/`, data)
  },

  ignore(id: number) {
    return request.post(`/supply-chain/inventory-alerts/${id}/ignore/`)
  },

  getActive() {
    return request.get<InventoryAlert[]>('/supply-chain/inventory-alerts/active/')
  },
}

export const inventoryTransactionApi = {
  list(params?: PaginationParams) {
    return request.get<PaginationResponse<InventoryTransaction>>('/supply-chain/inventory-transactions/', { params })
  },

  get(id: number) {
    return request.get<InventoryTransaction>(`/supply-chain/inventory-transactions/${id}/`)
  },

  getByProduct(productId: number, startDate?: string, endDate?: string) {
    const params: Record<string, string> = { product: productId.toString() }
    if (startDate) params.start_date = startDate
    if (endDate) params.end_date = endDate
    return request.get<InventoryTransaction[]>('/supply-chain/inventory-transactions/by-product/', { params })
  },

  getByWarehouse(warehouseId: number, startDate?: string, endDate?: string) {
    const params: Record<string, string> = { warehouse: warehouseId.toString() }
    if (startDate) params.start_date = startDate
    if (endDate) params.end_date = endDate
    return request.get<InventoryTransaction[]>('/supply-chain/inventory-transactions/by-warehouse/', { params })
  },
}

export const warehouseReceiptApi = {
  list(params?: PaginationParams & { show_deleted?: boolean }) {
    return request.get<PaginationResponse<WarehouseReceipt>>('/supply-chain/warehouse-receipts/', { params })
  },

  get(id: number) {
    return request.get<WarehouseReceipt>(`/supply-chain/warehouse-receipts/${id}/`)
  },

  create(data: Partial<WarehouseReceipt>) {
    return request.post<WarehouseReceipt>('/supply-chain/warehouse-receipts/', data)
  },

  update(id: number, data: Partial<WarehouseReceipt>) {
    return request.put<WarehouseReceipt>(`/supply-chain/warehouse-receipts/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/supply-chain/warehouse-receipts/${id}/`)
  },

  submit(id: number) {
    return request.post(`/supply-chain/warehouse-receipts/${id}/submit/`)
  },

  receive(id: number) {
    return request.post(`/supply-chain/warehouse-receipts/${id}/receive/`)
  },

  inspect(id: number) {
    return request.post(`/supply-chain/warehouse-receipts/${id}/inspect/`)
  },

  cancel(id: number) {
    return request.post(`/supply-chain/warehouse-receipts/${id}/cancel/`)
  },

  softDelete(id: number) {
    return request.post(`/supply-chain/warehouse-receipts/${id}/delete/`)
  },
}

export const receiptInspectionApi = {
  list(params?: PaginationParams & { show_deleted?: boolean }) {
    return request.get<PaginationResponse<ReceiptInspection>>('/supply-chain/receipt-inspections/', { params })
  },

  get(id: number) {
    return request.get<ReceiptInspection>(`/supply-chain/receipt-inspections/${id}/`)
  },

  create(data: Partial<ReceiptInspection>) {
    return request.post<ReceiptInspection>('/supply-chain/receipt-inspections/', data)
  },

  update(id: number, data: Partial<ReceiptInspection>) {
    return request.put<ReceiptInspection>(`/supply-chain/receipt-inspections/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/supply-chain/receipt-inspections/${id}/`)
  },

  softDelete(id: number) {
    return request.post(`/supply-chain/receipt-inspections/${id}/delete/`)
  },
}

export const salesOrderApi = {
  list(params?: PaginationParams & { show_deleted?: boolean }) {
    return request.get<PaginationResponse<SalesOrder>>('/supply-chain/sales-orders/', { params })
  },

  get(id: number) {
    return request.get<SalesOrder>(`/supply-chain/sales-orders/${id}/`)
  },

  create(data: Partial<SalesOrder>) {
    return request.post<SalesOrder>('/supply-chain/sales-orders/', data)
  },

  update(id: number, data: Partial<SalesOrder>) {
    return request.put<SalesOrder>(`/supply-chain/sales-orders/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/supply-chain/sales-orders/${id}/`)
  },

  submit(id: number) {
    return request.post(`/supply-chain/sales-orders/${id}/submit/`)
  },

  approve(id: number) {
    return request.post(`/supply-chain/sales-orders/${id}/approve/`)
  },

  reject(id: number) {
    return request.post(`/supply-chain/sales-orders/${id}/reject/`)
  },

  confirm(id: number) {
    return request.post(`/supply-chain/sales-orders/${id}/confirm/`)
  },

  cancel(id: number) {
    return request.post(`/supply-chain/sales-orders/${id}/cancel/`)
  },

  close(id: number) {
    return request.post(`/supply-chain/sales-orders/${id}/close/`)
  },

  softDelete(id: number) {
    return request.post(`/supply-chain/sales-orders/${id}/delete/`)
  },
}

export const deliveryNoteApi = {
  list(params?: PaginationParams & { show_deleted?: boolean }) {
    return request.get<PaginationResponse<DeliveryNote>>('/supply-chain/delivery-notes/', { params })
  },

  get(id: number) {
    return request.get<DeliveryNote>(`/supply-chain/delivery-notes/${id}/`)
  },

  create(data: Partial<DeliveryNote>) {
    return request.post<DeliveryNote>('/supply-chain/delivery-notes/', data)
  },

  update(id: number, data: Partial<DeliveryNote>) {
    return request.put<DeliveryNote>(`/supply-chain/delivery-notes/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/supply-chain/delivery-notes/${id}/`)
  },

  submit(id: number) {
    return request.post(`/supply-chain/delivery-notes/${id}/submit/`)
  },

  pick(id: number) {
    return request.post(`/supply-chain/delivery-notes/${id}/pick/`)
  },

  ship(id: number) {
    return request.post(`/supply-chain/delivery-notes/${id}/ship/`)
  },

  deliver(id: number, data?: { receiver_name?: string }) {
    return request.post(`/supply-chain/delivery-notes/${id}/deliver/`, data)
  },

  cancel(id: number) {
    return request.post(`/supply-chain/delivery-notes/${id}/cancel/`)
  },

  softDelete(id: number) {
    return request.post(`/supply-chain/delivery-notes/${id}/delete/`)
  },
}

export const salesInvoiceApi = {
  list(params?: PaginationParams & { show_deleted?: boolean }) {
    return request.get<PaginationResponse<SalesInvoice>>('/supply-chain/sales-invoices/', { params })
  },

  get(id: number) {
    return request.get<SalesInvoice>(`/supply-chain/sales-invoices/${id}/`)
  },

  create(data: Partial<SalesInvoice>) {
    return request.post<SalesInvoice>('/supply-chain/sales-invoices/', data)
  },

  update(id: number, data: Partial<SalesInvoice>) {
    return request.put<SalesInvoice>(`/supply-chain/sales-invoices/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/supply-chain/sales-invoices/${id}/`)
  },

  submit(id: number) {
    return request.post(`/supply-chain/sales-invoices/${id}/submit/`)
  },

  approve(id: number) {
    return request.post(`/supply-chain/sales-invoices/${id}/approve/`)
  },

  cancel(id: number) {
    return request.post(`/supply-chain/sales-invoices/${id}/cancel/`)
  },

  softDelete(id: number) {
    return request.post(`/supply-chain/sales-invoices/${id}/delete/`)
  },
}

export const salesReturnApi = {
  list(params?: PaginationParams & { show_deleted?: boolean }) {
    return request.get<PaginationResponse<SalesReturn>>('/supply-chain/sales-returns/', { params })
  },

  get(id: number) {
    return request.get<SalesReturn>(`/supply-chain/sales-returns/${id}/`)
  },

  create(data: Partial<SalesReturn>) {
    return request.post<SalesReturn>('/supply-chain/sales-returns/', data)
  },

  update(id: number, data: Partial<SalesReturn>) {
    return request.put<SalesReturn>(`/supply-chain/sales-returns/${id}/`, data)
  },

  delete(id: number) {
    return request.delete(`/supply-chain/sales-returns/${id}/`)
  },

  submit(id: number) {
    return request.post(`/supply-chain/sales-returns/${id}/submit/`)
  },

  approve(id: number) {
    return request.post(`/supply-chain/sales-returns/${id}/approve/`)
  },

  reject(id: number) {
    return request.post(`/supply-chain/sales-returns/${id}/reject/`)
  },

  receive(id: number) {
    return request.post(`/supply-chain/sales-returns/${id}/receive/`)
  },

  inspect(id: number) {
    return request.post(`/supply-chain/sales-returns/${id}/inspect/`)
  },

  refund(id: number, data?: { refund_amount?: number }) {
    return request.post(`/supply-chain/sales-returns/${id}/refund/`, data)
  },

  close(id: number) {
    return request.post(`/supply-chain/sales-returns/${id}/close/`)
  },

  cancel(id: number) {
    return request.post(`/supply-chain/sales-returns/${id}/cancel/`)
  },

  softDelete(id: number) {
    return request.post(`/supply-chain/sales-returns/${id}/delete/`)
  },
}
