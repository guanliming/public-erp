from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal


class AccountingPeriod(models.Model):
    """
    会计期间
    """
    STATUS_CHOICES = [
        ('active', '活动中'),
        ('closed', '已结账'),
        ('archived', '已归档'),
    ]
    
    name = models.CharField('期间名称', max_length=50)
    start_date = models.DateField('开始日期')
    end_date = models.DateField('结束日期')
    year = models.IntegerField('年度')
    period = models.IntegerField('期间(月)')
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='active')
    is_closed = models.BooleanField('是否结账', default=False)
    closed_at = models.DateTimeField('结账时间', null=True, blank=True)
    closed_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='closed_periods', verbose_name='结账人')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'fin_accounting_period'
        verbose_name = '会计期间'
        verbose_name_plural = verbose_name
        ordering = ['-year', '-period']
        unique_together = ['year', 'period']
    
    def __str__(self):
        return self.name


class AccountCategory(models.Model):
    """
    会计科目分类
    """
    CATEGORY_TYPE_CHOICES = [
        ('asset', '资产类'),
        ('liability', '负债类'),
        ('equity', '权益类'),
        ('cost', '成本类'),
        ('revenue', '收入类'),
        ('expense', '费用类'),
    ]
    
    name = models.CharField('分类名称', max_length=50)
    code = models.CharField('分类代码', max_length=20, unique=True)
    category_type = models.CharField('类型', max_length=20, choices=CATEGORY_TYPE_CHOICES)
    balance_direction = models.CharField('余额方向', max_length=10, choices=[
        ('debit', '借方'),
        ('credit', '贷方'),
    ])
    description = models.TextField('描述', blank=True, null=True)
    sort = models.IntegerField('排序', default=0)
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'fin_account_category'
        verbose_name = '科目分类'
        verbose_name_plural = verbose_name
        ordering = ['sort', 'code']
    
    def __str__(self):
        return self.name


class Account(models.Model):
    """
    会计科目
    """
    ACCOUNT_TYPE_CHOICES = [
        ('asset', '资产类'),
        ('liability', '负债类'),
        ('equity', '权益类'),
        ('cost', '成本类'),
        ('revenue', '收入类'),
        ('expense', '费用类'),
    ]
    
    LEVEL_CHOICES = [
        (1, '一级科目'),
        (2, '二级科目'),
        (3, '三级科目'),
        (4, '四级科目'),
    ]
    
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True,
                              related_name='children', verbose_name='上级科目')
    category = models.ForeignKey(AccountCategory, on_delete=models.PROTECT,
                                 related_name='accounts', verbose_name='科目分类')
    code = models.CharField('科目编码', max_length=30, unique=True)
    name = models.CharField('科目名称', max_length=100)
    account_type = models.CharField('科目类型', max_length=20, choices=ACCOUNT_TYPE_CHOICES)
    level = models.IntegerField('科目级别', choices=LEVEL_CHOICES, default=1)
    balance_direction = models.CharField('余额方向', max_length=10, choices=[
        ('debit', '借方'),
        ('credit', '贷方'),
    ])
    description = models.TextField('描述', blank=True, null=True)
    is_bank_account = models.BooleanField('是否银行科目', default=False)
    is_cash_account = models.BooleanField('是否现金科目', default=False)
    is_customer_account = models.BooleanField('是否客户往来', default=False)
    is_supplier_account = models.BooleanField('是否供应商往来', default=False)
    is_employee_account = models.BooleanField('是否个人往来', default=False)
    is_project_account = models.BooleanField('是否项目核算', default=False)
    is_department_account = models.BooleanField('是否部门核算', default=False)
    is_quantity_account = models.BooleanField('是否数量核算', default=False)
    unit = models.CharField('计量单位', max_length=30, blank=True, null=True)
    sort = models.IntegerField('排序', default=0)
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'fin_account'
        verbose_name = '会计科目'
        verbose_name_plural = verbose_name
        ordering = ['code', 'sort']
    
    def __str__(self):
        return f'{self.code} - {self.name}'


