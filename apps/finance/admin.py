from django.contrib import admin
from .models import (
    AccountingPeriod, AccountCategory, Account, VoucherType, Voucher, VoucherEntry,
    AccountBalance, CustomerReceivable, CustomerReceivablePayment,
    SupplierPayable, SupplierPayablePayment, FixedAssetCategory, FixedAsset,
    DepreciationRecord, CostCenter, CostCategory, ProductionOrderCost,
    BankAccount, BankTransaction, FinancialReportTemplate, FinancialReportItem,
    FinancialReport, FinancialReportData
)


@admin.register(AccountingPeriod)
class AccountingPeriodAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'year', 'period', 'start_date', 'end_date', 'status', 'is_closed']
    list_filter = ['year', 'status', 'is_closed']
    search_fields = ['name']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 20


@admin.register(AccountCategory)
class AccountCategoryAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'code', 'category_type', 'balance_direction', 'sort', 'is_active']
    list_filter = ['category_type', 'balance_direction', 'is_active']
    search_fields = ['name', 'code']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 20


@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = ['id', 'code', 'name', 'category', 'account_type', 'level', 
                    'balance_direction', 'is_active']
    list_filter = ['account_type', 'level', 'balance_direction', 'is_active']
    search_fields = ['code', 'name']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 20


@admin.register(VoucherType)
class VoucherTypeAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'code', 'prefix', 'sort', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'code', 'prefix']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 20


class VoucherEntryInline(admin.TabularInline):
    model = VoucherEntry
    extra = 0
    fields = ['line_no', 'account', 'direction', 'description', 'amount', 'quantity', 'price']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Voucher)
class VoucherAdmin(admin.ModelAdmin):
    list_display = ['id', 'voucher_no', 'period', 'voucher_type', 'voucher_date', 
                    'total_debit', 'total_credit', 'status', 'created_by']
    list_filter = ['period', 'voucher_type', 'status', 'voucher_date']
    search_fields = ['voucher_no', 'description']
    readonly_fields = ['created_at', 'updated_at', 'submitted_at', 'approved_at', 'posted_at', 'voided_at']
    inlines = [VoucherEntryInline]
    list_per_page = 20


@admin.register(AccountBalance)
class AccountBalanceAdmin(admin.ModelAdmin):
    list_display = ['id', 'period', 'account', 'beginning_debit', 'beginning_credit',
                    'current_debit', 'current_credit', 'ending_debit', 'ending_credit']
    list_filter = ['period']
    search_fields = ['account__code', 'account__name']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 20


@admin.register(CustomerReceivable)
class CustomerReceivableAdmin(admin.ModelAdmin):
    list_display = ['id', 'business_no', 'customer', 'business_type', 'document_date',
                    'total_amount', 'received_amount', 'pending_amount', 'status']
    list_filter = ['status', 'business_type', 'document_date']
    search_fields = ['business_no', 'customer__name']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 20


@admin.register(CustomerReceivablePayment)
class CustomerReceivablePaymentAdmin(admin.ModelAdmin):
    list_display = ['id', 'payment_no', 'receivable', 'payment_date', 'payment_method', 'amount']
    list_filter = ['payment_method', 'payment_date']
    search_fields = ['payment_no', 'receivable__business_no']
    readonly_fields = ['created_at']
    list_per_page = 20


@admin.register(SupplierPayable)
class SupplierPayableAdmin(admin.ModelAdmin):
    list_display = ['id', 'business_no', 'supplier', 'business_type', 'document_date',
                    'total_amount', 'paid_amount', 'pending_amount', 'status']
    list_filter = ['status', 'business_type', 'document_date']
    search_fields = ['business_no', 'supplier__name']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 20


@admin.register(SupplierPayablePayment)
class SupplierPayablePaymentAdmin(admin.ModelAdmin):
    list_display = ['id', 'payment_no', 'payable', 'payment_date', 'payment_method', 'amount']
    list_filter = ['payment_method', 'payment_date']
    search_fields = ['payment_no', 'payable__business_no']
    readonly_fields = ['created_at']
    list_per_page = 20


