from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q, Sum
from django.db import transaction
from django.utils import timezone
from datetime import datetime, timedelta
from decimal import Decimal
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import (
    Supplier, ProductCategory, Product, SupplierEvaluation,
    PurchaseRequisition, PurchaseRequisitionItem, PurchaseOrder, PurchaseOrderItem,
    Warehouse, WarehouseLocation, InventoryBatch, InventorySerial, Inventory,
    InventoryAlert, InventoryTransaction, WarehouseReceipt, WarehouseReceiptItem,
    ReceiptInspection, SalesOrder, SalesOrderItem, DeliveryNote, DeliveryNoteItem,
    SalesInvoice, SalesInvoiceItem, SalesReturn, SalesReturnItem
)
from .serializers import (
    SupplierSerializer, SupplierSimpleSerializer,
    ProductCategorySerializer, ProductCategorySimpleSerializer,
    ProductSerializer, ProductSimpleSerializer,
    SupplierEvaluationSerializer,
    PurchaseRequisitionSerializer, PurchaseRequisitionItemSerializer,
    PurchaseOrderSerializer, PurchaseOrderItemSerializer,
    WarehouseSerializer, WarehouseSimpleSerializer,
    WarehouseLocationSerializer,
    InventoryBatchSerializer, InventorySerialSerializer,
    InventorySerializer, InventoryAlertSerializer, InventoryTransactionSerializer,
    WarehouseReceiptSerializer, WarehouseReceiptItemSerializer,
    ReceiptInspectionSerializer,
    SalesOrderSerializer, SalesOrderItemSerializer,
    DeliveryNoteSerializer, DeliveryNoteItemSerializer,
    SalesInvoiceSerializer, SalesInvoiceItemSerializer,
    SalesReturnSerializer, SalesReturnItemSerializer
)


class SupplierViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.filter(is_deleted=False).order_by('code')
    serializer_class = SupplierSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['supplier_type', 'status', 'rating', 'country', 'province', 'city']
    search_fields = ['code', 'name', 'short_name', 'contact_person', 'phone', 'mobile', 'email']
    ordering_fields = ['code', 'name', 'rating', 'credit_limit', 'created_at']
    
    def get_serializer_class(self):
        if self.action == 'list' and self.request.query_params.get('simple', False):
            return SupplierSimpleSerializer
        return SupplierSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        show_deleted = self.request.query_params.get('show_deleted', False)
        if not show_deleted:
            queryset = queryset.filter(is_deleted=False)
        return queryset
    
    @action(detail=True, methods=['post'], url_path='activate')
    def activate(self, request, pk=None):
        supplier = self.get_object()
        if supplier.status == 'active':
            return Response({'error': '该供应商已启用'}, status=status.HTTP_400_BAD_REQUEST)
        supplier.status = 'active'
        supplier.save()
        return Response({'message': '供应商启用成功'})
    
    @action(detail=True, methods=['post'], url_path='deactivate')
    def deactivate(self, request, pk=None):
        supplier = self.get_object()
        if supplier.status == 'inactive':
            return Response({'error': '该供应商已停用'}, status=status.HTTP_400_BAD_REQUEST)
        supplier.status = 'inactive'
        supplier.save()
        return Response({'message': '供应商停用成功'})
    
    @action(detail=True, methods=['post'], url_path='delete')
    def soft_delete(self, request, pk=None):
        supplier = self.get_object()
        if supplier.is_deleted:
            return Response({'error': '该供应商已删除'}, status=status.HTTP_400_BAD_REQUEST)
        supplier.is_deleted = True
        supplier.status = 'inactive'
        supplier.save()
        return Response({'message': '供应商删除成功'})
    
    @action(detail=False, methods=['get'], url_path='active')
    def get_active_suppliers(self, request):
        suppliers = Supplier.objects.filter(status='active', is_deleted=False).order_by('name')
        serializer = SupplierSimpleSerializer(suppliers, many=True)
        return Response(serializer.data)


class ProductCategoryViewSet(viewsets.ModelViewSet):
    queryset = ProductCategory.objects.filter(is_active=True).order_by('code')
    serializer_class = ProductCategorySerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['parent', 'is_active']
    search_fields = ['code', 'name', 'description']
    ordering_fields = ['code', 'name', 'sort', 'created_at']
    
    def get_serializer_class(self):
        if self.action == 'list' and self.request.query_params.get('simple', False):
            return ProductCategorySimpleSerializer
        return ProductCategorySerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        show_inactive = self.request.query_params.get('show_inactive', False)
        if not show_inactive:
            queryset = queryset.filter(is_active=True)
        return queryset
    
    @action(detail=False, methods=['get'], url_path='tree')
    def get_category_tree(self, request):
        root_categories = ProductCategory.objects.filter(parent=None, is_active=True).order_by('code')
        serializer = ProductCategorySerializer(root_categories, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], url_path='list')
    def get_category_list(self, request):
        categories = ProductCategory.objects.filter(is_active=True).order_by('code')
        serializer = ProductCategorySimpleSerializer(categories, many=True)
        return Response(serializer.data)


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.filter(is_deleted=False).order_by('code')
    serializer_class = ProductSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['category', 'product_type', 'unit', 'status',
                        'is_batch_managed', 'is_serial_managed', 'is_expiry_managed',
                        'default_warehouse', 'default_supplier']
    search_fields = ['code', 'name', 'short_name', 'specification', 'brand', 'origin']
    ordering_fields = ['code', 'name', 'purchase_price', 'sales_price', 'safety_stock', 'created_at']
    
    def get_serializer_class(self):
        if self.action == 'list' and self.request.query_params.get('simple', False):
            return ProductSimpleSerializer
        return ProductSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        show_deleted = self.request.query_params.get('show_deleted', False)
        if not show_deleted:
            queryset = queryset.filter(is_deleted=False)
        return queryset
    
    @action(detail=True, methods=['post'], url_path='activate')
    def activate(self, request, pk=None):
        product = self.get_object()
        if product.status == 'active':
            return Response({'error': '该产品已启用'}, status=status.HTTP_400_BAD_REQUEST)
        product.status = 'active'
        product.save()
        return Response({'message': '产品启用成功'})
    
    @action(detail=True, methods=['post'], url_path='deactivate')
    def deactivate(self, request, pk=None):
        product = self.get_object()
        if product.status == 'inactive':
            return Response({'error': '该产品已停用'}, status=status.HTTP_400_BAD_REQUEST)
        product.status = 'inactive'
        product.save()
        return Response({'message': '产品停用成功'})
    
    @action(detail=True, methods=['post'], url_path='delete')
    def soft_delete(self, request, pk=None):
        product = self.get_object()
        if product.is_deleted:
            return Response({'error': '该产品已删除'}, status=status.HTTP_400_BAD_REQUEST)
        product.is_deleted = True
        product.status = 'inactive'
        product.save()
        return Response({'message': '产品删除成功'})
    
    @action(detail=False, methods=['get'], url_path='active')
    def get_active_products(self, request):
        products = Product.objects.filter(status='active', is_deleted=False).order_by('name')
        serializer = ProductSimpleSerializer(products, many=True)
        return Response(serializer.data)