class VoucherType(models.Model):
    """
    凭证类型
    """
    name = models.CharField('凭证类型名称', max_length=50)
    code = models.CharField('凭证类型编码', max_length=20, unique=True)
    prefix = models.CharField('编号前缀', max_length=10, blank=True, null=True)
    description = models.TextField('描述', blank=True, null=True)
    sort = models.IntegerField('排序', default=0)
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'fin_voucher_type'
        verbose_name = '凭证类型'
        verbose_name_plural = verbose_name
        ordering = ['sort', 'code']
    
    def __str__(self):
        return self.name


class Voucher(models.Model):
    """
    记账凭证
    """
    STATUS_CHOICES = [
        ('draft', '草稿'),
        ('submitted', '已提交'),
        ('approved', '已审核'),
        ('posted', '已记账'),
        ('voided', '已作废'),
    ]
    
    period = models.ForeignKey(AccountingPeriod, on_delete=models.PROTECT,
                               related_name='vouchers', verbose_name='会计期间')
    voucher_type = models.ForeignKey(VoucherType, on_delete=models.PROTECT,
                                     related_name='vouchers', verbose_name='凭证类型')
    voucher_no = models.CharField('凭证编号', max_length=50, unique=True)
    voucher_date = models.DateField('凭证日期')
    attachment_count = models.IntegerField('附件数量', default=0)
    description = models.TextField('摘要', blank=True, null=True)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='draft')
    
    total_debit = models.DecimalField('借方合计', max_digits=18, decimal_places=2, default=0)
    total_credit = models.DecimalField('贷方合计', max_digits=18, decimal_places=2, default=0)
    
    created_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='created_vouchers', verbose_name='制单人')
    submitted_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name='submitted_vouchers', verbose_name='提交人')
    approved_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='approved_vouchers', verbose_name='审核人')
    posted_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='posted_vouchers', verbose_name='记账人')
    voided_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='voided_vouchers', verbose_name='作废人')
    
    submitted_at = models.DateTimeField('提交时间', null=True, blank=True)
    approved_at = models.DateTimeField('审核时间', null=True, blank=True)
    posted_at = models.DateTimeField('记账时间', null=True, blank=True)
    voided_at = models.DateTimeField('作废时间', null=True, blank=True)
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'fin_voucher'
        verbose_name = '记账凭证'
        verbose_name_plural = verbose_name
        ordering = ['-voucher_date', '-voucher_no']
    
    def __str__(self):
        return self.voucher_no


class VoucherEntry(models.Model):
    """
    凭证明细
    """
    DIRECTION_CHOICES = [
        ('debit', '借方'),
        ('credit', '贷方'),
    ]
    
    voucher = models.ForeignKey(Voucher, on_delete=models.CASCADE,
                                related_name='entries', verbose_name='凭证')
    account = models.ForeignKey(Account, on_delete=models.PROTECT,
                                related_name='voucher_entries', verbose_name='科目')
    line_no = models.IntegerField('行号')
    direction = models.CharField('方向', max_length=10, choices=DIRECTION_CHOICES)
    description = models.CharField('摘要', max_length=500, blank=True, null=True)
    amount = models.DecimalField('金额', max_digits=18, decimal_places=2, default=0)
    quantity = models.DecimalField('数量', max_digits=18, decimal_places=4, null=True, blank=True)
    price = models.DecimalField('单价', max_digits=18, decimal_places=6, null=True, blank=True)
    
    customer = models.ForeignKey('crm.Customer', on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='voucher_entries', verbose_name='客户')
    supplier = models.ForeignKey('supply_chain.Supplier', on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='voucher_entries', verbose_name='供应商')
    employee = models.ForeignKey('hr.Employee', on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='voucher_entries', verbose_name='员工')
    project = models.ForeignKey('project.Project', on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='voucher_entries', verbose_name='项目')
    department = models.ForeignKey('core.Department', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='voucher_entries', verbose_name='部门')
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'fin_voucher_entry'
        verbose_name = '凭证明细'
        verbose_name_plural = verbose_name
        ordering = ['line_no']
    
    def __str__(self):
        return f'{self.voucher.voucher_no} - {self.line_no}'


