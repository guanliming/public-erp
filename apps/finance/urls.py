from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    AccountingPeriodViewSet, AccountCategoryViewSet, AccountViewSet,
    VoucherTypeViewSet, VoucherViewSet, AccountBalanceViewSet,
    CustomerReceivableViewSet, CustomerReceivablePaymentViewSet,
    SupplierPayableViewSet, SupplierPayablePaymentViewSet,
    FixedAssetCategoryViewSet, FixedAssetViewSet, DepreciationRecordViewSet,
    CostCenterViewSet, CostCategoryViewSet, ProductionOrderCostViewSet,
    BankAccountViewSet, BankTransactionViewSet, FinancialReportTemplateViewSet,
    FinancialReportItemViewSet, FinancialReportViewSet, FinancialReportDataViewSet
)

router = DefaultRouter()
router.register(r'accounting-periods', AccountingPeriodViewSet, basename='accounting-period')
router.register(r'account-categories', AccountCategoryViewSet, basename='account-category')
router.register(r'accounts', AccountViewSet, basename='account')
router.register(r'voucher-types', VoucherTypeViewSet, basename='voucher-type')
router.register(r'vouchers', VoucherViewSet, basename='voucher')
router.register(r'account-balances', AccountBalanceViewSet, basename='account-balance')
router.register(r'customer-receivables', CustomerReceivableViewSet, basename='customer-receivable')
router.register(r'receivable-payments', CustomerReceivablePaymentViewSet, basename='receivable-payment')
router.register(r'supplier-payables', SupplierPayableViewSet, basename='supplier-payable')
router.register(r'payable-payments', SupplierPayablePaymentViewSet, basename='payable-payment')
router.register(r'fixed-asset-categories', FixedAssetCategoryViewSet, basename='fixed-asset-category')
router.register(r'fixed-assets', FixedAssetViewSet, basename='fixed-asset')
router.register(r'depreciation-records', DepreciationRecordViewSet, basename='depreciation-record')
router.register(r'cost-centers', CostCenterViewSet, basename='cost-center')
router.register(r'cost-categories', CostCategoryViewSet, basename='cost-category')
router.register(r'production-order-costs', ProductionOrderCostViewSet, basename='production-order-cost')
router.register(r'bank-accounts', BankAccountViewSet, basename='bank-account')
router.register(r'bank-transactions', BankTransactionViewSet, basename='bank-transaction')
router.register(r'report-templates', FinancialReportTemplateViewSet, basename='report-template')
router.register(r'report-items', FinancialReportItemViewSet, basename='report-item')
router.register(r'financial-reports', FinancialReportViewSet, basename='financial-report')
router.register(r'report-data', FinancialReportDataViewSet, basename='report-data')

urlpatterns = [
    path('', include(router.urls)),
]