class SupplierEvaluationViewSet(viewsets.ModelViewSet):
    queryset = SupplierEvaluation.objects.filter(is_deleted=False).order_by('-evaluation_date')
    serializer_class = SupplierEvaluationSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['supplier', 'evaluation_type', 'result', 'evaluator']
    search_fields = ['evaluation_no', 'description']
    ordering_fields = ['evaluation_date', 'total_score', 'result', 'created_at']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        show_deleted = self.request.query_params.get('show_deleted', False)
        if not show_deleted:
            queryset = queryset.filter(is_deleted=False)
        return queryset
    
    @transaction.atomic
    def perform_create(self, serializer):
        evaluation = serializer.save(evaluator=self.request.user)
        supplier = evaluation.supplier
        evaluations = SupplierEvaluation.objects.filter(
            supplier=supplier, 
            is_deleted=False,
            result='excellent'
        ).order_by('-evaluation_date')[:5]
        
        if evaluations.exists():
            avg_quality = evaluations.aggregate(avg=Sum('quality_score') * Sum('quality_weight'))['avg'] / 100 or 0
            avg_delivery = evaluations.aggregate(avg=Sum('delivery_score') * Sum('delivery_weight'))['avg'] / 100 or 0
            avg_total = evaluations.aggregate(avg=Sum('total_score'))['avg'] / evaluations.count()
            
            supplier.quality_rating = Decimal(str(round(avg_quality, 2)))
            supplier.delivery_rating = Decimal(str(round(avg_delivery, 2)))
            if avg_total >= 90:
                supplier.rating = 'excellent'
            elif avg_total >= 80:
                supplier.rating = 'good'
            elif avg_total >= 70:
                supplier.rating = 'average'
            else:
                supplier.rating = 'poor'
            supplier.save()
    
    @action(detail=True, methods=['post'], url_path='delete')
    def soft_delete(self, request, pk=None):
        evaluation = self.get_object()
        if evaluation.is_deleted:
            return Response({'error': '该评估已删除'}, status=status.HTTP_400_BAD_REQUEST)
        evaluation.is_deleted = True
        evaluation.save()
        return Response({'message': '评估删除成功'})


class PurchaseRequisitionViewSet(viewsets.ModelViewSet):
    queryset = PurchaseRequisition.objects.filter(is_deleted=False).order_by('-created_at')
    serializer_class = PurchaseRequisitionSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['department', 'requester', 'urgent_level', 'status', 'approved_by']
    search_fields = ['requisition_no', 'subject', 'description']
    ordering_fields = ['requisition_no', 'required_date', 'total_amount', 'created_at']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        show_deleted = self.request.query_params.get('show_deleted', False)
        if not show_deleted:
            queryset = queryset.filter(is_deleted=False)
        return queryset
    
    @action(detail=True, methods=['post'], url_path='submit')
    def submit(self, request, pk=None):
        requisition = self.get_object()
        if requisition.status != 'draft':
            return Response({'error': '只有草稿状态的采购申请可以提交'}, status=status.HTTP_400_BAD_REQUEST)
        requisition.status = 'submitted'
        requisition.save()
        return Response({'message': '采购申请提交成功'})
    
    @action(detail=True, methods=['post'], url_path='approve')
    def approve(self, request, pk=None):
        requisition = self.get_object()
        if requisition.status != 'submitted':
            return Response({'error': '只有已提交状态的采购申请可以审核'}, status=status.HTTP_400_BAD_REQUEST)
        requisition.status = 'approved'
        requisition.approved_by = request.user
        requisition.approved_at = timezone.now()
        requisition.save()
        return Response({'message': '采购申请审核通过'})
    
    @action(detail=True, methods=['post'], url_path='reject')
    def reject(self, request, pk=None):
        requisition = self.get_object()
        if requisition.status != 'submitted':
            return Response({'error': '只有已提交状态的采购申请可以驳回'}, status=status.HTTP_400_BAD_REQUEST)
        approval_comment = request.data.get('approval_comment', '')
        requisition.status = 'rejected'
        requisition.approved_by = request.user
        requisition.approved_at = timezone.now()
        requisition.approval_comment = approval_comment
        requisition.save()
        return Response({'message': '采购申请已驳回'})
    
    @action(detail=True, methods=['post'], url_path='cancel')
    def cancel(self, request, pk=None):
        requisition = self.get_object()
        if requisition.status not in ['draft', 'submitted']:
            return Response({'error': '该状态的采购申请无法取消'}, status=status.HTTP_400_BAD_REQUEST)
        requisition.status = 'cancelled'
        requisition.save()
        return Response({'message': '采购申请已取消'})
    
    @action(detail=True, methods=['post'], url_path='delete')
    def soft_delete(self, request, pk=None):
        requisition = self.get_object()
        if requisition.is_deleted:
            return Response({'error': '该采购申请已删除'}, status=status.HTTP_400_BAD_REQUEST)
        requisition.is_deleted = True
        requisition.save()
        return Response({'message': '采购申请删除成功'})