class AccountBalance(models.Model):
    """
    科目余额
    """
    period = models.ForeignKey(AccountingPeriod, on_delete=models.CASCADE,
                               related_name='account_balances', verbose_name='会计期间')
    account = models.ForeignKey(Account, on_delete=models.CASCADE,
                                related_name='balances', verbose_name='科目')
    
    beginning_debit = models.DecimalField('期初借方', max_digits=18, decimal_places=2, default=0)
    beginning_credit = models.DecimalField('期初贷方', max_digits=18, decimal_places=2, default=0)
    current_debit = models.DecimalField('本期借方', max_digits=18, decimal_places=2, default=0)
    current_credit = models.DecimalField('本期贷方', max_digits=18, decimal_places=2, default=0)
    year_debit = models.DecimalField('本年借方', max_digits=18, decimal_places=2, default=0)
    year_credit = models.DecimalField('本年贷方', max_digits=18, decimal_places=2, default=0)
    ending_debit = models.DecimalField('期末借方', max_digits=18, decimal_places=2, default=0)
    ending_credit = models.DecimalField('期末贷方', max_digits=18, decimal_places=2, default=0)
    
    beginning_quantity = models.DecimalField('期初数量', max_digits=18, decimal_places=4, default=0)
    current_quantity = models.DecimalField('本期数量', max_digits=18, decimal_places=4, default=0)
    year_quantity = models.DecimalField('本年数量', max_digits=18, decimal_places=4, default=0)
    ending_quantity = models.DecimalField('期末数量', max_digits=18, decimal_places=4, default=0)
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'fin_account_balance'
        verbose_name = '科目余额'
        verbose_name_plural = verbose_name
        ordering = ['period', 'account__code']
        unique_together = ['period', 'account']
    
    def __str__(self):
        return f'{self.period.name} - {self.account.name}'


class CustomerReceivable(models.Model):
    """
    应收账款
    """
    STATUS_CHOICES = [
        ('pending', '待收款'),
        ('partial', '部分收款'),
        ('completed', '已结清'),
        ('overdue', '已逾期'),
        ('bad_debt', '坏账'),
    ]
    
    customer = models.ForeignKey('crm.Customer', on_delete=models.PROTECT,
                                 related_name='receivables', verbose_name='客户')
    business_no = models.CharField('业务单号', max_length=50, unique=True)
    business_type = models.CharField('业务类型', max_length=50)
    source_document = models.CharField('来源单据', max_length=50, blank=True, null=True)
    document_date = models.DateField('单据日期')
    due_date = models.DateField('到期日期', null=True, blank=True)
    
    total_amount = models.DecimalField('应收总额', max_digits=18, decimal_places=2, default=0)
    received_amount = models.DecimalField('已收金额', max_digits=18, decimal_places=2, default=0)
    pending_amount = models.DecimalField('待收金额', max_digits=18, decimal_places=2, default=0)
    
    description = models.TextField('说明', blank=True, null=True)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='pending')
    
    voucher = models.ForeignKey(Voucher, on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='customer_receivables', verbose_name='关联凭证')
    
    created_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='created_receivables', verbose_name='创建人')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'fin_customer_receivable'
        verbose_name = '应收账款'
        verbose_name_plural = verbose_name
        ordering = ['-document_date', '-created_at']
    
    def __str__(self):
        return f'{self.business_no} - {self.customer.name}'


