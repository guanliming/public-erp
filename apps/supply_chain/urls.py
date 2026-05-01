from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    SupplierViewSet, ProductCategoryViewSet, ProductViewSet,
    SupplierEvaluationViewSet, PurchaseRequisitionViewSet, PurchaseOrderViewSet,
    WarehouseViewSet, WarehouseLocationViewSet, InventoryBatchViewSet,
    InventorySerialViewSet, InventoryViewSet, InventoryAlertViewSet,
    InventoryTransactionViewSet, WarehouseReceiptViewSet, ReceiptInspectionViewSet,
    SalesOrderViewSet, DeliveryNoteViewSet, SalesInvoiceViewSet, SalesReturnViewSet
)

router = DefaultRouter()

router.register(r'suppliers', SupplierViewSet, basename='supplier')
router.register(r'product-categories', ProductCategoryViewSet, basename='product-category')
router.register(r'products', ProductViewSet, basename='product')
router.register(r'supplier-evaluations', SupplierEvaluationViewSet, basename='supplier-evaluation')
router.register(r'purchase-requisitions', PurchaseRequisitionViewSet, basename='purchase-requisition')
router.register(r'purchase-orders', PurchaseOrderViewSet, basename='purchase-order')
router.register(r'warehouses', WarehouseViewSet, basename='warehouse')
router.register(r'warehouse-locations', WarehouseLocationViewSet, basename='warehouse-location')
router.register(r'inventory-batches', InventoryBatchViewSet, basename='inventory-batch')
router.register(r'inventory-serials', InventorySerialViewSet, basename='inventory-serial')
router.register(r'inventories', InventoryViewSet, basename='inventory')
router.register(r'inventory-alerts', InventoryAlertViewSet, basename='inventory-alert')
router.register(r'inventory-transactions', InventoryTransactionViewSet, basename='inventory-transaction')
router.register(r'warehouse-receipts', WarehouseReceiptViewSet, basename='warehouse-receipt')
router.register(r'receipt-inspections', ReceiptInspectionViewSet, basename='receipt-inspection')
router.register(r'sales-orders', SalesOrderViewSet, basename='sales-order')
router.register(r'delivery-notes', DeliveryNoteViewSet, basename='delivery-note')
router.register(r'sales-invoices', SalesInvoiceViewSet, basename='sales-invoice')
router.register(r'sales-returns', SalesReturnViewSet, basename='sales-return')

urlpatterns = [
    path('', include(router.urls)),
]