class PurchaseOrderViewSet(viewsets.ModelViewSet):
    queryset = PurchaseOrder.objects.filter(is_deleted=False).order_by('-created_at')
    serializer_class = PurchaseOrderSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['supplier', 'warehouse', 'requisition', 'status',
                        'created_by', 'approved_by', 'payment_terms', 'shipping_method']
    search_fields = ['order_no', 'subject', 'supplier_contact', 'supplier_phone']
    ordering_fields = ['order_no', 'order_date', 'delivery_date', 'total_amount', 'created_at']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        show_deleted = self.request.query_params.get('show_deleted', False)
        if not show_deleted:
            queryset = queryset.filter(is_deleted=False)
        return queryset
    
    @action(detail=True, methods=['post'], url_path='submit')
    def submit(self, request, pk=None):
        order = self.get_object()
        if order.status != 'draft':
            return Response({'error': '只有草稿状态的采购订单可以提交'}, status=status.HTTP_400_BAD_REQUEST)
        order.status = 'submitted'
        order.save()
        return Response({'message': '采购订单提交成功'})
    
    @action(detail=True, methods=['post'], url_path='approve')
    def approve(self, request, pk=None):
        order = self.get_object()
        if order.status != 'submitted':
            return Response({'error': '只有已提交状态的采购订单可以审核'}, status=status.HTTP_400_BAD_REQUEST)
        order.status = 'approved'
        order.approved_by = request.user
        order.approved_at = timezone.now()
        order.save()
        return Response({'message': '采购订单审核通过'})
    
    @action(detail=True, methods=['post'], url_path='reject')
    def reject(self, request, pk=None):
        order = self.get_object()
        if order.status != 'submitted':
            return Response({'error': '只有已提交状态的采购订单可以驳回'}, status=status.HTTP_400_BAD_REQUEST)
        order.status = 'rejected'
        order.approved_by = request.user
        order.approved_at = timezone.now()
        order.save()
        return Response({'message': '采购订单已驳回'})
    
    @action(detail=True, methods=['post'], url_path='confirm')
    def confirm(self, request, pk=None):
        order = self.get_object()
        if order.status != 'approved':
            return Response({'error': '只有已审核状态的采购订单可以确认'}, status=status.HTTP_400_BAD_REQUEST)
        order.status = 'confirmed'
        order.save()
        return Response({'message': '采购订单已确认'})
    
    @action(detail=True, methods=['post'], url_path='cancel')
    def cancel(self, request, pk=None):
        order = self.get_object()
        if order.status not in ['draft', 'submitted', 'approved', 'confirmed']:
            return Response({'error': '该状态的采购订单无法取消'}, status=status.HTTP_400_BAD_REQUEST)
        order.status = 'cancelled'
        order.save()
        return Response({'message': '采购订单已取消'})
    
    @action(detail=True, methods=['post'], url_path='close')
    def close(self, request, pk=None):
        order = self.get_object()
        if order.status not in ['partial_received', 'received']:
            return Response({'error': '该状态的采购订单无法关闭'}, status=status.HTTP_400_BAD_REQUEST)
        order.status = 'closed'
        order.save()
        return Response({'message': '采购订单已关闭'})
    
    @action(detail=True, methods=['post'], url_path='delete')
    def soft_delete(self, request, pk=None):
        order = self.get_object()
        if order.is_deleted:
            return Response({'error': '该采购订单已删除'}, status=status.HTTP_400_BAD_REQUEST)
        order.is_deleted = True
        order.save()
        return Response({'message': '采购订单删除成功'})


class WarehouseViewSet(viewsets.ModelViewSet):
    queryset = Warehouse.objects.filter(is_deleted=False).order_by('code')
    serializer_class = WarehouseSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['warehouse_type', 'country', 'province', 'city', 'manager', 'is_active']
    search_fields = ['code', 'name', 'contact_person', 'phone']
    ordering_fields = ['code', 'name', 'created_at']
    
    def get_serializer_class(self):
        if self.action == 'list' and self.request.query_params.get('simple', False):
            return WarehouseSimpleSerializer
        return WarehouseSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        show_deleted = self.request.query_params.get('show_deleted', False)
        if not show_deleted:
            queryset = queryset.filter(is_deleted=False)
        show_inactive = self.request.query_params.get('show_inactive', False)
        if not show_inactive:
            queryset = queryset.filter(is_active=True)
        return queryset
    
    @action(detail=True, methods=['post'], url_path='activate')
    def activate(self, request, pk=None):
        warehouse = self.get_object()
        if warehouse.is_active:
            return Response({'error': '该仓库已启用'}, status=status.HTTP_400_BAD_REQUEST)
        warehouse.is_active = True
        warehouse.save()
        return Response({'message': '仓库启用成功'})
    
    @action(detail=True, methods=['post'], url_path='deactivate')
    def deactivate(self, request, pk=None):
        warehouse = self.get_object()
        if not warehouse.is_active:
            return Response({'error': '该仓库已停用'}, status=status.HTTP_400_BAD_REQUEST)
        warehouse.is_active = False
        warehouse.save()
        return Response({'message': '仓库停用成功'})
    
    @action(detail=True, methods=['post'], url_path='delete')
    def soft_delete(self, request, pk=None):
        warehouse = self.get_object()
        if warehouse.is_deleted:
            return Response({'error': '该仓库已删除'}, status=status.HTTP_400_BAD_REQUEST)
        warehouse.is_deleted = True
        warehouse.is_active = False
        warehouse.save()
        return Response({'message': '仓库删除成功'})
    
    @action(detail=False, methods=['get'], url_path='active')
    def get_active_warehouses(self, request):
        warehouses = Warehouse.objects.filter(is_active=True, is_deleted=False).order_by('name')
        serializer = WarehouseSimpleSerializer(warehouses, many=True)
        return Response(serializer.data)