class CustomerReceivablePayment(models.Model):
    """
    应收账款收款记录
    """
    PAYMENT_METHOD_CHOICES = [
        ('cash', '现金'),
        ('bank', '银行转账'),
        ('check', '支票'),
        ('electronic', '电子支付'),
        ('other', '其他'),
    ]
    
    receivable = models.ForeignKey(CustomerReceivable, on_delete=models.CASCADE,
                                    related_name='payments', verbose_name='应收账款')
    payment_no = models.CharField('收款单号', max_length=50, unique=True)
    payment_date = models.DateField('收款日期')
    payment_method = models.CharField('收款方式', max_length=20, choices=PAYMENT_METHOD_CHOICES)
    amount = models.DecimalField('收款金额', max_digits=18, decimal_places=2, default=0)
    bank_account = models.CharField('银行账户', max_length=100, blank=True, null=True)
    bank_name = models.CharField('银行名称', max_length=100, blank=True, null=True)
    reference_no = models.CharField('参考号', max_length=50, blank=True, null=True)
    description = models.TextField('说明', blank=True, null=True)
    
    voucher = models.ForeignKey(Voucher, on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='receivable_payments', verbose_name='关联凭证')
    
    created_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='created_receivable_payments', verbose_name='创建人')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'fin_customer_receivable_payment'
        verbose_name = '应收账款收款记录'
        verbose_name_plural = verbose_name
        ordering = ['-payment_date', '-created_at']
    
    def __str__(self):
        return self.payment_no


class SupplierPayable(models.Model):
    """
    应付账款
    """
    STATUS_CHOICES = [
        ('pending', '待付款'),
        ('partial', '部分付款'),
        ('completed', '已结清'),
        ('overdue', '已逾期'),
    ]
    
    supplier = models.ForeignKey('supply_chain.Supplier', on_delete=models.PROTECT,
                                 related_name='payables', verbose_name='供应商')
    business_no = models.CharField('业务单号', max_length=50, unique=True)
    business_type = models.CharField('业务类型', max_length=50)
    source_document = models.CharField('来源单据', max_length=50, blank=True, null=True)
    document_date = models.DateField('单据日期')
    due_date = models.DateField('到期日期', null=True, blank=True)
    
    total_amount = models.DecimalField('应付总额', max_digits=18, decimal_places=2, default=0)
    paid_amount = models.DecimalField('已付金额', max_digits=18, decimal_places=2, default=0)
    pending_amount = models.DecimalField('待付金额', max_digits=18, decimal_places=2, default=0)
    
    description = models.TextField('说明', blank=True, null=True)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='pending')
    
    voucher = models.ForeignKey(Voucher, on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='supplier_payables', verbose_name='关联凭证')
    
    created_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='created_payables', verbose_name='创建人')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'fin_supplier_payable'
        verbose_name = '应付账款'
        verbose_name_plural = verbose_name
        ordering = ['-document_date', '-created_at']
    
    def __str__(self):
        return f'{self.business_no} - {self.supplier.name}'


class SupplierPayablePayment(models.Model):
    """
    应付账款付款记录
    """
    PAYMENT_METHOD_CHOICES = [
        ('cash', '现金'),
        ('bank', '银行转账'),
        ('check', '支票'),
        ('electronic', '电子支付'),
        ('other', '其他'),
    ]
    
    payable = models.ForeignKey(SupplierPayable, on_delete=models.CASCADE,
                                related_name='payments', verbose_name='应付账款')
    payment_no = models.CharField('付款单号', max_length=50, unique=True)
    payment_date = models.DateField('付款日期')
    payment_method = models.CharField('付款方式', max_length=20, choices=PAYMENT_METHOD_CHOICES)
    amount = models.DecimalField('付款金额', max_digits=18, decimal_places=2, default=0)
    bank_account = models.CharField('银行账户', max_length=100, blank=True, null=True)
    bank_name = models.CharField('银行名称', max_length=100, blank=True, null=True)
    reference_no = models.CharField('参考号', max_length=50, blank=True, null=True)
    description = models.TextField('说明', blank=True, null=True)
    
    voucher = models.ForeignKey(Voucher, on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='payable_payments', verbose_name='关联凭证')
    
    created_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='created_payable_payments', verbose_name='创建人')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'fin_supplier_payable_payment'
        verbose_name = '应付账款付款记录'
        verbose_name_plural = verbose_name
        ordering = ['-payment_date', '-created_at']
    
    def __str__(self):
        return self.payment_no


