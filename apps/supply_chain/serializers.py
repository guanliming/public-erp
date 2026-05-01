from rest_framework import serializers
from .models import (
    Supplier, ProductCategory, Product, SupplierEvaluation,
    PurchaseRequisition, PurchaseRequisitionItem, PurchaseOrder, PurchaseOrderItem,
    Warehouse, WarehouseLocation, InventoryBatch, InventorySerial, Inventory,
    InventoryAlert, InventoryTransaction, WarehouseReceipt, WarehouseReceiptItem,
    ReceiptInspection, SalesOrder, SalesOrderItem, DeliveryNote, DeliveryNoteItem,
    SalesInvoice, SalesInvoiceItem, SalesReturn, SalesReturnItem
)


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = ['id', 'code', 'name', 'short_name', 'supplier_type', 'status',
                  'contact_person', 'phone', 'mobile', 'email', 'fax',
                  'country', 'province', 'city', 'address', 'zip_code',
                  'tax_no', 'bank_name', 'bank_account',
                  'credit_limit', 'credit_days', 'discount_rate',
                  'rating', 'quality_rating', 'delivery_rating',
                  'description', 'is_deleted', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class SupplierSimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = ['id', 'code', 'name', 'status']


class ProductCategorySerializer(serializers.ModelSerializer):
    parent_name = serializers.CharField(source='parent.name', read_only=True)
    children = serializers.SerializerMethodField()
    
    class Meta:
        model = ProductCategory
        fields = ['id', 'parent', 'parent_name', 'code', 'name', 'description',
                  'sort', 'is_active', 'children', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_children(self, obj):
        children = obj.children.filter(is_active=True).order_by('code')
        return ProductCategorySimpleSerializer(children, many=True, context=self.context).data


class ProductCategorySimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductCategory
        fields = ['id', 'code', 'name', 'is_active']


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    default_warehouse_name = serializers.CharField(source='default_warehouse.name', read_only=True)
    default_supplier_name = serializers.CharField(source='default_supplier.name', read_only=True)
    
    class Meta:
        model = Product
        fields = ['id', 'code', 'name', 'short_name', 'specification', 'category',
                  'category_name', 'product_type', 'unit', 'auxiliary_unit',
                  'conversion_factor', 'brand', 'origin', 'weight', 'volume',
                  'purchase_price', 'sales_price', 'cost_price', 'last_purchase_price',
                  'safety_stock', 'minimum_order_qty', 'maximum_order_qty', 'lead_time',
                  'is_batch_managed', 'is_serial_managed', 'is_expiry_managed', 'shelf_life',
                  'default_warehouse', 'default_warehouse_name', 'default_location',
                  'default_supplier', 'default_supplier_name', 'status', 'description',
                  'is_deleted', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class ProductSimpleSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    
    class Meta:
        model = Product
        fields = ['id', 'code', 'name', 'category', 'category_name', 'product_type',
                  'unit', 'purchase_price', 'sales_price', 'status']


class SupplierEvaluationSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    evaluator_name = serializers.CharField(source='evaluator.username', read_only=True)
    
    class Meta:
        model = SupplierEvaluation
        fields = ['id', 'supplier', 'supplier_name', 'evaluation_no', 'evaluation_type',
                  'evaluation_date', 'quality_score', 'delivery_score', 'price_score',
                  'service_score', 'quality_weight', 'delivery_weight', 'price_weight',
                  'service_weight', 'total_score', 'result', 'evaluator', 'evaluator_name',
                  'description', 'improvement_suggestions', 'is_deleted', 'created_at', 'updated_at']
        read_only_fields = ['id', 'total_score', 'result', 'created_at', 'updated_at']


class PurchaseRequisitionItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_code = serializers.CharField(source='product.code', read_only=True)
    
    class Meta:
        model = PurchaseRequisitionItem
        fields = ['id', 'requisition', 'line_no', 'product', 'product_code', 'product_name',
                  'description', 'quantity', 'unit', 'unit_price', 'amount',
                  'required_date', 'remark', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class PurchaseRequisitionSerializer(serializers.ModelSerializer):
    items = PurchaseRequisitionItemSerializer(many=True, read_only=True)
    department_name = serializers.CharField(source='department.name', read_only=True)
    requester_name = serializers.CharField(source='requester.username', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.username', read_only=True)
    
    class Meta:
        model = PurchaseRequisition
        fields = ['id', 'requisition_no', 'subject', 'department', 'department_name',
                  'requester', 'requester_name', 'required_date', 'urgent_level',
                  'total_amount', 'status', 'description', 'approved_by', 'approved_by_name',
                  'approved_at', 'approval_comment', 'is_deleted', 'items', 'created_at', 'updated_at']
        read_only_fields = ['id', 'requisition_no', 'created_at', 'updated_at']


class PurchaseOrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_code = serializers.CharField(source='product.code', read_only=True)
    
    class Meta:
        model = PurchaseOrderItem
        fields = ['id', 'order', 'line_no', 'product', 'product_code', 'product_name',
                  'description', 'quantity', 'unit', 'unit_price', 'amount',
                  'received_qty', 'returned_qty', 'delivery_date', 'remark',
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'received_qty', 'returned_qty', 'created_at', 'updated_at']


class PurchaseOrderSerializer(serializers.ModelSerializer):
    items = PurchaseOrderItemSerializer(many=True, read_only=True)
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    warehouse_name = serializers.CharField(source='warehouse.name', read_only=True)
    requisition_no = serializers.CharField(source='requisition.requisition_no', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.username', read_only=True)
    
    class Meta:
        model = PurchaseOrder
        fields = ['id', 'order_no', 'subject', 'supplier', 'supplier_name',
                  'supplier_contact', 'supplier_phone', 'requisition', 'requisition_no',
                  'order_date', 'delivery_date', 'actual_delivery_date', 'warehouse',
                  'warehouse_name', 'payment_terms', 'delivery_terms', 'shipping_method',
                  'currency', 'exchange_rate', 'subtotal', 'tax_rate', 'tax_amount',
                  'freight', 'discount', 'total_amount', 'received_qty', 'returned_qty',
                  'invoiced_amount', 'paid_amount', 'status', 'description',
                  'created_by', 'created_by_name', 'approved_by', 'approved_by_name',
                  'approved_at', 'is_deleted', 'items', 'created_at', 'updated_at']
        read_only_fields = ['id', 'order_no', 'received_qty', 'returned_qty',
                           'invoiced_amount', 'paid_amount', 'created_at', 'updated_at']


class WarehouseSerializer(serializers.ModelSerializer):
    manager_name = serializers.CharField(source='manager.username', read_only=True)
    
    class Meta:
        model = Warehouse
        fields = ['id', 'code', 'name', 'warehouse_type', 'country', 'province',
                  'city', 'address', 'manager', 'manager_name', 'contact_person',
                  'phone', 'is_active', 'description', 'is_deleted', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class WarehouseSimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warehouse
        fields = ['id', 'code', 'name', 'warehouse_type', 'is_active']


class WarehouseLocationSerializer(serializers.ModelSerializer):
    warehouse_name = serializers.CharField(source='warehouse.name', read_only=True)
    warehouse_code = serializers.CharField(source='warehouse.code', read_only=True)
    
    class Meta:
        model = WarehouseLocation
        fields = ['id', 'warehouse', 'warehouse_code', 'warehouse_name', 'code', 'name',
                  'location_type', 'area', 'aisle', 'rack', 'layer', 'position',
                  'max_capacity', 'capacity_unit', 'is_active', 'is_locked', 'description',
                  'is_deleted', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class InventoryBatchSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_code = serializers.CharField(source='product.code', read_only=True)
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    order_no = serializers.CharField(source='purchase_order.order_no', read_only=True)
    
    class Meta:
        model = InventoryBatch
        fields = ['id', 'batch_no', 'product', 'product_code', 'product_name',
                  'supplier', 'supplier_name', 'manufacture_date', 'expiry_date',
                  'initial_quantity', 'current_quantity', 'purchase_order', 'order_no',
                  'is_active', 'description', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class InventorySerialSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_code = serializers.CharField(source='product.code', read_only=True)
    batch_no = serializers.CharField(source='batch.batch_no', read_only=True)
    warehouse_name = serializers.CharField(source='warehouse.name', read_only=True)
    location_code = serializers.CharField(source='location.code', read_only=True)
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    purchase_order_no = serializers.CharField(source='purchase_order.order_no', read_only=True)
    sales_order_no = serializers.CharField(source='sales_order.order_no', read_only=True)
    
    class Meta:
        model = InventorySerial
        fields = ['id', 'serial_no', 'product', 'product_code', 'product_name',
                  'batch', 'batch_no', 'warehouse', 'warehouse_name', 'location',
                  'location_code', 'supplier', 'supplier_name', 'customer', 'customer_name',
                  'manufacture_date', 'expiry_date', 'status', 'purchase_order',
                  'purchase_order_no', 'sales_order', 'sales_order_no', 'is_active',
                  'description', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class InventorySerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_code = serializers.CharField(source='product.code', read_only=True)
    warehouse_name = serializers.CharField(source='warehouse.name', read_only=True)
    location_code = serializers.CharField(source='location.code', read_only=True)
    batch_no = serializers.CharField(source='batch.batch_no', read_only=True)
    
    class Meta:
        model = Inventory
        fields = ['id', 'product', 'product_code', 'product_name', 'warehouse',
                  'warehouse_name', 'location', 'location_code', 'batch', 'batch_no',
                  'quantity', 'reserved_quantity', 'available_quantity', 'on_order_quantity',
                  'unit', 'unit_cost', 'total_cost', 'last_receipt_date', 'last_issue_date',
                  'is_active', 'created_at', 'updated_at']
        read_only_fields = ['id', 'available_quantity', 'total_cost', 'created_at', 'updated_at']


class InventoryAlertSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_code = serializers.CharField(source='product.code', read_only=True)
    warehouse_name = serializers.CharField(source='warehouse.name', read_only=True)
    location_code = serializers.CharField(source='location.code', read_only=True)
    batch_no = serializers.CharField(source='batch.batch_no', read_only=True)
    assigned_to_name = serializers.CharField(source='assigned_to.username', read_only=True)
    
    class Meta:
        model = InventoryAlert
        fields = ['id', 'alert_type', 'alert_no', 'product', 'product_code', 'product_name',
                  'warehouse', 'warehouse_name', 'location', 'location_code', 'batch',
                  'batch_no', 'current_quantity', 'threshold_quantity', 'expiry_date',
                  'days_until_expiry', 'status', 'priority', 'assigned_to', 'assigned_to_name',
                  'description', 'resolution_notes', 'resolved_at', 'created_at', 'updated_at']
        read_only_fields = ['id', 'alert_no', 'created_at', 'updated_at']


class InventoryTransactionSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_code = serializers.CharField(source='product.code', read_only=True)
    warehouse_name = serializers.CharField(source='warehouse.name', read_only=True)
    location_code = serializers.CharField(source='location.code', read_only=True)
    batch_no = serializers.CharField(source='batch.batch_no', read_only=True)
    serial_no = serializers.CharField(source='serial.serial_no', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = InventoryTransaction
        fields = ['id', 'transaction_no', 'transaction_type', 'direction', 'transaction_date',
                  'product', 'product_code', 'product_name', 'warehouse', 'warehouse_name',
                  'location', 'location_code', 'batch', 'batch_no', 'serial', 'serial_no',
                  'quantity', 'unit', 'unit_cost', 'amount', 'reference_no', 'reference_type',
                  'before_qty', 'after_qty', 'description', 'created_by', 'created_by_name',
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'transaction_no', 'before_qty', 'after_qty', 'created_at', 'updated_at']


class WarehouseReceiptItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_code = serializers.CharField(source='product.code', read_only=True)
    warehouse_name = serializers.CharField(source='warehouse.name', read_only=True)
    location_code = serializers.CharField(source='location.code', read_only=True)
    
    class Meta:
        model = WarehouseReceiptItem
        fields = ['id', 'receipt', 'line_no', 'product', 'product_code', 'product_name',
                  'description', 'quantity', 'received_quantity', 'rejected_quantity',
                  'unit', 'unit_price', 'amount', 'batch', 'batch_no', 'manufacture_date',
                  'expiry_date', 'warehouse', 'warehouse_name', 'location', 'location_code',
                  'inspection_result', 'inspection_remark', 'remark', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class WarehouseReceiptSerializer(serializers.ModelSerializer):
    items = WarehouseReceiptItemSerializer(many=True, read_only=True)
    warehouse_name = serializers.CharField(source='warehouse.name', read_only=True)
    location_code = serializers.CharField(source='location.code', read_only=True)
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    purchase_order_no = serializers.CharField(source='purchase_order.order_no', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    received_by_name = serializers.CharField(source='received_by.username', read_only=True)
    
    class Meta:
        model = WarehouseReceipt
        fields = ['id', 'receipt_no', 'receipt_type', 'subject', 'warehouse',
                  'warehouse_name', 'location', 'location_code', 'supplier', 'supplier_name',
                  'purchase_order', 'purchase_order_no', 'production_order', 'delivery_no',
                  'delivery_date', 'total_quantity', 'total_amount', 'inspection_status',
                  'status', 'description', 'created_by', 'created_by_name', 'received_by',
                  'received_by_name', 'received_at', 'is_deleted', 'items', 'created_at', 'updated_at']
        read_only_fields = ['id', 'receipt_no', 'total_quantity', 'total_amount',
                           'created_at', 'updated_at']


class ReceiptInspectionSerializer(serializers.ModelSerializer):
    receipt_no = serializers.CharField(source='receipt.receipt_no', read_only=True)
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_code = serializers.CharField(source='product.code', read_only=True)
    inspector_name = serializers.CharField(source='inspector.username', read_only=True)
    
    class Meta:
        model = ReceiptInspection
        fields = ['id', 'inspection_no', 'receipt', 'receipt_no', 'receipt_item',
                  'product', 'product_code', 'product_name', 'inspection_type', 'inspection_date',
                  'total_qty', 'sample_qty', 'passed_qty', 'rejected_qty', 'result',
                  'inspector', 'inspector_name', 'description', 'defects', 'is_deleted',
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'inspection_no', 'created_at', 'updated_at']


class SalesOrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_code = serializers.CharField(source='product.code', read_only=True)
    warehouse_name = serializers.CharField(source='warehouse.name', read_only=True)
    
    class Meta:
        model = SalesOrderItem
        fields = ['id', 'order', 'line_no', 'product', 'product_code', 'product_name',
                  'description', 'quantity', 'unit', 'unit_price', 'discount_rate',
                  'amount', 'shipped_qty', 'returned_qty', 'delivery_date', 'warehouse',
                  'warehouse_name', 'remark', 'created_at', 'updated_at']
        read_only_fields = ['id', 'shipped_qty', 'returned_qty', 'created_at', 'updated_at']


class SalesOrderSerializer(serializers.ModelSerializer):
    items = SalesOrderItemSerializer(many=True, read_only=True)
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    warehouse_name = serializers.CharField(source='warehouse.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.username', read_only=True)
    
    class Meta:
        model = SalesOrder
        fields = ['id', 'order_no', 'subject', 'customer', 'customer_name', 'customer_contact',
                  'customer_phone', 'order_date', 'delivery_date', 'actual_delivery_date',
                  'warehouse', 'warehouse_name', 'delivery_address', 'delivery_contact',
                  'delivery_phone', 'payment_terms', 'delivery_terms', 'shipping_method',
                  'carrier', 'tracking_no', 'currency', 'exchange_rate', 'subtotal',
                  'tax_rate', 'tax_amount', 'freight', 'discount', 'total_amount',
                  'shipped_qty', 'returned_qty', 'invoiced_amount', 'received_amount',
                  'status', 'description', 'created_by', 'created_by_name', 'approved_by',
                  'approved_by_name', 'approved_at', 'is_deleted', 'items', 'created_at', 'updated_at']
        read_only_fields = ['id', 'order_no', 'shipped_qty', 'returned_qty',
                           'invoiced_amount', 'received_amount', 'created_at', 'updated_at']


class DeliveryNoteItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_code = serializers.CharField(source='product.code', read_only=True)
    warehouse_name = serializers.CharField(source='warehouse.name', read_only=True)
    location_code = serializers.CharField(source='location.code', read_only=True)
    batch_no = serializers.CharField(source='batch.batch_no', read_only=True)
    
    class Meta:
        model = DeliveryNoteItem
        fields = ['id', 'delivery_note', 'sales_order_item', 'line_no', 'product',
                  'product_code', 'product_name', 'description', 'quantity', 'picked_quantity',
                  'shipped_quantity', 'unit', 'unit_price', 'amount', 'warehouse',
                  'warehouse_name', 'location', 'location_code', 'batch', 'batch_no',
                  'remark', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class DeliveryNoteSerializer(serializers.ModelSerializer):
    items = DeliveryNoteItemSerializer(many=True, read_only=True)
    sales_order_no = serializers.CharField(source='sales_order.order_no', read_only=True)
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    warehouse_name = serializers.CharField(source='warehouse.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    shipper_name = serializers.CharField(source='shipper.username', read_only=True)
    
    class Meta:
        model = DeliveryNote
        fields = ['id', 'delivery_no', 'delivery_type', 'subject', 'sales_order',
                  'sales_order_no', 'customer', 'customer_name', 'warehouse', 'warehouse_name',
                  'delivery_date', 'actual_delivery_date', 'delivery_address', 'delivery_contact',
                  'delivery_phone', 'shipping_method', 'carrier', 'tracking_no', 'total_quantity',
                  'total_amount', 'status', 'description', 'created_by', 'created_by_name',
                  'shipper', 'shipper_name', 'shipped_at', 'receiver_name', 'received_at',
                  'is_deleted', 'items', 'created_at', 'updated_at']
        read_only_fields = ['id', 'delivery_no', 'total_quantity', 'total_amount',
                           'created_at', 'updated_at']


class SalesInvoiceItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_code = serializers.CharField(source='product.code', read_only=True)
    
    class Meta:
        model = SalesInvoiceItem
        fields = ['id', 'invoice', 'sales_order_item', 'delivery_item', 'line_no',
                  'product', 'product_code', 'product_name', 'description', 'quantity',
                  'unit', 'unit_price', 'discount_rate', 'amount', 'tax_amount',
                  'remark', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class SalesInvoiceSerializer(serializers.ModelSerializer):
    items = SalesInvoiceItemSerializer(many=True, read_only=True)
    sales_order_no = serializers.CharField(source='sales_order.order_no', read_only=True)
    delivery_note_no = serializers.CharField(source='delivery_note.delivery_no', read_only=True)
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    period_name = serializers.CharField(source='period.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.username', read_only=True)
    
    class Meta:
        model = SalesInvoice
        fields = ['id', 'invoice_no', 'invoice_code', 'invoice_type', 'sales_order',
                  'sales_order_no', 'delivery_note', 'delivery_note_no', 'customer',
                  'customer_name', 'invoice_date', 'period', 'period_name', 'customer_name',
                  'customer_tax_no', 'customer_address', 'customer_phone', 'customer_bank',
                  'customer_bank_account', 'subtotal', 'tax_rate', 'tax_amount', 'total_amount',
                  'status', 'description', 'created_by', 'created_by_name', 'approved_by',
                  'approved_by_name', 'approved_at', 'is_deleted', 'items', 'created_at', 'updated_at']
        read_only_fields = ['id', 'invoice_no', 'subtotal', 'tax_amount', 'total_amount',
                           'created_at', 'updated_at']


class SalesReturnItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_code = serializers.CharField(source='product.code', read_only=True)
    warehouse_name = serializers.CharField(source='warehouse.name', read_only=True)
    location_code = serializers.CharField(source='location.code', read_only=True)
    batch_no = serializers.CharField(source='batch.batch_no', read_only=True)
    
    class Meta:
        model = SalesReturnItem
        fields = ['id', 'return_order', 'sales_order_item', 'delivery_item', 'line_no',
                  'product', 'product_code', 'product_name', 'description', 'quantity',
                  'received_quantity', 'unit', 'unit_price', 'amount', 'warehouse',
                  'warehouse_name', 'location', 'location_code', 'batch', 'batch_no',
                  'return_reason', 'inspection_result', 'remark', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class SalesReturnSerializer(serializers.ModelSerializer):
    items = SalesReturnItemSerializer(many=True, read_only=True)
    sales_order_no = serializers.CharField(source='sales_order.order_no', read_only=True)
    delivery_note_no = serializers.CharField(source='delivery_note.delivery_no', read_only=True)
    sales_invoice_no = serializers.CharField(source='sales_invoice.invoice_no', read_only=True)
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    warehouse_name = serializers.CharField(source='warehouse.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.username', read_only=True)
    
    class Meta:
        model = SalesReturn
        fields = ['id', 'return_no', 'return_type', 'subject', 'sales_order', 'sales_order_no',
                  'delivery_note', 'delivery_note_no', 'sales_invoice', 'sales_invoice_no',
                  'customer', 'customer_name', 'return_date', 'received_date', 'warehouse',
                  'warehouse_name', 'total_quantity', 'total_amount', 'refund_amount',
                  'reason', 'status', 'description', 'created_by', 'created_by_name',
                  'approved_by', 'approved_by_name', 'approved_at', 'is_deleted',
                  'items', 'created_at', 'updated_at']
        read_only_fields = ['id', 'return_no', 'total_quantity', 'total_amount',
                           'refund_amount', 'created_at', 'updated_at']