class WarehouseLocationViewSet(viewsets.ModelViewSet):
    queryset = WarehouseLocation.objects.filter(is_deleted=False).order_by('warehouse', 'code')
    serializer_class = WarehouseLocationSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['warehouse', 'location_type', 'is_active', 'is_locked']
    search_fields = ['code', 'name', 'aisle', 'rack', 'layer', 'position']
    ordering_fields = ['code', 'name', 'max_capacity', 'created_at']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        show_deleted = self.request.query_params.get('show_deleted', False)
        if not show_deleted:
            queryset = queryset.filter(is_deleted=False)
        show_inactive = self.request.query_params.get('show_inactive', False)
        if not show_inactive:
            queryset = queryset.filter(is_active=True)
        return queryset
    
    @action(detail=True, methods=['post'], url_path='activate')
    def activate(self, request, pk=None):
        location = self.get_object()
        if location.is_active:
            return Response({'error': '该库位已启用'}, status=status.HTTP_400_BAD_REQUEST)
        location.is_active = True
        location.is_locked = False
        location.save()
        return Response({'message': '库位启用成功'})
    
    @action(detail=True, methods=['post'], url_path='deactivate')
    def deactivate(self, request, pk=None):
        location = self.get_object()
        if not location.is_active:
            return Response({'error': '该库位已停用'}, status=status.HTTP_400_BAD_REQUEST)
        location.is_active = False
        location.save()
        return Response({'message': '库位停用成功'})
    
    @action(detail=True, methods=['post'], url_path='lock')
    def lock(self, request, pk=None):
        location = self.get_object()
        if location.is_locked:
            return Response({'error': '该库位已锁定'}, status=status.HTTP_400_BAD_REQUEST)
        location.is_locked = True
        location.save()
        return Response({'message': '库位已锁定'})
    
    @action(detail=True, methods=['post'], url_path='unlock')
    def unlock(self, request, pk=None):
        location = self.get_object()
        if not location.is_locked:
            return Response({'error': '该库位未锁定'}, status=status.HTTP_400_BAD_REQUEST)
        location.is_locked = False
        location.save()
        return Response({'message': '库位已解锁'})


class InventoryBatchViewSet(viewsets.ModelViewSet):
    queryset = InventoryBatch.objects.filter(is_active=True).order_by('-created_at')
    serializer_class = InventoryBatchSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['product', 'supplier', 'purchase_order', 'is_active']
    search_fields = ['batch_no']
    ordering_fields = ['batch_no', 'manufacture_date', 'expiry_date', 'created_at']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        show_inactive = self.request.query_params.get('show_inactive', False)
        if not show_inactive:
            queryset = queryset.filter(is_active=True)
        return queryset


class InventorySerialViewSet(viewsets.ModelViewSet):
    queryset = InventorySerial.objects.filter(is_active=True).order_by('-created_at')
    serializer_class = InventorySerialSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['product', 'batch', 'warehouse', 'location',
                        'supplier', 'customer', 'purchase_order', 'sales_order',
                        'status', 'is_active']
    search_fields = ['serial_no']
    ordering_fields = ['serial_no', 'manufacture_date', 'expiry_date', 'created_at']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        show_inactive = self.request.query_params.get('show_inactive', False)
        if not show_inactive:
            queryset = queryset.filter(is_active=True)
        return queryset


class InventoryViewSet(viewsets.ModelViewSet):
    queryset = Inventory.objects.filter(is_active=True).order_by('warehouse', 'product')
    serializer_class = InventorySerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['product', 'warehouse', 'location', 'batch', 'is_active']
    search_fields = ['product__code', 'product__name', 'product__specification']
    ordering_fields = ['quantity', 'available_quantity', 'unit_cost', 'last_receipt_date']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        show_inactive = self.request.query_params.get('show_inactive', False)
        if not show_inactive:
            queryset = queryset.filter(is_active=True)
        return queryset
    
    @action(detail=False, methods=['get'], url_path='low-stock')
    def get_low_stock(self, request):
        from django.db.models import F, Q
        low_stock = Inventory.objects.filter(
            Q(quantity__lte=F('product__safety_stock')) | 
            Q(available_quantity__lte=F('product__safety_stock')),
            is_active=True
        ).order_by('warehouse', 'product')
        serializer = self.get_serializer(low_stock, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], url_path='expiring-soon')
    def get_expiring_soon(self, request):
        days = int(request.query_params.get('days', 30))
        today = timezone.now().date()
        expiry_date = today + timedelta(days=days)
        
        expiring = Inventory.objects.filter(
            batch__isnull=False,
            batch__expiry_date__lte=expiry_date,
            batch__expiry_date__gte=today,
            quantity__gt=0,
            is_active=True
        ).order_by('batch__expiry_date')
        serializer = self.get_serializer(expiring, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], url_path='by-product')
    def get_inventory_by_product(self, request):
        product_id = request.query_params.get('product')
        if not product_id:
            return Response({'error': '请提供产品ID'}, status=status.HTTP_400_BAD_REQUEST)
        
        inventory = Inventory.objects.filter(
            product_id=product_id,
            is_active=True
        ).order_by('warehouse', 'location')
        serializer = self.get_serializer(inventory, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], url_path='by-warehouse')
    def get_inventory_by_warehouse(self, request):
        warehouse_id = request.query_params.get('warehouse')
        if not warehouse_id:
            return Response({'error': '请提供仓库ID'}, status=status.HTTP_400_BAD_REQUEST)
        
        inventory = Inventory.objects.filter(
            warehouse_id=warehouse_id,
            is_active=True
        ).order_by('product', 'location')
        serializer = self.get_serializer(inventory, many=True)
        return Response(serializer.data)