class FixedAssetCategory(models.Model):
    """
    固定资产分类
    """
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True,
                              related_name='children', verbose_name='上级分类')
    name = models.CharField('分类名称', max_length=100)
    code = models.CharField('分类编码', max_length=30, unique=True)
    description = models.TextField('描述', blank=True, null=True)
    default_useful_life = models.IntegerField('默认使用年限(月)', default=360)
    default_residual_rate = models.DecimalField('默认残值率(%)', max_digits=5, decimal_places=2, default=5,
                                                 validators=[MinValueValidator(0), MaxValueValidator(100)])
    sort = models.IntegerField('排序', default=0)
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'fin_fixed_asset_category'
        verbose_name = '固定资产分类'
        verbose_name_plural = verbose_name
        ordering = ['code', 'sort']
    
    def __str__(self):
        return self.name


class FixedAsset(models.Model):
    """
    固定资产
    """
    STATUS_CHOICES = [
        ('in_use', '使用中'),
        ('idle', '闲置'),
        ('rented', '出租'),
        ('disposed', '已处置'),
        ('scrapped', '已报废'),
    ]
    
    DEPRECIATION_METHOD_CHOICES = [
        ('straight_line', '平均年限法'),
        ('double_declining', '双倍余额递减法'),
        ('sum_of_years', '年数总和法'),
        ('units_of_production', '工作量法'),
    ]
    
    category = models.ForeignKey(FixedAssetCategory, on_delete=models.PROTECT,
                                 related_name='assets', verbose_name='资产分类')
    asset_no = models.CharField('资产编号', max_length=50, unique=True)
    name = models.CharField('资产名称', max_length=200)
    specification = models.CharField('规格型号', max_length=200, blank=True, null=True)
    unit = models.CharField('计量单位', max_length=30, default='台')
    quantity = models.IntegerField('数量', default=1)
    
    purchase_date = models.DateField('购入日期')
    purchase_price = models.DecimalField('购入价值', max_digits=18, decimal_places=2, default=0)
    original_value = models.DecimalField('原值', max_digits=18, decimal_places=2, default=0)
    accumulated_depreciation = models.DecimalField('累计折旧', max_digits=18, decimal_places=2, default=0)
    net_value = models.DecimalField('净值', max_digits=18, decimal_places=2, default=0)
    residual_value = models.DecimalField('残值', max_digits=18, decimal_places=2, default=0)
    
    useful_life = models.IntegerField('使用年限(月)', default=360)
    residual_rate = models.DecimalField('残值率(%)', max_digits=5, decimal_places=2, default=5,
                                        validators=[MinValueValidator(0), MaxValueValidator(100)])
    depreciation_method = models.CharField('折旧方法', max_length=30, choices=DEPRECIATION_METHOD_CHOICES,
                                           default='straight_line')
    depreciation_start_date = models.DateField('开始折旧日期', null=True, blank=True)
    depreciation_end_date = models.DateField('折旧结束日期', null=True, blank=True)
    
    location = models.CharField('存放地点', max_length=200, blank=True, null=True)
    department = models.ForeignKey('core.Department', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='fixed_assets', verbose_name='使用部门')
    employee = models.ForeignKey('hr.Employee', on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='fixed_assets', verbose_name='使用人')
    
    supplier = models.ForeignKey('supply_chain.Supplier', on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='fixed_assets', verbose_name='供应商')
    invoice_no = models.CharField('发票号', max_length=50, blank=True, null=True)
    
    description = models.TextField('备注', blank=True, null=True)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='in_use')
    is_depreciating = models.BooleanField('是否计提折旧', default=True)
    
    voucher = models.ForeignKey(Voucher, on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='fixed_assets', verbose_name='关联凭证')
    
    created_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='created_fixed_assets', verbose_name='创建人')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'fin_fixed_asset'
        verbose_name = '固定资产'
        verbose_name_plural = verbose_name
        ordering = ['-purchase_date', 'asset_no']
    
    def __str__(self):
        return f'{self.asset_no} - {self.name}'


