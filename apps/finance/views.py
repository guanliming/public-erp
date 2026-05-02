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
    AccountingPeriod, AccountCategory, Account, VoucherType, Voucher, VoucherEntry,
    AccountBalance, CustomerReceivable, CustomerReceivablePayment,
    SupplierPayable, SupplierPayablePayment, FixedAssetCategory, FixedAsset,
    DepreciationRecord, CostCenter, CostCategory, ProductionOrderCost,
    BankAccount, BankTransaction, FinancialReportTemplate, FinancialReportItem,
    FinancialReport, FinancialReportData
)
from .serializers import (
    AccountingPeriodSerializer, AccountCategorySerializer, AccountSerializer,
    AccountSimpleSerializer, VoucherTypeSerializer, VoucherSerializer,
    VoucherCreateSerializer, VoucherEntrySerializer, AccountBalanceSerializer,
    CustomerReceivableSerializer, CustomerReceivablePaymentSerializer,
    SupplierPayableSerializer, SupplierPayablePaymentSerializer,
    FixedAssetCategorySerializer, FixedAssetSerializer, DepreciationRecordSerializer,
    CostCenterSerializer, CostCategorySerializer, ProductionOrderCostSerializer,
    BankAccountSerializer, BankTransactionSerializer, FinancialReportTemplateSerializer,
    FinancialReportItemSerializer, FinancialReportSerializer, FinancialReportDataSerializer
)