class InventoryAlertViewSet(viewsets.ModelViewSet):
    queryset = InventoryAlert.objects.order_by('-created_at')
    serializer_class = InventoryAlertSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['alert_type', 'product', 'warehouse', 'location', 'batch',
                        'status', 'priority', 'assigned_to']
    search_fields = ['alert_no', 'description', 'resolution_notes']
    ordering_fields = ['priority', 'created_at', 'resolved_at']
    
    @action(detail=True, methods=['post'], url_path='resolve')
    def resolve(self, request, pk=None):
        alert = self.get_object()
        if alert.status == 'resolved':
            return Response({'error': '该预警已处理'}, status=status.HTTP_400_BAD_REQUEST)
        resolution_notes = request.data.get('resolution_notes', '')
        alert.status = 'resolved'
        alert.resolution_notes = resolution_notes
        alert.resolved_at = timezone.now()
        alert.save()
        return Response({'message': '预警已处理'})
    
    @action(detail=True, methods=['post'], url_path='ignore')
    def ignore(self, request, pk=None):
        alert = self.get_object()
        if alert.status != 'active':
            return Response({'error': '只有活动状态的预警可以忽略'}, status=status.HTTP_400_BAD_REQUEST)
        alert.status = 'ignored'
        alert.save()
        return Response({'message': '预警已忽略'})
    
    @action(detail=False, methods=['get'], url_path='active')
    def get_active_alerts(self, request):
        alerts = InventoryAlert.objects.filter(status='active').order_by('priority', '-created_at')
        serializer = self.get_serializer(alerts, many=True)
        return Response(serializer.data)


class InventoryTransactionViewSet(viewsets.ModelViewSet):
    queryset = InventoryTransaction.objects.order_by('-created_at')
    serializer_class = InventoryTransactionSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['transaction_type', 'direction', 'product', 'warehouse',
                        'location', 'batch', 'serial', 'created_by']
    search_fields = ['transaction_no', 'reference_no', 'description']
    ordering_fields = ['transaction_date', 'created_at']
    
    @action(detail=False, methods=['get'], url_path='by-product')
    def get_transactions_by_product(self, request):
        product_id = request.query_params.get('product')
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        
        if not product_id:
            return Response({'error': '请提供产品ID'}, status=status.HTTP_400_BAD_REQUEST)
        
        transactions = InventoryTransaction.objects.filter(product_id=product_id)
        
        if start_date:
            transactions = transactions.filter(transaction_date__gte=start_date)
        if end_date:
            transactions = transactions.filter(transaction_date__lte=end_date)
        
        transactions = transactions.order_by('-transaction_date')
        serializer = self.get_serializer(transactions, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], url_path='by-warehouse')
    def get_transactions_by_warehouse(self, request):
        warehouse_id = request.query_params.get('warehouse')
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        
        if not warehouse_id:
            return Response({'error': '请提供仓库ID'}, status=status.HTTP_400_BAD_REQUEST)
        
        transactions = InventoryTransaction.objects.filter(warehouse_id=warehouse_id)
        
        if start_date:
            transactions = transactions.filter(transaction_date__gte=start_date)
        if end_date:
            transactions = transactions.filter(transaction_date__lte=end_date)
        
        transactions = transactions.order_by('-transaction_date')
        serializer = self.get_serializer(transactions, many=True)
        return Response(serializer.data)


class WarehouseReceiptViewSet(viewsets.ModelViewSet):
    queryset = WarehouseReceipt.objects.filter(is_deleted=False).order_by('-created_at')
    serializer_class = WarehouseReceiptSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['receipt_type', 'warehouse', 'location', 'supplier',
                        'purchase_order', 'production_order', 'inspection_status',
                        'status', 'created_by', 'received_by']
    search_fields = ['receipt_no', 'subject', 'delivery_no']
    ordering_fields = ['receipt_no', 'delivery_date', 'received_at', 'created_at']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        show_deleted = self.request.query_params.get('show_deleted', False)
        if not show_deleted:
            queryset = queryset.filter(is_deleted=False)
        return queryset
    
    @action(detail=True, methods=['post'], url_path='submit')
    def submit(self, request, pk=None):
        receipt = self.get_object()
        if receipt.status != 'draft':
            return Response({'error': '只有草稿状态的入库单可以提交'}, status=status.HTTP_400_BAD_REQUEST)
        receipt.status = 'pending'
        receipt.save()
        return Response({'message': '入库单提交成功'})
    
    @action(detail=True, methods=['post'], url_path='receive')
    def receive(self, request, pk=None):
        receipt = self.get_object()
        if receipt.status != 'pending':
            return Response({'error': '只有待收货状态的入库单可以收货'}, status=status.HTTP_400_BAD_REQUEST)
        
        with transaction.atomic():
            receipt.status = 'received'
            receipt.received_by = request.user
            receipt.received_at = timezone.now()
            receipt.save()
            
            for item in receipt.items.all():
                if item.received_quantity > 0:
                    inventory, created = Inventory.objects.get_or_create(
                        product=item.product,
                        warehouse=item.warehouse or receipt.warehouse,
                        location=item.location or receipt.location,
                        batch=item.batch,
                        defaults={
                            'quantity': 0,
                            'reserved_quantity': 0,
                            'unit': item.unit,
                            'unit_cost': item.unit_price,
                        }
                    )
                    old_qty = inventory.quantity
                    inventory.quantity += item.received_quantity
                    inventory.last_receipt_date = timezone.now().date()
                    inventory.save()
                    
                    InventoryTransaction.objects.create(
                        transaction_type='purchase_receipt',
                        direction='in',
                        product=item.product,
                        warehouse=item.warehouse or receipt.warehouse,
                        location=item.location or receipt.location,
                        batch=item.batch,
                        quantity=item.received_quantity,
                        unit=item.unit,
                        unit_cost=item.unit_price,
                        amount=item.unit_price * item.received_quantity,
                        reference_no=receipt.receipt_no,
                        reference_type='warehouse_receipt',
                        before_qty=old_qty,
                        after_qty=inventory.quantity,
                        description=f'采购入库: {receipt.receipt_no}',
                        created_by=request.user
                    )
        
        return Response({'message': '入库单收货成功'})
    
    @action(detail=True, methods=['post'], url_path='inspect')
    def inspect(self, request, pk=None):
        receipt = self.get_object()
        if receipt.status != 'received':
            return Response({'error': '只有已收货状态的入库单可以质检'}, status=status.HTTP_400_BAD_REQUEST)
        
        receipt.inspection_status = 'completed'
        receipt.status = 'completed'
        receipt.save()
        return Response({'message': '入库质检完成'})
    
    @action(detail=True, methods=['post'], url_path='cancel')
    def cancel(self, request, pk=None):
        receipt = self.get_object()
        if receipt.status not in ['draft', 'pending']:
            return Response({'error': '该状态的入库单无法取消'}, status=status.HTTP_400_BAD_REQUEST)
        receipt.status = 'cancelled'
        receipt.save()
        return Response({'message': '入库单已取消'})
    
    @action(detail=True, methods=['post'], url_path='delete')
    def soft_delete(self, request, pk=None):
        receipt = self.get_object()
        if receipt.is_deleted:
            return Response({'error': '该入库单已删除'}, status=status.HTTP_400_BAD_REQUEST)
        receipt.is_deleted = True
        receipt.save()
        return Response({'message': '入库单删除成功'})