class DepreciationRecord(models.Model):
    """
    折旧记录
    """
    asset = models.ForeignKey(FixedAsset, on_delete=models.CASCADE,
                              related_name='depreciation_records', verbose_name='固定资产')
    period = models.ForeignKey(AccountingPeriod, on_delete=models.PROTECT,
                               related_name='depreciation_records', verbose_name='会计期间')
    depreciation_date = models.DateField('折旧日期')
    depreciation_amount = models.DecimalField('折旧金额', max_digits=18, decimal_places=2, default=0)
    accumulated_depreciation_before = models.DecimalField('折旧前累计折旧', max_digits=18, decimal_places=2, default=0)
    accumulated_depreciation_after = models.DecimalField('折旧后累计折旧', max_digits=18, decimal_places=2, default=0)
    net_value_before = models.DecimalField('折旧前净值', max_digits=18, decimal_places=2, default=0)
    net_value_after = models.DecimalField('折旧后净值', max_digits=18, decimal_places=2, default=0)
    
    description = models.TextField('说明', blank=True, null=True)
    
    voucher = models.ForeignKey(Voucher, on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='depreciation_records', verbose_name='关联凭证')
    
    created_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='created_depreciation_records', verbose_name='创建人')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'fin_depreciation_record'
        verbose_name = '折旧记录'
        verbose_name_plural = verbose_name
        ordering = ['-depreciation_date', '-created_at']
        unique_together = ['asset', 'period']
    
    def __str__(self):
        return f'{self.asset.asset_no} - {self.period.name}'


class CostCenter(models.Model):
    """
    成本中心
    """
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True,
                              related_name='children', verbose_name='上级成本中心')
    code = models.CharField('成本中心编码', max_length=30, unique=True)
    name = models.CharField('成本中心名称', max_length=100)
    description = models.TextField('描述', blank=True, null=True)
    department = models.ForeignKey('core.Department', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='cost_centers', verbose_name='关联部门')
    sort = models.IntegerField('排序', default=0)
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'fin_cost_center'
        verbose_name = '成本中心'
        verbose_name_plural = verbose_name
        ordering = ['code', 'sort']
    
    def __str__(self):
        return f'{self.code} - {self.name}'


class CostCategory(models.Model):
    """
    成本分类
    """
    COST_TYPE_CHOICES = [
        ('direct_material', '直接材料'),
        ('direct_labor', '直接人工'),
        ('manufacturing_overhead', '制造费用'),
        ('other', '其他成本'),
    ]
    
    name = models.CharField('成本分类名称', max_length=100)
    code = models.CharField('成本分类编码', max_length=30, unique=True)
    cost_type = models.CharField('成本类型', max_length=30, choices=COST_TYPE_CHOICES)
    description = models.TextField('描述', blank=True, null=True)
    sort = models.IntegerField('排序', default=0)
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'fin_cost_category'
        verbose_name = '成本分类'
        verbose_name_plural = verbose_name
        ordering = ['sort', 'code']
    
    def __str__(self):
        return self.name


class ProductionOrderCost(models.Model):
    """
    生产订单成本
    """
    production_order = models.ForeignKey('production.ProductionOrder', on_delete=models.PROTECT,
                                          related_name='costs', verbose_name='生产订单')
    period = models.ForeignKey(AccountingPeriod, on_delete=models.PROTECT,
                               related_name='production_order_costs', verbose_name='会计期间')
    
    direct_material_cost = models.DecimalField('直接材料成本', max_digits=18, decimal_places=2, default=0)
    direct_labor_cost = models.DecimalField('直接人工成本', max_digits=18, decimal_places=2, default=0)
    manufacturing_overhead = models.DecimalField('制造费用', max_digits=18, decimal_places=2, default=0)
    total_cost = models.DecimalField('总成本', max_digits=18, decimal_places=2, default=0)
    
    quantity_produced = models.DecimalField('完工数量', max_digits=18, decimal_places=4, default=0)
    unit_cost = models.DecimalField('单位成本', max_digits=18, decimal_places=6, default=0)
    
    description = models.TextField('说明', blank=True, null=True)
    
    created_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='created_production_order_costs', verbose_name='创建人')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'fin_production_order_cost'
        verbose_name = '生产订单成本'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return f'{self.production_order.order_no} - 成本核算'


