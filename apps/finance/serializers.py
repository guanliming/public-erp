from rest_framework import serializers
from .models import (
    AccountingPeriod, AccountCategory, Account, VoucherType, Voucher, VoucherEntry,
    AccountBalance, CustomerReceivable, CustomerReceivablePayment,
    SupplierPayable, SupplierPayablePayment, FixedAssetCategory, FixedAsset,
    DepreciationRecord, CostCenter, CostCategory, ProductionOrderCost,
    BankAccount, BankTransaction, FinancialReportTemplate, FinancialReportItem,
    FinancialReport, FinancialReportData
)


class AccountingPeriodSerializer(serializers.ModelSerializer):
    class Meta:
        model = AccountingPeriod
        fields = ['id', 'name', 'start_date', 'end_date', 'year', 'period', 
                  'status', 'is_closed', 'closed_at', 'closed_by', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at', 'closed_at', 'closed_by']


class AccountCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = AccountCategory
        fields = ['id', 'name', 'code', 'category_type', 'balance_direction', 
                  'description', 'sort', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class AccountSimpleSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    parent_name = serializers.CharField(source='parent.name', read_only=True)
    
    class Meta:
        model = Account
        fields = ['id', 'code', 'name', 'category', 'category_name', 'parent', 'parent_name',
                  'account_type', 'level', 'balance_direction', 'is_active']


class AccountSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    parent_name = serializers.CharField(source='parent.name', read_only=True)
    children = serializers.SerializerMethodField()
    
    class Meta:
        model = Account
        fields = ['id', 'parent', 'parent_name', 'category', 'category_name', 'code', 'name',
                  'account_type', 'level', 'balance_direction', 'description',
                  'is_bank_account', 'is_cash_account', 'is_customer_account',
                  'is_supplier_account', 'is_employee_account', 'is_project_account',
                  'is_department_account', 'is_quantity_account', 'unit', 'sort',
                  'is_active', 'children', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_children(self, obj):
        children = obj.children.filter(is_active=True).order_by('code')
        return AccountSimpleSerializer(children, many=True, context=self.context).data


class VoucherTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = VoucherType
        fields = ['id', 'name', 'code', 'prefix', 'description', 'sort', 
                  'is_active', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class VoucherEntrySerializer(serializers.ModelSerializer):
    account_code = serializers.CharField(source='account.code', read_only=True)
    account_name = serializers.CharField(source='account.name', read_only=True)
    
    class Meta:
        model = VoucherEntry
        fields = ['id', 'voucher', 'line_no', 'account', 'account_code', 'account_name',
                  'direction', 'description', 'amount', 'quantity', 'price',
                  'customer', 'supplier', 'employee', 'project', 'department',
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class VoucherEntryCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = VoucherEntry
        fields = ['line_no', 'account', 'direction', 'description', 'amount', 
                  'quantity', 'price', 'customer', 'supplier', 'employee', 
                  'project', 'department']


class VoucherSerializer(serializers.ModelSerializer):
    entries = VoucherEntrySerializer(many=True, read_only=True)
    period_name = serializers.CharField(source='period.name', read_only=True)
    voucher_type_name = serializers.CharField(source='voucher_type.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = Voucher
        fields = ['id', 'period', 'period_name', 'voucher_type', 'voucher_type_name',
                  'voucher_no', 'voucher_date', 'attachment_count', 'description',
                  'status', 'total_debit', 'total_credit',
                  'created_by', 'created_by_name', 'submitted_by', 'approved_by',
                  'posted_by', 'voided_by', 'submitted_at', 'approved_at', 'posted_at',
                  'voided_at', 'created_at', 'updated_at', 'entries']
        read_only_fields = ['id', 'voucher_no', 'created_at', 'updated_at', 
                           'submitted_at', 'approved_at', 'posted_at', 'voided_at']


class VoucherCreateSerializer(serializers.ModelSerializer):
    entries = VoucherEntryCreateSerializer(many=True, required=True)
    
    class Meta:
        model = Voucher
        fields = ['period', 'voucher_type', 'voucher_date', 'attachment_count', 
                  'description', 'entries']
    
    def create(self, validated_data):
        entries_data = validated_data.pop('entries')
        voucher = Voucher.objects.create(**validated_data)
        total_debit = 0
        total_credit = 0
        for entry_data in entries_data:
            entry = VoucherEntry.objects.create(voucher=voucher, **entry_data)
            if entry.direction == 'debit':
                total_debit += entry.amount
            else:
                total_credit += entry.amount
        voucher.total_debit = total_debit
        voucher.total_credit = total_credit
        voucher.save()
        return voucher


class AccountBalanceSerializer(serializers.ModelSerializer):
    account_code = serializers.CharField(source='account.code', read_only=True)
    account_name = serializers.CharField(source='account.name', read_only=True)
    period_name = serializers.CharField(source='period.name', read_only=True)
    
    class Meta:
        model = AccountBalance
        fields = ['id', 'period', 'period_name', 'account', 'account_code', 'account_name',
                  'beginning_debit', 'beginning_credit', 'current_debit', 'current_credit',
                  'year_debit', 'year_credit', 'ending_debit', 'ending_credit',
                  'beginning_quantity', 'current_quantity', 'year_quantity', 'ending_quantity',
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class CustomerReceivablePaymentSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = CustomerReceivablePayment
        fields = ['id', 'receivable', 'payment_no', 'payment_date', 'payment_method',
                  'amount', 'bank_account', 'bank_name', 'reference_no', 'description',
                  'voucher', 'created_by', 'created_by_name', 'created_at']
        read_only_fields = ['id', 'payment_no', 'created_at']


class CustomerReceivableSerializer(serializers.ModelSerializer):
    payments = CustomerReceivablePaymentSerializer(many=True, read_only=True)
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = CustomerReceivable
        fields = ['id', 'customer', 'customer_name', 'business_no', 'business_type',
                  'source_document', 'document_date', 'due_date', 'total_amount',
                  'received_amount', 'pending_amount', 'description', 'status',
                  'voucher', 'created_by', 'created_by_name', 'created_at', 'updated_at',
                  'payments']
        read_only_fields = ['id', 'business_no', 'received_amount', 'pending_amount',
                           'created_at', 'updated_at']


class SupplierPayablePaymentSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = SupplierPayablePayment
        fields = ['id', 'payable', 'payment_no', 'payment_date', 'payment_method',
                  'amount', 'bank_account', 'bank_name', 'reference_no', 'description',
                  'voucher', 'created_by', 'created_by_name', 'created_at']
        read_only_fields = ['id', 'payment_no', 'created_at']


class SupplierPayableSerializer(serializers.ModelSerializer):
    payments = SupplierPayablePaymentSerializer(many=True, read_only=True)
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = SupplierPayable
        fields = ['id', 'supplier', 'supplier_name', 'business_no', 'business_type',
                  'source_document', 'document_date', 'due_date', 'total_amount',
                  'paid_amount', 'pending_amount', 'description', 'status',
                  'voucher', 'created_by', 'created_by_name', 'created_at', 'updated_at',
                  'payments']
        read_only_fields = ['id', 'business_no', 'paid_amount', 'pending_amount',
                           'created_at', 'updated_at']


class FixedAssetCategorySerializer(serializers.ModelSerializer):
    parent_name = serializers.CharField(source='parent.name', read_only=True)
    children = serializers.SerializerMethodField()
    
    class Meta:
        model = FixedAssetCategory
        fields = ['id', 'parent', 'parent_name', 'name', 'code', 'description',
                  'default_useful_life', 'default_residual_rate', 'sort', 'is_active',
                  'children', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_children(self, obj):
        children = obj.children.filter(is_active=True).order_by('code')
        return FixedAssetCategorySimpleSerializer(children, many=True, context=self.context).data


class FixedAssetCategorySimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = FixedAssetCategory
        fields = ['id', 'name', 'code', 'is_active']


class FixedAssetSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = FixedAsset
        fields = ['id', 'category', 'category_name', 'asset_no', 'name', 'specification',
                  'unit', 'quantity', 'purchase_date', 'purchase_price', 'original_value',
                  'accumulated_depreciation', 'net_value', 'residual_value', 'useful_life',
                  'residual_rate', 'depreciation_method', 'depreciation_start_date',
                  'depreciation_end_date', 'location', 'department', 'employee',
                  'supplier', 'invoice_no', 'description', 'status', 'is_depreciating',
                  'voucher', 'created_by', 'created_by_name', 'created_at', 'updated_at']
        read_only_fields = ['id', 'asset_no', 'created_at', 'updated_at']


class DepreciationRecordSerializer(serializers.ModelSerializer):
    asset_name = serializers.CharField(source='asset.name', read_only=True)
    asset_no = serializers.CharField(source='asset.asset_no', read_only=True)
    period_name = serializers.CharField(source='period.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = DepreciationRecord
        fields = ['id', 'asset', 'asset_no', 'asset_name', 'period', 'period_name',
                  'depreciation_date', 'depreciation_amount', 'accumulated_depreciation_before',
                  'accumulated_depreciation_after', 'net_value_before', 'net_value_after',
                  'description', 'voucher', 'created_by', 'created_by_name', 'created_at']
        read_only_fields = ['id', 'created_at']


class CostCenterSerializer(serializers.ModelSerializer):
    parent_name = serializers.CharField(source='parent.name', read_only=True)
    department_name = serializers.CharField(source='department.name', read_only=True)
    children = serializers.SerializerMethodField()
    
    class Meta:
        model = CostCenter
        fields = ['id', 'parent', 'parent_name', 'code', 'name', 'description',
                  'department', 'department_name', 'sort', 'is_active', 'children',
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_children(self, obj):
        children = obj.children.filter(is_active=True).order_by('code')
        return CostCenterSimpleSerializer(children, many=True, context=self.context).data


class CostCenterSimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = CostCenter
        fields = ['id', 'code', 'name', 'is_active']


class CostCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = CostCategory
        fields = ['id', 'name', 'code', 'cost_type', 'description', 'sort',
                  'is_active', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class ProductionOrderCostSerializer(serializers.ModelSerializer):
    order_no = serializers.CharField(source='production_order.order_no', read_only=True)
    period_name = serializers.CharField(source='period.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = ProductionOrderCost
        fields = ['id', 'production_order', 'order_no', 'period', 'period_name',
                  'direct_material_cost', 'direct_labor_cost', 'manufacturing_overhead',
                  'total_cost', 'quantity_produced', 'unit_cost', 'description',
                  'created_by', 'created_by_name', 'created_at', 'updated_at']
        read_only_fields = ['id', 'total_cost', 'unit_cost', 'created_at', 'updated_at']


class BankAccountSerializer(serializers.ModelSerializer):
    account_name = serializers.CharField(source='account.name', read_only=True)
    department_name = serializers.CharField(source='department.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = BankAccount
        fields = ['id', 'bank_name', 'branch_name', 'account_name', 'account_no',
                  'account_type', 'currency', 'initial_balance', 'current_balance',
                  'account', 'account_name', 'department', 'department_name', 'description',
                  'is_active', 'is_default', 'created_by', 'created_by_name',
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'current_balance', 'created_at', 'updated_at']


class BankTransactionSerializer(serializers.ModelSerializer):
    bank_account_name = serializers.CharField(source='bank_account.account_name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = BankTransaction
        fields = ['id', 'bank_account', 'bank_account_name', 'transaction_no',
                  'transaction_date', 'transaction_type', 'amount', 'balance_before',
                  'balance_after', 'counterparty_name', 'counterparty_account',
                  'counterparty_bank', 'reference_no', 'description', 'voucher',
                  'is_reconciled', 'reconciled_at', 'created_by', 'created_by_name',
                  'created_at']
        read_only_fields = ['id', 'transaction_no', 'balance_before', 'balance_after',
                           'reconciled_at', 'created_at']


class FinancialReportTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinancialReportTemplate
        fields = ['id', 'name', 'code', 'report_type', 'description', 'is_active',
                  'is_default', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class FinancialReportItemSerializer(serializers.ModelSerializer):
    template_name = serializers.CharField(source='template.name', read_only=True)
    parent_name = serializers.CharField(source='parent.name', read_only=True)
    
    class Meta:
        model = FinancialReportItem
        fields = ['id', 'template', 'template_name', 'parent', 'parent_name', 'code',
                  'name', 'item_type', 'row_no', 'indent_level', 'formula', 'account_codes',
                  'is_visible', 'is_bold', 'is_italic', 'is_underline', 'description',
                  'sort', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class FinancialReportDataSerializer(serializers.ModelSerializer):
    item_name = serializers.CharField(source='report_item.name', read_only=True)
    item_code = serializers.CharField(source='report_item.code', read_only=True)
    
    class Meta:
        model = FinancialReportData
        fields = ['id', 'report', 'report_item', 'item_name', 'item_code',
                  'current_amount', 'year_amount', 'compare_amount', 'compare_year_amount',
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class FinancialReportSerializer(serializers.ModelSerializer):
    data = FinancialReportDataSerializer(many=True, read_only=True)
    template_name = serializers.CharField(source='template.name', read_only=True)
    period_name = serializers.CharField(source='period.name', read_only=True)
    compare_period_name = serializers.CharField(source='compare_period.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.username', read_only=True)
    
    class Meta:
        model = FinancialReport
        fields = ['id', 'template', 'template_name', 'period', 'period_name', 'report_no',
                  'report_name', 'start_date', 'end_date', 'is_compared', 'compare_period',
                  'compare_period_name', 'description', 'created_by', 'created_by_name',
                  'approved_by', 'approved_by_name', 'approved_at', 'created_at', 'updated_at',
                  'data']
        read_only_fields = ['id', 'report_no', 'approved_at', 'created_at', 'updated_at']