class ReceiptInspectionViewSet(viewsets.ModelViewSet):
    queryset = ReceiptInspection.objects.filter(is_deleted=False).order_by('-inspection_date')
    serializer_class = ReceiptInspectionSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['receipt', 'receipt_item', 'product', 'inspection_type',
                        'result', 'inspector']
    search_fields = ['inspection_no', 'description', 'defects']
    ordering_fields = ['inspection_date', 'created_at']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        show_deleted = self.request.query_params.get('show_deleted', False)
        if not show_deleted:
            queryset = queryset.filter(is_deleted=False)
        return queryset
    
    @transaction.atomic
    def perform_create(self, serializer):
        inspection = serializer.save(inspector=self.request.user)
        
        receipt_item = inspection.receipt_item
        if receipt_item:
            receipt_item.inspection_result = inspection.result
            receipt_item.inspection_remark = inspection.description
            receipt_item.rejected_quantity = inspection.rejected_qty
            receipt_item.save()
    
    @action(detail=True, methods=['post'], url_path='delete')
    def soft_delete(self, request, pk=None):
        inspection = self.get_object()
        if inspection.is_deleted:
            return Response({'error': '该质检记录已删除'}, status=status.HTTP_400_BAD_REQUEST)
        inspection.is_deleted = True
        inspection.save()
        return Response({'message': '质检记录删除成功'})


class SalesOrderViewSet(viewsets.ModelViewSet):
    queryset = SalesOrder.objects.filter(is_deleted=False).order_by('-created_at')
    serializer_class = SalesOrderSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['customer', 'warehouse', 'status', 'created_by',
                        'approved_by', 'payment_terms', 'shipping_method', 'carrier']
    search_fields = ['order_no', 'subject', 'customer_contact', 'customer_phone',
                     'delivery_address', 'tracking_no']
    ordering_fields = ['order_no', 'order_date', 'delivery_date', 'total_amount', 'created_at']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        show_deleted = self.request.query_params.get('show_deleted', False)
        if not show_deleted:
            queryset = queryset.filter(is_deleted=False)
        return queryset
    
    @action(detail=True, methods=['post'], url_path='submit')
    def submit(self, request, pk=None):
        order = self.get_object()
        if order.status != 'draft':
            return Response({'error': '只有草稿状态的销售订单可以提交'}, status=status.HTTP_400_BAD_REQUEST)
        order.status = 'submitted'
        order.save()
        return Response({'message': '销售订单提交成功'})
    
    @action(detail=True, methods=['post'], url_path='approve')
    def approve(self, request, pk=None):
        order = self.get_object()
        if order.status != 'submitted':
            return Response({'error': '只有已提交状态的销售订单可以审核'}, status=status.HTTP_400_BAD_REQUEST)
        order.status = 'approved'
        order.approved_by = request.user
        order.approved_at = timezone.now()
        order.save()
        return Response({'message': '销售订单审核通过'})
    
    @action(detail=True, methods=['post'], url_path='reject')
    def reject(self, request, pk=None):
        order = self.get_object()
        if order.status != 'submitted':
            return Response({'error': '只有已提交状态的销售订单可以驳回'}, status=status.HTTP_400_BAD_REQUEST)
        order.status = 'rejected'
        order.approved_by = request.user
        order.approved_at = timezone.now()
        order.save()
        return Response({'message': '销售订单已驳回'})
    
    @action(detail=True, methods=['post'], url_path='confirm')
    def confirm(self, request, pk=None):
        order = self.get_object()
        if order.status != 'approved':
            return Response({'error': '只有已审核状态的销售订单可以确认'}, status=status.HTTP_400_BAD_REQUEST)
        order.status = 'confirmed'
        order.save()
        return Response({'message': '销售订单已确认'})
    
    @action(detail=True, methods=['post'], url-path='cancel')
    def cancel(self, request, pk=None):
        order = self.get_object()
        if order.status not in ['draft', 'submitted', 'approved', 'confirmed']:
            return Response({'error': '该状态的销售订单无法取消'}, status=status.HTTP_400_BAD_REQUEST)
        order.status = 'cancelled'
        order.save()
        return Response({'message': '销售订单已取消'})
    
    @action(detail=True, methods=['post'], url_path='close')
    def close(self, request, pk=None):
        order = self.get_object()
        if order.status not in ['partial_shipped', 'shipped', 'invoiced', 'paid']:
            return Response({'error': '该状态的销售订单无法关闭'}, status=status.HTTP_400_BAD_REQUEST)
        order.status = 'closed'
        order.save()
        return Response({'message': '销售订单已关闭'})
    
    @action(detail=True, methods=['post'], url_path='delete')
    def soft_delete(self, request, pk=None):
        order = self.get_object()
        if order.is_deleted:
            return Response({'error': '该销售订单已删除'}, status=status.HTTP_400_BAD_REQUEST)
        order.is_deleted = True
        order.save()
        return Response({'message': '销售订单删除成功'})