class BankAccount(models.Model):
    """
    银行账户
    """
    ACCOUNT_TYPE_CHOICES = [
        ('basic', '基本账户'),
        ('general', '一般账户'),
        ('special', '专用账户'),
        ('temporary', '临时账户'),
    ]
    
    bank_name = models.CharField('银行名称', max_length=100)
    branch_name = models.CharField('分行名称', max_length=100, blank=True, null=True)
    account_name = models.CharField('账户名称', max_length=100)
    account_no = models.CharField('银行账号', max_length=50, unique=True)
    account_type = models.CharField('账户类型', max_length=20, choices=ACCOUNT_TYPE_CHOICES, default='basic')
    currency = models.CharField('币种', max_length=10, default='CNY')
    initial_balance = models.DecimalField('初始余额', max_digits=18, decimal_places=2, default=0)
    current_balance = models.DecimalField('当前余额', max_digits=18, decimal_places=2, default=0)
    
    account = models.ForeignKey(Account, on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='bank_accounts', verbose_name='关联科目')
    department = models.ForeignKey('core.Department', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='bank_accounts', verbose_name='管理部门')
    
    description = models.TextField('说明', blank=True, null=True)
    is_active = models.BooleanField('是否启用', default=True)
    is_default = models.BooleanField('是否默认账户', default=False)
    
    created_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='created_bank_accounts', verbose_name='创建人')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'fin_bank_account'
        verbose_name = '银行账户'
        verbose_name_plural = verbose_name
        ordering = ['-is_default', '-created_at']
    
    def __str__(self):
        return f'{self.bank_name} - {self.account_no}'


class BankTransaction(models.Model):
    """
    银行交易记录
    """
    TRANSACTION_TYPE_CHOICES = [
        ('income', '收入'),
        ('expense', '支出'),
        ('transfer', '转账'),
    ]
    
    bank_account = models.ForeignKey(BankAccount, on_delete=models.PROTECT,
                                      related_name='transactions', verbose_name='银行账户')
    transaction_no = models.CharField('交易单号', max_length=50, unique=True)
    transaction_date = models.DateField('交易日期')
    transaction_type = models.CharField('交易类型', max_length=20, choices=TRANSACTION_TYPE_CHOICES)
    
    amount = models.DecimalField('交易金额', max_digits=18, decimal_places=2, default=0)
    balance_before = models.DecimalField('交易前余额', max_digits=18, decimal_places=2, default=0)
    balance_after = models.DecimalField('交易后余额', max_digits=18, decimal_places=2, default=0)
    
    counterparty_name = models.CharField('对方名称', max_length=200, blank=True, null=True)
    counterparty_account = models.CharField('对方账号', max_length=50, blank=True, null=True)
    counterparty_bank = models.CharField('对方银行', max_length=100, blank=True, null=True)
    
    reference_no = models.CharField('参考号', max_length=50, blank=True, null=True)
    description = models.TextField('交易摘要', blank=True, null=True)
    
    voucher = models.ForeignKey(Voucher, on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='bank_transactions', verbose_name='关联凭证')
    
    is_reconciled = models.BooleanField('是否对账', default=False)
    reconciled_at = models.DateTimeField('对账时间', null=True, blank=True)
    
    created_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='created_bank_transactions', verbose_name='创建人')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'fin_bank_transaction'
        verbose_name = '银行交易记录'
        verbose_name_plural = verbose_name
        ordering = ['-transaction_date', '-created_at']
    
    def __str__(self):
        return self.transaction_no