@admin.register(FixedAssetCategory)
class FixedAssetCategoryAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'code', 'default_useful_life', 'default_residual_rate', 'sort', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'code']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 20


@admin.register(FixedAsset)
class FixedAssetAdmin(admin.ModelAdmin):
    list_display = ['id', 'asset_no', 'name', 'category', 'purchase_date', 'original_value',
                    'accumulated_depreciation', 'net_value', 'status', 'is_depreciating']
    list_filter = ['category', 'status', 'is_depreciating', 'purchase_date']
    search_fields = ['asset_no', 'name', 'specification']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 20


@admin.register(DepreciationRecord)
class DepreciationRecordAdmin(admin.ModelAdmin):
    list_display = ['id', 'asset', 'period', 'depreciation_date', 'depreciation_amount',
                    'accumulated_depreciation_before', 'accumulated_depreciation_after']
    list_filter = ['period', 'depreciation_date']
    search_fields = ['asset__asset_no', 'asset__name']
    readonly_fields = ['created_at']
    list_per_page = 20


@admin.register(CostCenter)
class CostCenterAdmin(admin.ModelAdmin):
    list_display = ['id', 'code', 'name', 'department', 'sort', 'is_active']
    list_filter = ['is_active', 'department']
    search_fields = ['code', 'name']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 20


@admin.register(CostCategory)
class CostCategoryAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'code', 'cost_type', 'sort', 'is_active']
    list_filter = ['cost_type', 'is_active']
    search_fields = ['name', 'code']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 20


@admin.register(ProductionOrderCost)
class ProductionOrderCostAdmin(admin.ModelAdmin):
    list_display = ['id', 'production_order', 'period', 'direct_material_cost',
                    'direct_labor_cost', 'manufacturing_overhead', 'total_cost', 'unit_cost']
    list_filter = ['period']
    search_fields = ['production_order__order_no']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 20


@admin.register(BankAccount)
class BankAccountAdmin(admin.ModelAdmin):
    list_display = ['id', 'bank_name', 'account_name', 'account_no', 'account_type',
                    'currency', 'current_balance', 'is_active', 'is_default']
    list_filter = ['account_type', 'currency', 'is_active', 'is_default']
    search_fields = ['bank_name', 'account_name', 'account_no']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 20


@admin.register(BankTransaction)
class BankTransactionAdmin(admin.ModelAdmin):
    list_display = ['id', 'transaction_no', 'bank_account', 'transaction_date',
                    'transaction_type', 'amount', 'is_reconciled']
    list_filter = ['transaction_type', 'is_reconciled', 'transaction_date']
    search_fields = ['transaction_no', 'counterparty_name', 'reference_no']
    readonly_fields = ['created_at', 'reconciled_at']
    list_per_page = 20


@admin.register(FinancialReportTemplate)
class FinancialReportTemplateAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'code', 'report_type', 'is_active', 'is_default']
    list_filter = ['report_type', 'is_active', 'is_default']
    search_fields = ['name', 'code']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 20


@admin.register(FinancialReportItem)
class FinancialReportItemAdmin(admin.ModelAdmin):
    list_display = ['id', 'template', 'code', 'name', 'item_type', 'row_no', 'is_visible']
    list_filter = ['template', 'item_type', 'is_visible']
    search_fields = ['code', 'name']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 20


@admin.register(FinancialReport)
class FinancialReportAdmin(admin.ModelAdmin):
    list_display = ['id', 'report_no', 'report_name', 'template', 'period', 'start_date', 'end_date']
    list_filter = ['template', 'period']
    search_fields = ['report_no', 'report_name']
    readonly_fields = ['created_at', 'updated_at', 'approved_at']
    list_per_page = 20


@admin.register(FinancialReportData)
class FinancialReportDataAdmin(admin.ModelAdmin):
    list_display = ['id', 'report', 'report_item', 'current_amount', 'year_amount']
    list_filter = ['report']
    search_fields = ['report_item__name']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 20