class DeliveryNoteViewSet(viewsets.ModelViewSet):
    queryset = DeliveryNote.objects.filter(is_deleted=False).order_by('-created_at')
    serializer_class = DeliveryNoteSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['delivery_type', 'sales_order', 'customer', 'warehouse',
                        'status', 'created_by', 'shipper', 'shipping_method', 'carrier']
    search_fields = ['delivery_no', 'subject', 'delivery_address', 'delivery_contact',
                     'delivery_phone', 'tracking_no']
    ordering_fields = ['delivery_no', 'delivery_date', 'actual_delivery_date', 'created_at']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        show_deleted = self.request.query_params.get('show_deleted', False)
        if not show_deleted:
            queryset = queryset.filter(is_deleted=False)
        return queryset
    
    @action(detail=True, methods=['post'], url_path='submit')
    def submit(self, request, pk=None):
        delivery = self.get_object()
        if delivery.status != 'draft':
            return Response({'error': '只有草稿状态的发货单可以提交'}, status=status.HTTP_400_BAD_REQUEST)
        delivery.status = 'picking'
        delivery.save()
        return Response({'message': '发货单提交成功，开始拣货'})
    
    @action(detail=True, methods=['post'], url_path='pick')
    def pick(self, request, pk=None):
        delivery = self.get_object()
        if delivery.status != 'picking':
            return Response({'error': '只有拣货状态的发货单可以完成拣货'}, status=status.HTTP_400_BAD_REQUEST)
        
        with transaction.atomic():
            delivery.status = 'picked'
            
            for item in delivery.items.all():
                if item.picked_quantity > 0:
                    try:
                        inventory = Inventory.objects.get(
                            product=item.product,
                            warehouse=item.warehouse or delivery.warehouse,
                            location=item.location,
                            batch=item.batch
                        )
                        old_qty = inventory.quantity
                        inventory.quantity -= item.picked_quantity
                        inventory.save()
                        
                        InventoryTransaction.objects.create(
                            transaction_type='sales_issue',
                            direction='out',
                            product=item.product,
                            warehouse=item.warehouse or delivery.warehouse,
                            location=item.location,
                            batch=item.batch,
                            quantity=item.picked_quantity,
                            unit=item.unit,
                            unit_cost=inventory.unit_cost,
                            amount=inventory.unit_cost * item.picked_quantity,
                            reference_no=delivery.delivery_no,
                            reference_type='delivery_note',
                            before_qty=old_qty,
                            after_qty=inventory.quantity,
                            description=f'销售出库: {delivery.delivery_no}',
                            created_by=request.user
                        )
                    except Inventory.DoesNotExist:
                        return Response(
                            {'error': f'产品 {item.product.name} 库存不足'},
                            status=status.HTTP_400_BAD_REQUEST
                        )
            
            delivery.save()
        return Response({'message': '拣货完成'})
    
    @action(detail=True, methods=['post'], url_path='ship')
    def ship(self, request, pk=None):
        delivery = self.get_object()
        if delivery.status != 'picked':
            return Response({'error': '只有已拣货状态的发货单可以发货'}, status=status.HTTP_400_BAD_REQUEST)
        delivery.status = 'shipped'
        delivery.shipper = request.user
        delivery.shipped_at = timezone.now()
        delivery.save()
        return Response({'message': '发货成功'})
    
    @action(detail=True, methods=['post'], url_path='deliver')
    def deliver(self, request, pk=None):
        delivery = self.get_object()
        if delivery.status != 'shipped':
            return Response({'error': '只有已发货状态的发货单可以确认送达'}, status=status.HTTP_400_BAD_REQUEST)
        
        receiver_name = request.data.get('receiver_name', '')
        delivery.status = 'delivered'
        delivery.receiver_name = receiver_name
        delivery.received_at = timezone.now()
        delivery.save()
        return Response({'message': '已确认送达'})
    
    @action(detail=True, methods=['post'], url_path='cancel')
    def cancel(self, request, pk=None):
        delivery = self.get_object()
        if delivery.status not in ['draft', 'picking', 'picked']:
            return Response({'error': '该状态的发货单无法取消'}, status=status.HTTP_400_BAD_REQUEST)
        delivery.status = 'cancelled'
        delivery.save()
        return Response({'message': '发货单已取消'})
    
    @action(detail=True, methods=['post'], url_path='delete')
    def soft_delete(self, request, pk=None):
        delivery = self.get_object()
        if delivery.is_deleted:
            return Response({'error': '该发货单已删除'}, status=status.HTTP_400_BAD_REQUEST)
        delivery.is_deleted = True
        delivery.save()
        return Response({'message': '发货单删除成功'})


class SalesInvoiceViewSet(viewsets.ModelViewSet):
    queryset = SalesInvoice.objects.filter(is_deleted=False).order_by('-created_at')
    serializer_class = SalesInvoiceSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['invoice_type', 'sales_order', 'delivery_note', 'customer',
                        'period', 'status', 'created_by', 'approved_by']
    search_fields = ['invoice_no', 'invoice_code', 'customer_name', 'customer_tax_no']
    ordering_fields = ['invoice_no', 'invoice_date', 'total_amount', 'created_at']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        show_deleted = self.request.query_params.get('show_deleted', False)
        if not show_deleted:
            queryset = queryset.filter(is_deleted=False)
        return queryset
    
    @action(detail=True, methods=['post'], url_path='submit')
    def submit(self, request, pk=None):
        invoice = self.get_object()
        if invoice.status != 'draft':
            return Response({'error': '只有草稿状态的发票可以提交'}, status=status.HTTP_400_BAD_REQUEST)
        invoice.status = 'submitted'
        invoice.save()
        return Response({'message': '发票提交成功'})
    
    @action(detail=True, methods=['post'], url_path='approve')
    def approve(self, request, pk=None):
        invoice = self.get_object()
        if invoice.status != 'submitted':
            return Response({'error': '只有已提交状态的发票可以审核'}, status=status.HTTP_400_BAD_REQUEST)
        invoice.status = 'approved'
        invoice.approved_by = request.user
        invoice.approved_at = timezone.now()
        invoice.save()
        return Response({'message': '发票审核通过'})
    
    @action(detail=True, methods=['post'], url_path='cancel')
    def cancel(self, request, pk=None):
        invoice = self.get_object()
        if invoice.status not in ['draft', 'submitted']:
            return Response({'error': '该状态的发票无法取消'}, status=status.HTTP_400_BAD_REQUEST)
        invoice.status = 'cancelled'
        invoice.save()
        return Response({'message': '发票已取消'})
    
    @action(detail=True, methods=['post'], url_path='delete')
    def soft_delete(self, request, pk=None):
        invoice = self.get_object()
        if invoice.is_deleted:
            return Response({'error': '该发票已删除'}, status=status.HTTP_400_BAD_REQUEST)
        invoice.is_deleted = True
        invoice.save()
        return Response({'message': '发票删除成功'})