class FinancialReportTemplate(models.Model):
    """
    财务报表模板
    """
    REPORT_TYPE_CHOICES = [
        ('balance_sheet', '资产负债表'),
        ('income_statement', '利润表'),
        ('cash_flow', '现金流量表'),
        ('custom', '自定义报表'),
    ]
    
    name = models.CharField('模板名称', max_length=100)
    code = models.CharField('模板编码', max_length=30, unique=True)
    report_type = models.CharField('报表类型', max_length=30, choices=REPORT_TYPE_CHOICES, default='custom')
    description = models.TextField('描述', blank=True, null=True)
    is_active = models.BooleanField('是否启用', default=True)
    is_default = models.BooleanField('是否默认', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'fin_financial_report_template'
        verbose_name = '财务报表模板'
        verbose_name_plural = verbose_name
        ordering = ['report_type', 'code']
    
    def __str__(self):
        return self.name


class FinancialReportItem(models.Model):
    """
    财务报表项目
    """
    ITEM_TYPE_CHOICES = [
        ('title', '标题'),
        ('item', '项目'),
        ('total', '合计'),
        ('subtotal', '小计'),
    ]
    
    template = models.ForeignKey(FinancialReportTemplate, on_delete=models.CASCADE,
                                  related_name='items', verbose_name='报表模板')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True,
                              related_name='children', verbose_name='上级项目')
    code = models.CharField('项目编码', max_length=30)
    name = models.CharField('项目名称', max_length=100)
    item_type = models.CharField('项目类型', max_length=20, choices=ITEM_TYPE_CHOICES, default='item')
    
    row_no = models.IntegerField('行号')
    indent_level = models.IntegerField('缩进级别', default=0)
    
    formula = models.TextField('计算公式', blank=True, null=True)
    account_codes = models.TextField('关联科目编码', blank=True, null=True,
                                      help_text='多个科目用逗号分隔，支持范围如:1001-1099')
    
    is_visible = models.BooleanField('是否显示', default=True)
    is_bold = models.BooleanField('是否加粗', default=False)
    is_italic = models.BooleanField('是否斜体', default=False)
    is_underline = models.BooleanField('是否下划线', default=False)
    
    description = models.TextField('说明', blank=True, null=True)
    sort = models.IntegerField('排序', default=0)
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'fin_financial_report_item'
        verbose_name = '财务报表项目'
        verbose_name_plural = verbose_name
        ordering = ['template', 'row_no', 'sort']
        unique_together = ['template', 'code']
    
    def __str__(self):
        return f'{self.template.name} - {self.name}'


class FinancialReport(models.Model):
    """
    财务报表
    """
    template = models.ForeignKey(FinancialReportTemplate, on_delete=models.PROTECT,
                                  related_name='reports', verbose_name='报表模板')
    period = models.ForeignKey(AccountingPeriod, on_delete=models.PROTECT,
                               related_name='financial_reports', verbose_name='会计期间')
    report_no = models.CharField('报表编号', max_length=50, unique=True)
    report_name = models.CharField('报表名称', max_length=200)
    start_date = models.DateField('开始日期')
    end_date = models.DateField('结束日期')
    
    is_compared = models.BooleanField('是否对比', default=False)
    compare_period = models.ForeignKey(AccountingPeriod, on_delete=models.SET_NULL, null=True, blank=True,
                                        related_name='compare_reports', verbose_name='对比期间')
    
    description = models.TextField('说明', blank=True, null=True)
    
    created_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='created_financial_reports', verbose_name='创建人')
    approved_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='approved_financial_reports', verbose_name='审核人')
    approved_at = models.DateTimeField('审核时间', null=True, blank=True)
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'fin_financial_report'
        verbose_name = '财务报表'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return self.report_name


class FinancialReportData(models.Model):
    """
    财务报表数据
    """
    report = models.ForeignKey(FinancialReport, on_delete=models.CASCADE,
                                related_name='data', verbose_name='财务报表')
    report_item = models.ForeignKey(FinancialReportItem, on_delete=models.CASCADE,
                                     related_name='report_data', verbose_name='报表项目')
    
    current_amount = models.DecimalField('本期金额', max_digits=18, decimal_places=2, default=0)
    year_amount = models.DecimalField('本年累计', max_digits=18, decimal_places=2, default=0)
    compare_amount = models.DecimalField('对比金额', max_digits=18, decimal_places=2, default=0)
    compare_year_amount = models.DecimalField('对比本年累计', max_digits=18, decimal_places=2, default=0)
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'fin_financial_report_data'
        verbose_name = '财务报表数据'
        verbose_name_plural = verbose_name
        ordering = ['report_item__row_no']
        unique_together = ['report', 'report_item']
    
    def __str__(self):
        return f'{self.report.report_name} - {self.report_item.name}'