class AccountingPeriodViewSet(viewsets.ModelViewSet):
    """
    会计期间管理视图集
    """
    queryset = AccountingPeriod.objects.all().order_by('-year', '-period')
    serializer_class = AccountingPeriodSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['year', 'period', 'status', 'is_closed']
    search_fields = ['name']
    ordering_fields = ['year', 'period', 'start_date', 'created_at']
    
    @action(detail=True, methods=['post'], url_path='close')
    def close_period(self, request, pk=None):
        period = self.get_object()
        if period.is_closed:
            return Response({'error': '该期间已结账'}, status=status.HTTP_400_BAD_REQUEST)
        
        period.is_closed = True
        period.status = 'closed'
        period.closed_at = timezone.now()
        period.closed_by = request.user
        period.save()
        
        return Response({'message': '期间结账成功'})
    
    @action(detail=True, methods=['post'], url_path='reopen')
    def reopen_period(self, request, pk=None):
        period = self.get_object()
        if not period.is_closed:
            return Response({'error': '该期间未结账'}, status=status.HTTP_400_BAD_REQUEST)
        
        period.is_closed = False
        period.status = 'active'
        period.closed_at = None
        period.closed_by = None
        period.save()
        
        return Response({'message': '期间反结账成功'})
    
    @action(detail=False, methods=['get'], url_path='current')
    def get_current_period(self, request):
        import logging
        from django.db import transaction, IntegrityError
        
        logger = logging.getLogger(__name__)
        
        today = timezone.now().date()
        logger.info(f'[AccountingPeriod] Getting current period for date: {today}')
        
        try:
            period = AccountingPeriod.objects.filter(
                start_date__lte=today,
                end_date__gte=today,
                is_closed=False
            ).first()
            logger.info(f'[AccountingPeriod] Found period matching current date: {period}')
            
            if not period:
                period = AccountingPeriod.objects.filter(is_closed=False).order_by('-year', '-period').first()
                logger.info(f'[AccountingPeriod] Found latest open period: {period}')
            
            if period:
                serializer = self.get_serializer(period)
                return Response(serializer.data)
            
            logger.info('[AccountingPeriod] No existing period found, creating new one...')
            
            from dateutil.relativedelta import relativedelta
            year = today.year
            month = today.month
            
            start_date = datetime(year, month, 1).date()
            end_date = start_date + relativedelta(months=1) - relativedelta(days=1)
            
            logger.info(f'[AccountingPeriod] Creating period: {year}年{month}月, start: {start_date}, end: {end_date}')
            
            try:
                with transaction.atomic():
                    period, created = AccountingPeriod.objects.get_or_create(
                        year=year,
                        period=month,
                        defaults={
                            'name': f'{year}年{month}月',
                            'start_date': start_date,
                            'end_date': end_date,
                            'status': 'active',
                            'is_closed': False
                        }
                    )
                    if created:
                        logger.info(f'[AccountingPeriod] Created new period: {period}')
                    else:
                        logger.info(f'[AccountingPeriod] Found existing period: {period}')
            except IntegrityError as e:
                logger.warning(f'[AccountingPeriod] Race condition detected, fetching existing period: {str(e)}')
                period = AccountingPeriod.objects.filter(
                    year=year,
                    period=month
                ).first()
                if not period:
                    raise e
            
            serializer = self.get_serializer(period)
            return Response(serializer.data)
            
        except Exception as e:
            logger.error(f'[AccountingPeriod] Error in get_current_period: {str(e)}', exc_info=True)
            return Response(
                {'error': f'获取会计期间失败: {str(e)}'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class AccountCategoryViewSet(viewsets.ModelViewSet):
    """
    科目分类管理视图集
    """
    queryset = AccountCategory.objects.all().order_by('sort', 'code')
    serializer_class = AccountCategorySerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['category_type', 'balance_direction', 'is_active']
    search_fields = ['name', 'code']
    ordering_fields = ['sort', 'code', 'created_at']


class AccountViewSet(viewsets.ModelViewSet):
    """
    会计科目管理视图集
    """
    queryset = Account.objects.filter(is_active=True).order_by('code', 'sort')
    serializer_class = AccountSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['category', 'account_type', 'level', 'balance_direction',
                        'is_bank_account', 'is_cash_account', 'is_customer_account',
                        'is_supplier_account', 'is_employee_account', 'is_project_account',
                        'is_department_account', 'is_quantity_account', 'is_active']
    search_fields = ['code', 'name']
    ordering_fields = ['code', 'sort', 'created_at']
    
    def get_serializer_class(self):
        if self.action == 'list' and self.request.query_params.get('simple', False):
            return AccountSimpleSerializer
        return AccountSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        show_inactive = self.request.query_params.get('show_inactive', False)
        if not show_inactive:
            queryset = queryset.filter(is_active=True)
        return queryset
    
    @action(detail=False, methods=['get'], url_path='tree')
    def get_account_tree(self, request):
        root_accounts = Account.objects.filter(parent=None, is_active=True).order_by('code')
        serializer = self.get_serializer(root_accounts, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], url_path='by-type')
    def get_accounts_by_type(self, request):
        account_type = request.query_params.get('type')
        if not account_type:
            return Response({'error': '请提供科目类型'}, status=status.HTTP_400_BAD_REQUEST)
        
        accounts = Account.objects.filter(account_type=account_type, is_active=True).order_by('code')
        serializer = AccountSimpleSerializer(accounts, many=True)
        return Response(serializer.data)


class VoucherTypeViewSet(viewsets.ModelViewSet):
    """
    凭证类型管理视图集
    """
    queryset = VoucherType.objects.all().order_by('sort', 'code')
    serializer_class = VoucherTypeSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['is_active']
    search_fields = ['name', 'code', 'prefix']
    ordering_fields = ['sort', 'code', 'created_at']


class VoucherViewSet(viewsets.ModelViewSet):
    """
    记账凭证管理视图集
    """
    queryset = Voucher.objects.all().order_by('-voucher_date', '-voucher_no')
    serializer_class = VoucherSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['period', 'voucher_type', 'status', 'created_by']
    search_fields = ['voucher_no', 'description']
    ordering_fields = ['voucher_date', 'voucher_no', 'created_at']
    
    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return VoucherCreateSerializer
        return VoucherSerializer
    
    @action(detail=True, methods=['post'], url_path='submit')
    def submit_voucher(self, request, pk=None):
        voucher = self.get_object()
        if voucher.status != 'draft':
            return Response({'error': '只有草稿状态的凭证可以提交'}, status=status.HTTP_400_BAD_REQUEST)
        
        if voucher.total_debit != voucher.total_credit:
            return Response({'error': '借方合计与贷方合计不相等'}, status=status.HTTP_400_BAD_REQUEST)
        
        voucher.status = 'submitted'
        voucher.submitted_by = request.user
        voucher.submitted_at = timezone.now()
        voucher.save()
        
        return Response({'message': '凭证提交成功'})
    
    @action(detail=True, methods=['post'], url_path='approve')
    def approve_voucher(self, request, pk=None):
        voucher = self.get_object()
        if voucher.status != 'submitted':
            return Response({'error': '只有已提交状态的凭证可以审核'}, status=status.HTTP_400_BAD_REQUEST)
        
        if voucher.submitted_by == request.user:
            return Response({'error': '制单人和审核人不能为同一人'}, status=status.HTTP_400_BAD_REQUEST)
        
        voucher.status = 'approved'
        voucher.approved_by = request.user
        voucher.approved_at = timezone.now()
        voucher.save()
        
        return Response({'message': '凭证审核成功'})
    
    @action(detail=True, methods=['post'], url_path='reject')
    def reject_voucher(self, request, pk=None):
        voucher = self.get_object()
        if voucher.status not in ['submitted', 'approved']:
            return Response({'error': '该状态的凭证不能驳回'}, status=status.HTTP_400_BAD_REQUEST)
        
        voucher.status = 'draft'
        voucher.submitted_by = None
        voucher.submitted_at = None
        voucher.approved_by = None
        voucher.approved_at = None
        voucher.save()
        
        return Response({'message': '凭证已驳回'})
    
    @action(detail=True, methods=['post'], url_path='post')
    def post_voucher(self, request, pk=None):
        voucher = self.get_object()
        if voucher.status != 'approved':
            return Response({'error': '只有已审核状态的凭证可以记账'}, status=status.HTTP_400_BAD_REQUEST)
        
        if voucher.period.is_closed:
            return Response({'error': '会计期间已结账，无法记账'}, status=status.HTTP_400_BAD_REQUEST)
        
        with transaction.atomic():
            for entry in voucher.entries.all():
                balance, created = AccountBalance.objects.get_or_create(
                    period=voucher.period,
                    account=entry.account
                )
                
                if entry.direction == 'debit':
                    balance.current_debit += entry.amount
                    balance.year_debit += entry.amount
                else:
                    balance.current_credit += entry.amount
                    balance.year_credit += entry.amount
                
                balance.save()
            
            voucher.status = 'posted'
            voucher.posted_by = request.user
            voucher.posted_at = timezone.now()
            voucher.save()
        
        return Response({'message': '凭证记账成功'})
    
    @action(detail=True, methods=['post'], url_path='void')
    def void_voucher(self, request, pk=None):
        voucher = self.get_object()
        if voucher.status == 'voided':
            return Response({'error': '该凭证已作废'}, status=status.HTTP_400_BAD_REQUEST)
        
        if voucher.status == 'posted':
            return Response({'error': '已记账的凭证不能直接作废，请先红冲'}, status=status.HTTP_400_BAD_REQUEST)
        
        voucher.status = 'voided'
        voucher.voided_by = request.user
        voucher.voided_at = timezone.now()
        voucher.save()
        
        return Response({'message': '凭证作废成功'})
    
    @action(detail=False, methods=['get'], url_path='pending-approval')
    def get_pending_approval(self, request):
        vouchers = Voucher.objects.filter(status='submitted').order_by('-voucher_date')
        serializer = self.get_serializer(vouchers, many=True)
        return Response(serializer.data)


class AccountBalanceViewSet(viewsets.ReadOnlyModelViewSet):
    """
    科目余额查询视图集
    """
    queryset = AccountBalance.objects.all().order_by('period', 'account__code')
    serializer_class = AccountBalanceSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['period', 'account']
    search_fields = ['account__code', 'account__name']
    ordering_fields = ['account__code', 'created_at']
    
    @action(detail=False, methods=['get'], url_path='summary')
    def get_balance_summary(self, request):
        period_id = request.query_params.get('period')
        if not period_id:
            return Response({'error': '请提供会计期间'}, status=status.HTTP_400_BAD_REQUEST)
        
        balances = AccountBalance.objects.filter(period_id=period_id)
        
        summary = {
            'asset_debit': balances.filter(account__account_type='asset').aggregate(Sum('ending_debit'))['ending_debit__sum'] or 0,
            'asset_credit': balances.filter(account__account_type='asset').aggregate(Sum('ending_credit'))['ending_credit__sum'] or 0,
            'liability_debit': balances.filter(account__account_type='liability').aggregate(Sum('ending_debit'))['ending_debit__sum'] or 0,
            'liability_credit': balances.filter(account__account_type='liability').aggregate(Sum('ending_credit'))['ending_credit__sum'] or 0,
            'equity_debit': balances.filter(account__account_type='equity').aggregate(Sum('ending_debit'))['ending_debit__sum'] or 0,
            'equity_credit': balances.filter(account__account_type='equity').aggregate(Sum('ending_credit'))['ending_credit__sum'] or 0,
        }
        
        return Response(summary)


class CustomerReceivableViewSet(viewsets.ModelViewSet):
    """
    应收账款管理视图集
    """
    queryset = CustomerReceivable.objects.all().order_by('-document_date', '-created_at')
    serializer_class = CustomerReceivableSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['customer', 'business_type', 'status']
    search_fields = ['business_no', 'customer__name', 'description']
    ordering_fields = ['document_date', 'due_date', 'created_at']
    
    def perform_create(self, serializer):
        instance = serializer.save(
            created_by=self.request.user,
            pending_amount=serializer.validated_data.get('total_amount', 0)
        )
        return instance
    
    @action(detail=True, methods=['post'], url_path='receive')
    def receive_payment(self, request, pk=None):
        receivable = self.get_object()
        if receivable.status == 'completed':
            return Response({'error': '该应收账款已结清'}, status=status.HTTP_400_BAD_REQUEST)
        
        amount = Decimal(request.data.get('amount', 0))
        if amount <= 0:
            return Response({'error': '收款金额必须大于0'}, status=status.HTTP_400_BAD_REQUEST)
        
        if amount > receivable.pending_amount:
            return Response({'error': '收款金额不能大于待收金额'}, status=status.HTTP_400_BAD_REQUEST)
        
        payment_method = request.data.get('payment_method', 'bank')
        payment_date = request.data.get('payment_date', timezone.now().date())
        
        with transaction.atomic():
            payment = CustomerReceivablePayment.objects.create(
                receivable=receivable,
                payment_no=f'AR{datetime.now().strftime("%Y%m%d%H%M%S")}',
                payment_date=payment_date,
                payment_method=payment_method,
                amount=amount,
                bank_account=request.data.get('bank_account'),
                bank_name=request.data.get('bank_name'),
                reference_no=request.data.get('reference_no'),
                description=request.data.get('description'),
                created_by=request.user
            )
            
            receivable.received_amount += amount
            receivable.pending_amount = receivable.total_amount - receivable.received_amount
            
            if receivable.pending_amount == 0:
                receivable.status = 'completed'
            elif receivable.received_amount > 0:
                receivable.status = 'partial'
            
            receivable.save()
        
        return Response({'message': '收款成功', 'payment_id': payment.id})
    
    @action(detail=False, methods=['get'], url_path='overdue')
    def get_overdue_receivables(self, request):
        today = timezone.now().date()
        receivables = CustomerReceivable.objects.filter(
            due_date__lt=today,
            status__in=['pending', 'partial']
        ).order_by('due_date')
        serializer = self.get_serializer(receivables, many=True)
        return Response(serializer.data)


class CustomerReceivablePaymentViewSet(viewsets.ReadOnlyModelViewSet):
    """
    应收账款收款记录查询视图集
    """
    queryset = CustomerReceivablePayment.objects.all().order_by('-payment_date', '-created_at')
    serializer_class = CustomerReceivablePaymentSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['receivable', 'payment_method']
    search_fields = ['payment_no', 'receivable__business_no', 'reference_no']
    ordering_fields = ['payment_date', 'created_at']


class SupplierPayableViewSet(viewsets.ModelViewSet):
    """
    应付账款管理视图集
    """
    queryset = SupplierPayable.objects.all().order_by('-document_date', '-created_at')
    serializer_class = SupplierPayableSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['supplier', 'business_type', 'status']
    search_fields = ['business_no', 'supplier__name', 'description']
    ordering_fields = ['document_date', 'due_date', 'created_at']
    
    def perform_create(self, serializer):
        instance = serializer.save(
            created_by=self.request.user,
            pending_amount=serializer.validated_data.get('total_amount', 0)
        )
        return instance
    
    @action(detail=True, methods=['post'], url_path='pay')
    def make_payment(self, request, pk=None):
        payable = self.get_object()
        if payable.status == 'completed':
            return Response({'error': '该应付账款已结清'}, status=status.HTTP_400_BAD_REQUEST)
        
        amount = Decimal(request.data.get('amount', 0))
        if amount <= 0:
            return Response({'error': '付款金额必须大于0'}, status=status.HTTP_400_BAD_REQUEST)
        
        if amount > payable.pending_amount:
            return Response({'error': '付款金额不能大于待付金额'}, status=status.HTTP_400_BAD_REQUEST)
        
        payment_method = request.data.get('payment_method', 'bank')
        payment_date = request.data.get('payment_date', timezone.now().date())
        
        with transaction.atomic():
            payment = SupplierPayablePayment.objects.create(
                payable=payable,
                payment_no=f'AP{datetime.now().strftime("%Y%m%d%H%M%S")}',
                payment_date=payment_date,
                payment_method=payment_method,
                amount=amount,
                bank_account=request.data.get('bank_account'),
                bank_name=request.data.get('bank_name'),
                reference_no=request.data.get('reference_no'),
                description=request.data.get('description'),
                created_by=request.user
            )
            
            payable.paid_amount += amount
            payable.pending_amount = payable.total_amount - payable.paid_amount
            
            if payable.pending_amount == 0:
                payable.status = 'completed'
            elif payable.paid_amount > 0:
                payable.status = 'partial'
            
            payable.save()
        
        return Response({'message': '付款成功', 'payment_id': payment.id})
    
    @action(detail=False, methods=['get'], url_path='overdue')
    def get_overdue_payables(self, request):
        today = timezone.now().date()
        payables = SupplierPayable.objects.filter(
            due_date__lt=today,
            status__in=['pending', 'partial']
        ).order_by('due_date')
        serializer = self.get_serializer(payables, many=True)
        return Response(serializer.data)


class SupplierPayablePaymentViewSet(viewsets.ReadOnlyModelViewSet):
    """
    应付账款付款记录查询视图集
    """
    queryset = SupplierPayablePayment.objects.all().order_by('-payment_date', '-created_at')
    serializer_class = SupplierPayablePaymentSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['payable', 'payment_method']
    search_fields = ['payment_no', 'payable__business_no', 'reference_no']
    ordering_fields = ['payment_date', 'created_at']


class FixedAssetCategoryViewSet(viewsets.ModelViewSet):
    """
    固定资产分类管理视图集
    """
    queryset = FixedAssetCategory.objects.all().order_by('code', 'sort')
    serializer_class = FixedAssetCategorySerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['is_active']
    search_fields = ['name', 'code']
    ordering_fields = ['code', 'sort', 'created_at']
    
    @action(detail=False, methods=['get'], url_path='tree')
    def get_category_tree(self, request):
        root_categories = FixedAssetCategory.objects.filter(parent=None, is_active=True).order_by('code')
        serializer = self.get_serializer(root_categories, many=True)
        return Response(serializer.data)


class FixedAssetViewSet(viewsets.ModelViewSet):
    """
    固定资产管理视图集
    """
    queryset = FixedAsset.objects.all().order_by('-purchase_date', 'asset_no')
    serializer_class = FixedAssetSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['category', 'status', 'is_depreciating', 'department']
    search_fields = ['asset_no', 'name', 'specification', 'location']
    ordering_fields = ['purchase_date', 'asset_no', 'created_at']
    
    def perform_create(self, serializer):
        instance = serializer.save(
            asset_no=f'FA{datetime.now().strftime("%Y%m%d%H%M%S")}',
            created_by=self.request.user,
            net_value=serializer.validated_data.get('original_value', 0),
            residual_value=serializer.validated_data.get('original_value', 0) * (serializer.validated_data.get('residual_rate', 5) / 100)
        )
        return instance
    
    @action(detail=True, methods=['post'], url_path='depreciate')
    def depreciate_asset(self, request, pk=None):
        asset = self.get_object()
        if not asset.is_depreciating:
            return Response({'error': '该资产不计提折旧'}, status=status.HTTP_400_BAD_REQUEST)
        
        if asset.status in ['disposed', 'scrapped']:
            return Response({'error': '该资产已处置或报废'}, status=status.HTTP_400_BAD_REQUEST)
        
        period_id = request.data.get('period')
        if not period_id:
            return Response({'error': '请提供会计期间'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            period = AccountingPeriod.objects.get(id=period_id)
        except AccountingPeriod.DoesNotExist:
            return Response({'error': '会计期间不存在'}, status=status.HTTP_404_NOT_FOUND)
        
        if DepreciationRecord.objects.filter(asset=asset, period=period).exists():
            return Response({'error': '该期间已计提折旧'}, status=status.HTTP_400_BAD_REQUEST)
        
        if asset.depreciation_method == 'straight_line':
            monthly_depreciation = (asset.original_value - asset.residual_value) / asset.useful_life
        else:
            return Response({'error': '暂不支持该折旧方法'}, status=status.HTTP_400_BAD_REQUEST)
        
        with transaction.atomic():
            depreciation = DepreciationRecord.objects.create(
                asset=asset,
                period=period,
                depreciation_date=period.end_date,
                depreciation_amount=monthly_depreciation,
                accumulated_depreciation_before=asset.accumulated_depreciation,
                accumulated_depreciation_after=asset.accumulated_depreciation + monthly_depreciation,
                net_value_before=asset.net_value,
                net_value_after=asset.net_value - monthly_depreciation,
                description=request.data.get('description'),
                created_by=request.user
            )
            
            asset.accumulated_depreciation += monthly_depreciation
            asset.net_value -= monthly_depreciation
            asset.save()
        
        return Response({'message': '折旧计提成功', 'depreciation_id': depreciation.id})
    
    @action(detail=True, methods=['post'], url_path='dispose')
    def dispose_asset(self, request, pk=None):
        asset = self.get_object()
        if asset.status in ['disposed', 'scrapped']:
            return Response({'error': '该资产已处置或报废'}, status=status.HTTP_400_BAD_REQUEST)
        
        asset.status = 'disposed'
        asset.is_depreciating = False
        asset.save()
        
        return Response({'message': '资产处置成功'})
    
    @action(detail=True, methods=['post'], url_path='scrap')
    def scrap_asset(self, request, pk=None):
        asset = self.get_object()
        if asset.status in ['disposed', 'scrapped']:
            return Response({'error': '该资产已处置或报废'}, status=status.HTTP_400_BAD_REQUEST)
        
        asset.status = 'scrapped'
        asset.is_depreciating = False
        asset.save()
        
        return Response({'message': '资产报废成功'})


class DepreciationRecordViewSet(viewsets.ReadOnlyModelViewSet):
    """
    折旧记录查询视图集
    """
    queryset = DepreciationRecord.objects.all().order_by('-depreciation_date', '-created_at')
    serializer_class = DepreciationRecordSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['asset', 'period']
    search_fields = ['asset__asset_no', 'asset__name']
    ordering_fields = ['depreciation_date', 'created_at']


class CostCenterViewSet(viewsets.ModelViewSet):
    """
    成本中心管理视图集
    """
    queryset = CostCenter.objects.all().order_by('code', 'sort')
    serializer_class = CostCenterSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['is_active', 'department']
    search_fields = ['code', 'name', 'description']
    ordering_fields = ['code', 'sort', 'created_at']
    
    @action(detail=False, methods=['get'], url_path='tree')
    def get_cost_center_tree(self, request):
        root_centers = CostCenter.objects.filter(parent=None, is_active=True).order_by('code')
        serializer = self.get_serializer(root_centers, many=True)
        return Response(serializer.data)


class CostCategoryViewSet(viewsets.ModelViewSet):
    """
    成本分类管理视图集
    """
    queryset = CostCategory.objects.all().order_by('sort', 'code')
    serializer_class = CostCategorySerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['cost_type', 'is_active']
    search_fields = ['name', 'code']
    ordering_fields = ['sort', 'code', 'created_at']


class ProductionOrderCostViewSet(viewsets.ModelViewSet):
    """
    生产订单成本核算视图集
    """
    queryset = ProductionOrderCost.objects.all().order_by('-created_at')
    serializer_class = ProductionOrderCostSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['production_order', 'period']
    search_fields = ['production_order__order_no']
    ordering_fields = ['created_at']
    
    def perform_create(self, serializer):
        direct_material = serializer.validated_data.get('direct_material_cost', 0)
        direct_labor = serializer.validated_data.get('direct_labor_cost', 0)
        overhead = serializer.validated_data.get('manufacturing_overhead', 0)
        total = direct_material + direct_labor + overhead
        
        quantity = serializer.validated_data.get('quantity_produced', 0)
        unit_cost = total / quantity if quantity > 0 else 0
        
        instance = serializer.save(
            total_cost=total,
            unit_cost=unit_cost,
            created_by=self.request.user
        )
        return instance
    
    def perform_update(self, serializer):
        direct_material = serializer.validated_data.get('direct_material_cost', 0)
        direct_labor = serializer.validated_data.get('direct_labor_cost', 0)
        overhead = serializer.validated_data.get('manufacturing_overhead', 0)
        total = direct_material + direct_labor + overhead
        
        quantity = serializer.validated_data.get('quantity_produced', 0)
        unit_cost = total / quantity if quantity > 0 else 0
        
        instance = serializer.save(
            total_cost=total,
            unit_cost=unit_cost
        )
        return instance


class BankAccountViewSet(viewsets.ModelViewSet):
    """
    银行账户管理视图集
    """
    queryset = BankAccount.objects.all().order_by('-is_default', '-created_at')
    serializer_class = BankAccountSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['account_type', 'currency', 'is_active', 'is_default']
    search_fields = ['bank_name', 'account_name', 'account_no', 'branch_name']
    ordering_fields = ['created_at']
    
    def perform_create(self, serializer):
        instance = serializer.save(
            current_balance=serializer.validated_data.get('initial_balance', 0),
            created_by=self.request.user
        )
        return instance


class BankTransactionViewSet(viewsets.ModelViewSet):
    """
    银行交易记录管理视图集
    """
    queryset = BankTransaction.objects.all().order_by('-transaction_date', '-created_at')
    serializer_class = BankTransactionSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['bank_account', 'transaction_type', 'is_reconciled']
    search_fields = ['transaction_no', 'counterparty_name', 'reference_no']
    ordering_fields = ['transaction_date', 'created_at']
    
    def perform_create(self, serializer):
        bank_account = serializer.validated_data['bank_account']
        transaction_type = serializer.validated_data['transaction_type']
        amount = serializer.validated_data['amount']
        
        balance_before = bank_account.current_balance
        
        if transaction_type == 'income':
            balance_after = balance_before + amount
        else:
            balance_after = balance_before - amount
        
        instance = serializer.save(
            transaction_no=f'TX{datetime.now().strftime("%Y%m%d%H%M%S")}',
            balance_before=balance_before,
            balance_after=balance_after,
            created_by=self.request.user
        )
        
        bank_account.current_balance = balance_after
        bank_account.save()
        
        return instance


class FinancialReportTemplateViewSet(viewsets.ModelViewSet):
    """
    财务报表模板管理视图集
    """
    queryset = FinancialReportTemplate.objects.all().order_by('report_type', 'code')
    serializer_class = FinancialReportTemplateSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['report_type', 'is_active', 'is_default']
    search_fields = ['name', 'code']
    ordering_fields = ['code', 'created_at']


class FinancialReportItemViewSet(viewsets.ModelViewSet):
    """
    财务报表项目管理视图集
    """
    queryset = FinancialReportItem.objects.all().order_by('template', 'row_no', 'sort')
    serializer_class = FinancialReportItemSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['template', 'item_type', 'is_visible']
    search_fields = ['code', 'name']
    ordering_fields = ['row_no', 'sort', 'created_at']


class FinancialReportViewSet(viewsets.ModelViewSet):
    """
    财务报表管理视图集
    """
    queryset = FinancialReport.objects.all().order_by('-created_at')
    serializer_class = FinancialReportSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['template', 'period']
    search_fields = ['report_no', 'report_name']
    ordering_fields = ['created_at']
    
    def perform_create(self, serializer):
        instance = serializer.save(
            report_no=f'FR{datetime.now().strftime("%Y%m%d%H%M%S")}',
            created_by=self.request.user
        )
        return instance
    
    @action(detail=True, methods=['post'], url_path='generate')
    def generate_report(self, request, pk=None):
        report = self.get_object()
        
        items = FinancialReportItem.objects.filter(
            template=report.template,
            is_visible=True
        ).order_by('row_no', 'sort')
        
        for item in items:
            report_data, created = FinancialReportData.objects.get_or_create(
                report=report,
                report_item=item
            )
            
            if item.formula:
                pass
            
            if item.account_codes:
                account_codes = item.account_codes.split(',')
                accounts = Account.objects.filter(code__in=account_codes, is_active=True)
                
                balances = AccountBalance.objects.filter(
                    period=report.period,
                    account__in=accounts
                )
                
                current_amount = sum(b.current_debit - b.current_credit if b.account.balance_direction == 'debit' else b.current_credit - b.current_debit for b in balances)
                year_amount = sum(b.year_debit - b.year_credit if b.account.balance_direction == 'debit' else b.year_credit - b.year_debit for b in balances)
                
                report_data.current_amount = current_amount
                report_data.year_amount = year_amount
                report_data.save()
        
        return Response({'message': '报表生成成功'})


class FinancialReportDataViewSet(viewsets.ReadOnlyModelViewSet):
    """
    财务报表数据查询视图集
    """
    queryset = FinancialReportData.objects.all().order_by('report_item__row_no')
    serializer_class = FinancialReportDataSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['report', 'report_item']
    search_fields = ['report_item__code', 'report_item__name']
    ordering_fields = ['report_item__row_no']