class SalesReturnViewSet(viewsets.ModelViewSet):
    queryset = SalesReturn.objects.filter(is_deleted=False).order_by('-created_at')
    serializer_class = SalesReturnSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['return_type', 'sales_order', 'delivery_note', 'sales_invoice',
                        'customer', 'warehouse', 'status', 'created_by', 'approved_by']
    search_fields = ['return_no', 'subject', 'reason', 'description']
    ordering_fields = ['return_no', 'return_date', 'total_amount', 'created_at']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        show_deleted = self.request.query_params.get('show_deleted', False)
        if not show_deleted:
            queryset = queryset.filter(is_deleted=False)
        return queryset
    
    @action(detail=True, methods=['post'], url_path='submit')
    def submit(self, request, pk=None):
        return_order = self.get_object()
        if return_order.status != 'draft':
            return Response({'error': '只有草稿状态的退货单可以提交'}, status=status.HTTP_400_BAD_REQUEST)
        return_order.status = 'submitted'
        return_order.save()
        return Response({'message': '退货单提交成功'})
    
    @action(detail=True, methods=['post'], url_path='approve')
    def approve(self, request, pk=None):
        return_order = self.get_object()
        if return_order.status != 'submitted':
            return Response({'error': '只有已提交状态的退货单可以审核'}, status=status.HTTP_400_BAD_REQUEST)
        return_order.status = 'approved'
        return_order.approved_by = request.user
        return_order.approved_at = timezone.now()
        return_order.save()
        return Response({'message': '退货单审核通过'})
    
    @action(detail=True, methods=['post'], url_path='reject')
    def reject(self, request, pk=None):
        return_order = self.get_object()
        if return_order.status != 'submitted':
            return Response({'error': '只有已提交状态的退货单可以驳回'}, status=status.HTTP_400_BAD_REQUEST)
        return_order.status = 'rejected'
        return_order.save()
        return Response({'message': '退货单已驳回'})
    
    @action(detail=True, methods=['post'], url_path='receive')
    def receive(self, request, pk=None):
        return_order = self.get_object()
        if return_order.status != 'approved':
            return Response({'error': '只有已审核状态的退货单可以收货'}, status=status.HTTP_400_BAD_REQUEST)
        
        with transaction.atomic():
            return_order.status = 'received'
            return_order.received_date = timezone.now().date()
            return_order.save()
            
            for item in return_order.items.all():
                if item.received_quantity > 0:
                    inventory, created = Inventory.objects.get_or_create(
                        product=item.product,
                        warehouse=item.warehouse or return_order.warehouse,
                        location=item.location,
                        batch=item.batch,
                        defaults={
                            'quantity': 0,
                            'reserved_quantity': 0,
                            'unit': item.unit,
                            'unit_cost': item.unit_price,
                        }
                    )
                    old_qty = inventory.quantity
                    inventory.quantity += item.received_quantity
                    inventory.last_receipt_date = timezone.now().date()
                    inventory.save()
                    
                    InventoryTransaction.objects.create(
                        transaction_type='sales_return',
                        direction='in',
                        product=item.product,
                        warehouse=item.warehouse or return_order.warehouse,
                        location=item.location,
                        batch=item.batch,
                        quantity=item.received_quantity,
                        unit=item.unit,
                        unit_cost=item.unit_price,
                        amount=item.unit_price * item.received_quantity,
                        reference_no=return_order.return_no,
                        reference_type='sales_return',
                        before_qty=old_qty,
                        after_qty=inventory.quantity,
                        description=f'销售退货入库: {return_order.return_no}',
                        created_by=request.user
                    )
        
        return Response({'message': '退货收货成功'})
    
    @action(detail=True, methods=['post'], url_path='inspect')
    def inspect(self, request, pk=None):
        return_order = self.get_object()
        if return_order.status != 'received':
            return Response({'error': '只有已收货状态的退货单可以检验'}, status=status.HTTP_400_BAD_REQUEST)
        return_order.status = 'inspected'
        return_order.save()
        return Response({'message': '退货检验完成'})
    
    @action(detail=True, methods=['post'], url_path='refund')
    def refund(self, request, pk=None):
        return_order = self.get_object()
        if return_order.status != 'inspected':
            return Response({'error': '只有已检验状态的退货单可以退款'}, status=status.HTTP_400_BAD_REQUEST)
        
        refund_amount = request.data.get('refund_amount', return_order.total_amount)
        return_order.status = 'refunded'
        return_order.refund_amount = Decimal(str(refund_amount))
        return_order.save()
        return Response({'message': '退款完成'})
    
    @action(detail=True, methods=['post'], url_path='close')
    def close(self, request, pk=None):
        return_order = self.get_object()
        if return_order.status not in ['refunded', 'inspected']:
            return Response({'error': '该状态的退货单无法关闭'}, status=status.HTTP_400_BAD_REQUEST)
        return_order.status = 'closed'
        return_order.save()
        return Response({'message': '退货单已关闭'})
    
    @action(detail=True, methods=['post'], url_path='cancel')
    def cancel(self, request, pk=None):
        return_order = self.get_object()
        if return_order.status not in ['draft', 'submitted', 'approved']:
            return Response({'error': '该状态的退货单无法取消'}, status=status.HTTP_400_BAD_REQUEST)
        return_order.status = 'cancelled'
        return_order.save()
        return Response({'message': '退货单已取消'})
    
    @action(detail=True, methods=['post'], url_path='delete')
    def soft_delete(self, request, pk=None):
        return_order = self.get_object()
        if return_order.is_deleted:
            return Response({'error': '该退货单已删除'}, status=status.HTTP_400_BAD_REQUEST)
        return_order.is_deleted = True
        return_order.save()
        return Response({'message': '退货单删除成功'})