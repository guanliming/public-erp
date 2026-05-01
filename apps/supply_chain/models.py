from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal


class Supplier(models.Model):
    """
    供应商
    """
    TYPE_CHOICES = [
        ('manufacturer', '制造商'),
        ('distributor', '经销商'),
        ('agent', '代理商'),
        ('retailer', '零售商'),
        ('other', '其他'),
    ]
    
    STATUS_CHOICES = [
        ('active', '活跃'),
        ('inactive', '不活跃'),
        ('blacklisted', '黑名单'),
    ]
    
    code = models.CharField('供应商编码', max_length=50, unique=True)
    name = models.CharField('供应商名称', max_length=200)
    short_name = models.CharField('供应商简称', max_length=100, blank=True, null=True)
    supplier_type = models.CharField('供应商类型', max_length=20, choices=TYPE_CHOICES, default='manufacturer')
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='active')
    
    contact_person = models.CharField('联系人', max_length=100, blank=True, null=True)
    phone = models.CharField('联系电话', max_length=50, blank=True, null=True)
    mobile = models.CharField('手机号', max_length=11, blank=True, null=True)
    email = models.EmailField('邮箱', blank=True, null=True)
    fax = models.CharField('传真', max_length=50, blank=True, null=True)
    
    country = models.CharField('国家', max_length=100, blank=True, null=True)
    province = models.CharField('省份', max_length=100, blank=True, null=True)
    city = models.CharField('城市', max_length=100, blank=True, null=True)
    address = models.CharField('详细地址', max_length=500, blank=True, null=True)
    zip_code = models.CharField('邮编', max_length=20, blank=True, null=True)
    
    tax_no = models.CharField('税号', max_length=50, blank=True, null=True)
    bank_name = models.CharField('开户银行', max_length=100, blank=True, null=True)
    bank_account = models.CharField('银行账号', max_length=50, blank=True, null=True)
    
    credit_limit = models.DecimalField('信用额度', max_digits=18, decimal_places=2, default=0)
    credit_days = models.IntegerField('信用天数', default=30)
    discount_rate = models.DecimalField('折扣率(%)', max_digits=5, decimal_places=2, default=0)
    
    rating = models.CharField('供应商评级', max_length=20, blank=True, null=True)
    quality_rating = models.DecimalField('质量评分', max_digits=3, decimal_places=1, default=5.0)
    delivery_rating = models.DecimalField('交货评分', max_digits=3, decimal_places=1, default=5.0)
    
    description = models.TextField('备注', blank=True, null=True)
    
    is_deleted = models.BooleanField('是否删除', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'scm_supplier'
        verbose_name = '供应商'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name


class ProductCategory(models.Model):
    """
    产品分类
    """
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True,
                              related_name='children', verbose_name='上级分类')
    code = models.CharField('分类编码', max_length=30, unique=True)
    name = models.CharField('分类名称', max_length=100)
    description = models.TextField('描述', blank=True, null=True)
    sort = models.IntegerField('排序', default=0)
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'scm_product_category'
        verbose_name = '产品分类'
        verbose_name_plural = verbose_name
        ordering = ['sort', 'code']
    
    def __str__(self):
        return self.name


class Product(models.Model):
    """
    产品/物料主数据
    """
    TYPE_CHOICES = [
        ('finished', '产成品'),
        ('semi_finished', '半成品'),
        ('raw_material', '原材料'),
        ('service', '服务'),
        ('other', '其他'),
    ]
    
    STATUS_CHOICES = [
        ('active', '启用'),
        ('inactive', '禁用'),
        ('obsolete', '淘汰'),
    ]
    
    code = models.CharField('产品编码', max_length=50, unique=True)
    name = models.CharField('产品名称', max_length=200)
    short_name = models.CharField('产品简称', max_length=100, blank=True, null=True)
    specification = models.CharField('规格型号', max_length=200, blank=True, null=True)
    category = models.ForeignKey(ProductCategory, on_delete=models.PROTECT,
                                 related_name='products', verbose_name='产品分类', null=True, blank=True)
    product_type = models.CharField('产品类型', max_length=20, choices=TYPE_CHOICES, default='finished')
    
    unit = models.CharField('基本单位', max_length=30, default='个')
    auxiliary_unit = models.CharField('辅助单位', max_length=30, blank=True, null=True)
    conversion_factor = models.DecimalField('换算系数', max_digits=10, decimal_places=4, default=1)
    
    brand = models.CharField('品牌', max_length=100, blank=True, null=True)
    origin = models.CharField('产地', max_length=100, blank=True, null=True)
    weight = models.DecimalField('重量(kg)', max_digits=10, decimal_places=3, default=0, blank=True, null=True)
    volume = models.DecimalField('体积(m³)', max_digits=10, decimal_places=3, default=0, blank=True, null=True)
    
    purchase_price = models.DecimalField('采购价', max_digits=18, decimal_places=2, default=0)
    sales_price = models.DecimalField('销售价', max_digits=18, decimal_places=2, default=0)
    cost_price = models.DecimalField('成本价', max_digits=18, decimal_places=2, default=0)
    last_purchase_price = models.DecimalField('最近采购价', max_digits=18, decimal_places=2, default=0, blank=True, null=True)
    
    safety_stock = models.DecimalField('安全库存', max_digits=18, decimal_places=4, default=0)
    minimum_order_qty = models.DecimalField('最小采购量', max_digits=18, decimal_places=4, default=0)
    maximum_order_qty = models.DecimalField('最大采购量', max_digits=18, decimal_places=4, default=0, blank=True, null=True)
    lead_time = models.IntegerField('交货周期(天)', default=0, blank=True, null=True)
    
    is_batch_managed = models.BooleanField('是否批次管理', default=False)
    is_serial_managed = models.BooleanField('是否序列号管理', default=False)
    is_expiry_managed = models.BooleanField('是否有效期管理', default=False)
    shelf_life = models.IntegerField('保质期(天)', default=0, blank=True, null=True)
    
    default_warehouse = models.ForeignKey('Warehouse', on_delete=models.SET_NULL, null=True, blank=True,
                                          related_name='default_products', verbose_name='默认仓库')
    default_location = models.ForeignKey('WarehouseLocation', on_delete=models.SET_NULL, null=True, blank=True,
                                          related_name='default_products', verbose_name='默认库位')
    
    default_supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True, blank=True,
                                          related_name='products', verbose_name='默认供应商')
    
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='active')
    description = models.TextField('备注', blank=True, null=True)
    
    is_deleted = models.BooleanField('是否删除', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'scm_product'
        verbose_name = '产品'
        verbose_name_plural = verbose_name
        ordering = ['code']
    
    def __str__(self):
        return f'{self.code} - {self.name}'


class SupplierEvaluation(models.Model):
    """
    供应商评估
    """
    EVALUATION_TYPE_CHOICES = [
        ('regular', '定期评估'),
        ('exception', '异常评估'),
        ('new_supplier', '新供应商评估'),
        ('annual', '年度评估'),
    ]
    
    RESULT_CHOICES = [
        ('excellent', '优秀'),
        ('good', '良好'),
        ('qualified', '合格'),
        ('needs_improvement', '需改进'),
        ('unqualified', '不合格'),
    ]
    
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE,
                                  related_name='evaluations', verbose_name='供应商')
    evaluation_no = models.CharField('评估单号', max_length=50, unique=True)
    evaluation_type = models.CharField('评估类型', max_length=20, choices=EVALUATION_TYPE_CHOICES, default='regular')
    evaluation_date = models.DateField('评估日期')
    
    quality_score = models.DecimalField('质量评分', max_digits=5, decimal_places=2, default=0,
                                         validators=[MinValueValidator(0), MaxValueValidator(100)])
    delivery_score = models.DecimalField('交货评分', max_digits=5, decimal_places=2, default=0,
                                          validators=[MinValueValidator(0), MaxValueValidator(100)])
    price_score = models.DecimalField('价格评分', max_digits=5, decimal_places=2, default=0,
                                       validators=[MinValueValidator(0), MaxValueValidator(100)])
    service_score = models.DecimalField('服务评分', max_digits=5, decimal_places=2, default=0,
                                         validators=[MinValueValidator(0), MaxValueValidator(100)])
    
    quality_weight = models.DecimalField('质量权重', max_digits=5, decimal_places=2, default=40,
                                          validators=[MinValueValidator(0), MaxValueValidator(100)])
    delivery_weight = models.DecimalField('交货权重', max_digits=5, decimal_places=2, default=25,
                                           validators=[MinValueValidator(0), MaxValueValidator(100)])
    price_weight = models.DecimalField('价格权重', max_digits=5, decimal_places=2, default=20,
                                        validators=[MinValueValidator(0), MaxValueValidator(100)])
    service_weight = models.DecimalField('服务权重', max_digits=5, decimal_places=2, default=15,
                                          validators=[MinValueValidator(0), MaxValueValidator(100)])
    
    total_score = models.DecimalField('综合评分', max_digits=5, decimal_places=2, default=0)
    result = models.CharField('评估结果', max_length=20, choices=RESULT_CHOICES, default='qualified')
    
    evaluator = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='supplier_evaluations', verbose_name='评估人')
    description = models.TextField('评估说明', blank=True, null=True)
    improvement_suggestions = models.TextField('改进建议', blank=True, null=True)
    
    is_deleted = models.BooleanField('是否删除', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'scm_supplier_evaluation'
        verbose_name = '供应商评估'
        verbose_name_plural = verbose_name
        ordering = ['-evaluation_date', '-created_at']
    
    def __str__(self):
        return f'{self.evaluation_no} - {self.supplier.name}'
    
    def save(self, *args, **kwargs):
        self.total_score = (
            self.quality_score * self.quality_weight / 100 +
            self.delivery_score * self.delivery_weight / 100 +
            self.price_score * self.price_weight / 100 +
            self.service_score * self.service_weight / 100
        )
        
        if self.total_score >= 90:
            self.result = 'excellent'
        elif self.total_score >= 80:
            self.result = 'good'
        elif self.total_score >= 70:
            self.result = 'qualified'
        elif self.total_score >= 60:
            self.result = 'needs_improvement'
        else:
            self.result = 'unqualified'
        
        super().save(*args, **kwargs)


class PurchaseRequisition(models.Model):
    """
    采购申请单
    """
    STATUS_CHOICES = [
        ('draft', '草稿'),
        ('submitted', '已提交'),
        ('approved', '已批准'),
        ('rejected', '已驳回'),
        ('closed', '已关闭'),
        ('cancelled', '已取消'),
    ]
    
    requisition_no = models.CharField('申请单号', max_length=50, unique=True)
    subject = models.CharField('申请主题', max_length=200)
    
    department = models.ForeignKey('core.Department', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='purchase_requisitions', verbose_name='申请部门')
    requester = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='purchase_requisitions', verbose_name='申请人')
    
    required_date = models.DateField('需求日期', null=True, blank=True)
    urgent_level = models.CharField('紧急程度', max_length=20, choices=[
        ('normal', '正常'),
        ('urgent', '紧急'),
        ('very_urgent', '非常紧急'),
    ], default='normal')
    
    total_amount = models.DecimalField('总金额', max_digits=18, decimal_places=2, default=0)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='draft')
    
    description = models.TextField('备注', blank=True, null=True)
    
    approved_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name='approved_requisitions', verbose_name='批准人')
    approved_at = models.DateTimeField('批准时间', null=True, blank=True)
    approval_comment = models.TextField('审批意见', blank=True, null=True)
    
    is_deleted = models.BooleanField('是否删除', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'scm_purchase_requisition'
        verbose_name = '采购申请单'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return self.requisition_no


class PurchaseRequisitionItem(models.Model):
    """
    采购申请单明细
    """
    requisition = models.ForeignKey(PurchaseRequisition, on_delete=models.CASCADE,
                                     related_name='items', verbose_name='采购申请单')
    line_no = models.IntegerField('行号')
    product = models.ForeignKey(Product, on_delete=models.PROTECT,
                                related_name='requisition_items', verbose_name='产品')
    description = models.CharField('描述', max_length=500, blank=True, null=True)
    
    quantity = models.DecimalField('申请数量', max_digits=18, decimal_places=4, default=0)
    unit = models.CharField('单位', max_length=30, default='个')
    unit_price = models.DecimalField('预估单价', max_digits=18, decimal_places=2, default=0)
    amount = models.DecimalField('金额', max_digits=18, decimal_places=2, default=0)
    
    required_date = models.DateField('需求日期', null=True, blank=True)
    remark = models.CharField('备注', max_length=500, blank=True, null=True)
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'scm_purchase_requisition_item'
        verbose_name = '采购申请单明细'
        verbose_name_plural = verbose_name
        ordering = ['line_no']
        unique_together = ['requisition', 'line_no']
    
    def __str__(self):
        return f'{self.requisition.requisition_no} - {self.line_no}'


class PurchaseOrder(models.Model):
    """
    采购订单
    """
    STATUS_CHOICES = [
        ('draft', '草稿'),
        ('submitted', '已提交'),
        ('approved', '已批准'),
        ('sent', '已发送'),
        ('confirmed', '已确认'),
        ('partial_received', '部分入库'),
        ('received', '全部入库'),
        ('closed', '已关闭'),
        ('cancelled', '已取消'),
    ]
    
    order_no = models.CharField('采购单号', max_length=50, unique=True)
    subject = models.CharField('订单主题', max_length=200)
    
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT,
                                 related_name='purchase_orders', verbose_name='供应商')
    supplier_contact = models.CharField('供应商联系人', max_length=100, blank=True, null=True)
    supplier_phone = models.CharField('供应商电话', max_length=50, blank=True, null=True)
    
    requisition = models.ForeignKey(PurchaseRequisition, on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name='purchase_orders', verbose_name='关联采购申请')
    
    order_date = models.DateField('订单日期')
    delivery_date = models.DateField('要求交货日期', null=True, blank=True)
    actual_delivery_date = models.DateField('实际交货日期', null=True, blank=True)
    
    warehouse = models.ForeignKey('Warehouse', on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='purchase_orders', verbose_name='收货仓库')
    
    payment_terms = models.CharField('付款条款', max_length=200, blank=True, null=True)
    delivery_terms = models.CharField('交货条款', max_length=200, blank=True, null=True)
    shipping_method = models.CharField('运输方式', max_length=100, blank=True, null=True)
    
    currency = models.CharField('币种', max_length=10, default='CNY')
    exchange_rate = models.DecimalField('汇率', max_digits=10, decimal_places=4, default=1)
    
    subtotal = models.DecimalField('小计金额', max_digits=18, decimal_places=2, default=0)
    tax_rate = models.DecimalField('税率(%)', max_digits=5, decimal_places=2, default=13)
    tax_amount = models.DecimalField('税额', max_digits=18, decimal_places=2, default=0)
    freight = models.DecimalField('运费', max_digits=18, decimal_places=2, default=0)
    discount = models.DecimalField('折扣', max_digits=18, decimal_places=2, default=0)
    total_amount = models.DecimalField('总金额', max_digits=18, decimal_places=2, default=0)
    
    received_qty = models.DecimalField('已入库数量', max_digits=18, decimal_places=4, default=0)
    returned_qty = models.DecimalField('已退货数量', max_digits=18, decimal_places=4, default=0)
    invoiced_amount = models.DecimalField('已开票金额', max_digits=18, decimal_places=2, default=0)
    paid_amount = models.DecimalField('已付款金额', max_digits=18, decimal_places=2, default=0)
    
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='draft')
    description = models.TextField('备注', blank=True, null=True)
    
    created_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='created_purchase_orders', verbose_name='创建人')
    approved_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name='approved_purchase_orders', verbose_name='批准人')
    approved_at = models.DateTimeField('批准时间', null=True, blank=True)
    
    is_deleted = models.BooleanField('是否删除', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'scm_purchase_order'
        verbose_name = '采购订单'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return self.order_no


class PurchaseOrderItem(models.Model):
    """
    采购订单明细
    """
    order = models.ForeignKey(PurchaseOrder, on_delete=models.CASCADE,
                              related_name='items', verbose_name='采购订单')
    line_no = models.IntegerField('行号')
    product = models.ForeignKey(Product, on_delete=models.PROTECT,
                                related_name='purchase_order_items', verbose_name='产品')
    description = models.CharField('描述', max_length=500, blank=True, null=True)
    
    quantity = models.DecimalField('采购数量', max_digits=18, decimal_places=4, default=0)
    unit = models.CharField('单位', max_length=30, default='个')
    unit_price = models.DecimalField('单价', max_digits=18, decimal_places=2, default=0)
    amount = models.DecimalField('金额', max_digits=18, decimal_places=2, default=0)
    
    received_qty = models.DecimalField('已入库数量', max_digits=18, decimal_places=4, default=0)
    returned_qty = models.DecimalField('已退货数量', max_digits=18, decimal_places=4, default=0)
    
    delivery_date = models.DateField('要求交货日期', null=True, blank=True)
    remark = models.CharField('备注', max_length=500, blank=True, null=True)
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'scm_purchase_order_item'
        verbose_name = '采购订单明细'
        verbose_name_plural = verbose_name
        ordering = ['line_no']
        unique_together = ['order', 'line_no']
    
    def __str__(self):
        return f'{self.order.order_no} - {self.line_no}'


class Warehouse(models.Model):
    """
    仓库
    """
    TYPE_CHOICES = [
        ('raw_material', '原材料仓'),
        ('finished', '成品仓'),
        ('semi_finished', '半成品仓'),
        ('returns', '退货仓'),
        ('damage', '不良品仓'),
        ('frozen', '冻结仓'),
        ('other', '其他'),
    ]
    
    code = models.CharField('仓库编码', max_length=50, unique=True)
    name = models.CharField('仓库名称', max_length=200)
    warehouse_type = models.CharField('仓库类型', max_length=20, choices=TYPE_CHOICES, default='finished')
    
    country = models.CharField('国家', max_length=100, blank=True, null=True)
    province = models.CharField('省份', max_length=100, blank=True, null=True)
    city = models.CharField('城市', max_length=100, blank=True, null=True)
    address = models.CharField('详细地址', max_length=500, blank=True, null=True)
    
    manager = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='managed_warehouses', verbose_name='仓库负责人')
    contact_person = models.CharField('联系人', max_length=100, blank=True, null=True)
    phone = models.CharField('联系电话', max_length=50, blank=True, null=True)
    
    is_active = models.BooleanField('是否启用', default=True)
    description = models.TextField('备注', blank=True, null=True)
    
    is_deleted = models.BooleanField('是否删除', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'scm_warehouse'
        verbose_name = '仓库'
        verbose_name_plural = verbose_name
        ordering = ['code']
    
    def __str__(self):
        return self.name


class WarehouseLocation(models.Model):
    """
    库位
    """
    TYPE_CHOICES = [
        ('storage', '存储位'),
        ('pickup', '拣选位'),
        ('receiving', '收货位'),
        ('shipping', '发货位'),
        ('qc', '质检位'),
        ('other', '其他'),
    ]
    
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE,
                                  related_name='locations', verbose_name='仓库')
    code = models.CharField('库位编码', max_length=50)
    name = models.CharField('库位名称', max_length=100, blank=True, null=True)
    location_type = models.CharField('库位类型', max_length=20, choices=TYPE_CHOICES, default='storage')
    
    area = models.CharField('区域', max_length=50, blank=True, null=True)
    aisle = models.CharField('通道', max_length=50, blank=True, null=True)
    rack = models.CharField('货架', max_length=50, blank=True, null=True)
    layer = models.CharField('层', max_length=50, blank=True, null=True)
    position = models.CharField('位', max_length=50, blank=True, null=True)
    
    max_capacity = models.DecimalField('最大容量', max_digits=18, decimal_places=4, default=0, blank=True, null=True)
    capacity_unit = models.CharField('容量单位', max_length=30, default='个', blank=True, null=True)
    
    is_active = models.BooleanField('是否启用', default=True)
    is_locked = models.BooleanField('是否锁定', default=False)
    description = models.TextField('备注', blank=True, null=True)
    
    is_deleted = models.BooleanField('是否删除', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'scm_warehouse_location'
        verbose_name = '库位'
        verbose_name_plural = verbose_name
        ordering = ['warehouse', 'code']
        unique_together = ['warehouse', 'code']
    
    def __str__(self):
        return f'{self.warehouse.code} - {self.code}'


class InventoryBatch(models.Model):
    """
    库存批次
    """
    batch_no = models.CharField('批次号', max_length=100, unique=True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE,
                                related_name='batches', verbose_name='产品')
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='batches', verbose_name='供应商')
    
    manufacture_date = models.DateField('生产日期', null=True, blank=True)
    expiry_date = models.DateField('有效期至', null=True, blank=True)
    
    initial_quantity = models.DecimalField('初始数量', max_digits=18, decimal_places=4, default=0)
    current_quantity = models.DecimalField('当前数量', max_digits=18, decimal_places=4, default=0)
    
    purchase_order = models.ForeignKey(PurchaseOrder, on_delete=models.SET_NULL, null=True, blank=True,
                                        related_name='batches', verbose_name='关联采购订单')
    
    is_active = models.BooleanField('是否有效', default=True)
    description = models.TextField('备注', blank=True, null=True)
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'scm_inventory_batch'
        verbose_name = '库存批次'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return self.batch_no


class InventorySerial(models.Model):
    """
    库存序列号
    """
    serial_no = models.CharField('序列号', max_length=100, unique=True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE,
                                related_name='serials', verbose_name='产品')
    batch = models.ForeignKey(InventoryBatch, on_delete=models.SET_NULL, null=True, blank=True,
                              related_name='serials', verbose_name='批次')
    
    warehouse = models.ForeignKey(Warehouse, on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='serials', verbose_name='仓库')
    location = models.ForeignKey(WarehouseLocation, on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='serials', verbose_name='库位')
    
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='serials', verbose_name='供应商')
    customer = models.ForeignKey('crm.Customer', on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='serials', verbose_name='客户')
    
    manufacture_date = models.DateField('生产日期', null=True, blank=True)
    expiry_date = models.DateField('有效期至', null=True, blank=True)
    
    status = models.CharField('状态', max_length=20, choices=[
        ('in_stock', '在库'),
        ('reserved', '预留'),
        ('out_stock', '出库'),
    ], default='in_stock')
    
    purchase_order = models.ForeignKey(PurchaseOrder, on_delete=models.SET_NULL, null=True, blank=True,
                                        related_name='serials', verbose_name='关联采购订单')
    sales_order = models.ForeignKey('SalesOrder', on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name='serials', verbose_name='关联销售订单')
    
    is_active = models.BooleanField('是否有效', default=True)
    description = models.TextField('备注', blank=True, null=True)
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'scm_inventory_serial'
        verbose_name = '库存序列号'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return self.serial_no


class Inventory(models.Model):
    """
    库存
    """
    product = models.ForeignKey(Product, on_delete=models.CASCADE,
                                related_name='inventories', verbose_name='产品')
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE,
                                  related_name='inventories', verbose_name='仓库')
    location = models.ForeignKey(WarehouseLocation, on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='inventories', verbose_name='库位')
    batch = models.ForeignKey(InventoryBatch, on_delete=models.SET_NULL, null=True, blank=True,
                              related_name='inventories', verbose_name='批次')
    
    quantity = models.DecimalField('当前数量', max_digits=18, decimal_places=4, default=0)
    reserved_quantity = models.DecimalField('预留数量', max_digits=18, decimal_places=4, default=0)
    available_quantity = models.DecimalField('可用数量', max_digits=18, decimal_places=4, default=0)
    on_order_quantity = models.DecimalField('在途数量', max_digits=18, decimal_places=4, default=0)
    
    unit = models.CharField('单位', max_length=30, default='个')
    unit_cost = models.DecimalField('单位成本', max_digits=18, decimal_places=6, default=0)
    total_cost = models.DecimalField('总成本', max_digits=18, decimal_places=2, default=0)
    
    last_receipt_date = models.DateField('最后入库日期', null=True, blank=True)
    last_issue_date = models.DateField('最后出库日期', null=True, blank=True)
    
    is_active = models.BooleanField('是否有效', default=True)
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'scm_inventory'
        verbose_name = '库存'
        verbose_name_plural = verbose_name
        ordering = ['warehouse', 'product']
        unique_together = ['product', 'warehouse', 'location', 'batch']
    
    def __str__(self):
        return f'{self.product.name} - {self.warehouse.name}'
    
    def save(self, *args, **kwargs):
        self.available_quantity = self.quantity - self.reserved_quantity
        self.total_cost = self.quantity * self.unit_cost
        super().save(*args, **kwargs)


class InventoryAlert(models.Model):
    """
    库存预警
    """
    ALERT_TYPE_CHOICES = [
        ('low_stock', '库存不足'),
        ('over_stock', '库存积压'),
        ('expiry_soon', '即将过期'),
        ('expired', '已过期'),
    ]
    
    STATUS_CHOICES = [
        ('active', '活动中'),
        ('resolved', '已解决'),
        ('ignored', '已忽略'),
    ]
    
    alert_type = models.CharField('预警类型', max_length=20, choices=ALERT_TYPE_CHOICES)
    alert_no = models.CharField('预警单号', max_length=50, unique=True)
    
    product = models.ForeignKey(Product, on_delete=models.CASCADE,
                                related_name='alerts', verbose_name='产品')
    warehouse = models.ForeignKey(Warehouse, on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='alerts', verbose_name='仓库')
    location = models.ForeignKey(WarehouseLocation, on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='alerts', verbose_name='库位')
    batch = models.ForeignKey(InventoryBatch, on_delete=models.SET_NULL, null=True, blank=True,
                              related_name='alerts', verbose_name='批次')
    
    current_quantity = models.DecimalField('当前数量', max_digits=18, decimal_places=4, default=0)
    threshold_quantity = models.DecimalField('阈值数量', max_digits=18, decimal_places=4, default=0)
    
    expiry_date = models.DateField('过期日期', null=True, blank=True)
    days_until_expiry = models.IntegerField('距离过期天数', default=0)
    
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='active')
    priority = models.CharField('优先级', max_length=20, choices=[
        ('low', '低'),
        ('medium', '中'),
        ('high', '高'),
        ('critical', '紧急'),
    ], default='medium')
    
    assigned_to = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name='assigned_alerts', verbose_name='分配人')
    description = models.TextField('预警描述', blank=True, null=True)
    resolution_notes = models.TextField('解决备注', blank=True, null=True)
    resolved_at = models.DateTimeField('解决时间', null=True, blank=True)
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'scm_inventory_alert'
        verbose_name = '库存预警'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return f'{self.alert_no} - {self.get_alert_type_display()}'


class InventoryTransaction(models.Model):
    """
    库存异动
    """
    TRANSACTION_TYPE_CHOICES = [
        ('purchase_receipt', '采购入库'),
        ('purchase_return', '采购退货'),
        ('sales_issue', '销售出库'),
        ('sales_return', '销售退货'),
        ('production_receipt', '生产入库'),
        ('production_issue', '生产领料'),
        ('transfer_out', '调拨出库'),
        ('transfer_in', '调拨入库'),
        ('adjustment', '库存调整'),
        ('stock_count', '盘点调整'),
        ('other', '其他'),
    ]
    
    DIRECTION_CHOICES = [
        ('in', '入库'),
        ('out', '出库'),
    ]
    
    transaction_no = models.CharField('异动单号', max_length=50, unique=True)
    transaction_type = models.CharField('异动类型', max_length=30, choices=TRANSACTION_TYPE_CHOICES)
    direction = models.CharField('方向', max_length=10, choices=DIRECTION_CHOICES)
    
    transaction_date = models.DateTimeField('异动时间')
    product = models.ForeignKey(Product, on_delete=models.CASCADE,
                                related_name='transactions', verbose_name='产品')
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE,
                                  related_name='transactions', verbose_name='仓库')
    location = models.ForeignKey(WarehouseLocation, on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='transactions', verbose_name='库位')
    batch = models.ForeignKey(InventoryBatch, on_delete=models.SET_NULL, null=True, blank=True,
                              related_name='transactions', verbose_name='批次')
    serial = models.ForeignKey(InventorySerial, on_delete=models.SET_NULL, null=True, blank=True,
                               related_name='transactions', verbose_name='序列号')
    
    quantity = models.DecimalField('异动数量', max_digits=18, decimal_places=4, default=0)
    unit = models.CharField('单位', max_length=30, default='个')
    unit_cost = models.DecimalField('单位成本', max_digits=18, decimal_places=6, default=0)
    amount = models.DecimalField('金额', max_digits=18, decimal_places=2, default=0)
    
    reference_no = models.CharField('参考单号', max_length=50, blank=True, null=True)
    reference_type = models.CharField('参考类型', max_length=50, blank=True, null=True)
    
    before_qty = models.DecimalField('异动前数量', max_digits=18, decimal_places=4, default=0)
    after_qty = models.DecimalField('异动后数量', max_digits=18, decimal_places=4, default=0)
    
    description = models.TextField('备注', blank=True, null=True)
    
    created_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='inventory_transactions', verbose_name='操作人')
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'scm_inventory_transaction'
        verbose_name = '库存异动'
        verbose_name_plural = verbose_name
        ordering = ['-transaction_date', '-created_at']
    
    def __str__(self):
        return self.transaction_no


class WarehouseReceipt(models.Model):
    """
    入库单
    """
    TYPE_CHOICES = [
        ('purchase', '采购入库'),
        ('production', '生产入库'),
        ('return', '退货入库'),
        ('transfer', '调拨入库'),
        ('other', '其他入库'),
    ]
    
    STATUS_CHOICES = [
        ('draft', '草稿'),
        ('submitted', '已提交'),
        ('inspecting', '质检中'),
        ('inspected', '质检完成'),
        ('received', '已入库'),
        ('cancelled', '已取消'),
    ]
    
    receipt_no = models.CharField('入库单号', max_length=50, unique=True)
    receipt_type = models.CharField('入库类型', max_length=20, choices=TYPE_CHOICES, default='purchase')
    subject = models.CharField('主题', max_length=200, blank=True, null=True)
    
    warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT,
                                  related_name='receipts', verbose_name='入库仓库')
    location = models.ForeignKey(WarehouseLocation, on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='receipts', verbose_name='默认库位')
    
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='receipts', verbose_name='供应商')
    purchase_order = models.ForeignKey(PurchaseOrder, on_delete=models.SET_NULL, null=True, blank=True,
                                        related_name='receipts', verbose_name='关联采购订单')
    
    production_order = models.ForeignKey('production.ProductionOrder', on_delete=models.SET_NULL, null=True, blank=True,
                                          related_name='receipts', verbose_name='关联生产订单')
    
    delivery_no = models.CharField('送货单号', max_length=50, blank=True, null=True)
    delivery_date = models.DateField('送货日期', null=True, blank=True)
    
    total_quantity = models.DecimalField('总数量', max_digits=18, decimal_places=4, default=0)
    total_amount = models.DecimalField('总金额', max_digits=18, decimal_places=2, default=0)
    
    inspection_status = models.CharField('质检状态', max_length=20, choices=[
        ('pending', '待质检'),
        ('passed', '合格'),
        ('rejected', '不合格'),
        ('partial', '部分合格'),
    ], default='pending')
    
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='draft')
    description = models.TextField('备注', blank=True, null=True)
    
    created_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='created_receipts', verbose_name='创建人')
    received_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='received_receipts', verbose_name='收货人')
    received_at = models.DateTimeField('入库时间', null=True, blank=True)
    
    is_deleted = models.BooleanField('是否删除', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'scm_warehouse_receipt'
        verbose_name = '入库单'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return self.receipt_no


class WarehouseReceiptItem(models.Model):
    """
    入库单明细
    """
    receipt = models.ForeignKey(WarehouseReceipt, on_delete=models.CASCADE,
                                related_name='items', verbose_name='入库单')
    line_no = models.IntegerField('行号')
    product = models.ForeignKey(Product, on_delete=models.PROTECT,
                                related_name='receipt_items', verbose_name='产品')
    description = models.CharField('描述', max_length=500, blank=True, null=True)
    
    quantity = models.DecimalField('应收数量', max_digits=18, decimal_places=4, default=0)
    received_quantity = models.DecimalField('实收数量', max_digits=18, decimal_places=4, default=0)
    rejected_quantity = models.DecimalField('拒收数量', max_digits=18, decimal_places=4, default=0)
    
    unit = models.CharField('单位', max_length=30, default='个')
    unit_price = models.DecimalField('单价', max_digits=18, decimal_places=2, default=0)
    amount = models.DecimalField('金额', max_digits=18, decimal_places=2, default=0)
    
    batch = models.ForeignKey(InventoryBatch, on_delete=models.SET_NULL, null=True, blank=True,
                              related_name='receipt_items', verbose_name='批次')
    batch_no = models.CharField('批次号', max_length=100, blank=True, null=True)
    manufacture_date = models.DateField('生产日期', null=True, blank=True)
    expiry_date = models.DateField('有效期至', null=True, blank=True)
    
    warehouse = models.ForeignKey(Warehouse, on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='receipt_items', verbose_name='仓库')
    location = models.ForeignKey(WarehouseLocation, on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='receipt_items', verbose_name='库位')
    
    inspection_result = models.CharField('质检结果', max_length=20, choices=[
        ('pending', '待检'),
        ('passed', '合格'),
        ('rejected', '不合格'),
    ], default='pending')
    inspection_remark = models.TextField('质检备注', blank=True, null=True)
    
    remark = models.CharField('备注', max_length=500, blank=True, null=True)
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'scm_warehouse_receipt_item'
        verbose_name = '入库单明细'
        verbose_name_plural = verbose_name
        ordering = ['line_no']
        unique_together = ['receipt', 'line_no']
    
    def __str__(self):
        return f'{self.receipt.receipt_no} - {self.line_no}'


class ReceiptInspection(models.Model):
    """
    入库质检记录
    """
    INSPECTION_TYPE_CHOICES = [
        ('full', '全检'),
        ('sampling', '抽检'),
        ('none', '免检'),
    ]
    
    RESULT_CHOICES = [
        ('passed', '合格'),
        ('rejected', '不合格'),
        ('partial', '部分合格'),
    ]
    
    inspection_no = models.CharField('质检单号', max_length=50, unique=True)
    receipt = models.ForeignKey(WarehouseReceipt, on_delete=models.CASCADE,
                                related_name='inspections', verbose_name='入库单')
    receipt_item = models.ForeignKey(WarehouseReceiptItem, on_delete=models.CASCADE,
                                      related_name='inspections', verbose_name='入库单行')
    product = models.ForeignKey(Product, on_delete=models.CASCADE,
                                related_name='inspections', verbose_name='产品')
    
    inspection_type = models.CharField('质检类型', max_length=20, choices=INSPECTION_TYPE_CHOICES, default='full')
    inspection_date = models.DateField('质检日期')
    
    total_qty = models.DecimalField('总数量', max_digits=18, decimal_places=4, default=0)
    sample_qty = models.DecimalField('抽检数量', max_digits=18, decimal_places=4, default=0)
    passed_qty = models.DecimalField('合格数量', max_digits=18, decimal_places=4, default=0)
    rejected_qty = models.DecimalField('不合格数量', max_digits=18, decimal_places=4, default=0)
    
    result = models.CharField('质检结果', max_length=20, choices=RESULT_CHOICES)
    
    inspector = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='inspections', verbose_name='检验人')
    description = models.TextField('质检描述', blank=True, null=True)
    defects = models.TextField('缺陷描述', blank=True, null=True)
    
    is_deleted = models.BooleanField('是否删除', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'scm_receipt_inspection'
        verbose_name = '入库质检记录'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return self.inspection_no


class SalesOrder(models.Model):
    """
    销售订单
    """
    STATUS_CHOICES = [
        ('draft', '草稿'),
        ('submitted', '已提交'),
        ('approved', '已批准'),
        ('confirmed', '已确认'),
        ('partial_shipped', '部分发货'),
        ('shipped', '全部发货'),
        ('partial_invoiced', '部分开票'),
        ('invoiced', '全部开票'),
        ('closed', '已关闭'),
        ('cancelled', '已取消'),
    ]
    
    order_no = models.CharField('销售单号', max_length=50, unique=True)
    subject = models.CharField('订单主题', max_length=200)
    
    customer = models.ForeignKey('crm.Customer', on_delete=models.PROTECT,
                                 related_name='sales_orders', verbose_name='客户')
    customer_contact = models.CharField('客户联系人', max_length=100, blank=True, null=True)
    customer_phone = models.CharField('客户电话', max_length=50, blank=True, null=True)
    
    order_date = models.DateField('订单日期')
    delivery_date = models.DateField('要求交货日期', null=True, blank=True)
    actual_delivery_date = models.DateField('实际交货日期', null=True, blank=True)
    
    warehouse = models.ForeignKey(Warehouse, on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='sales_orders', verbose_name='发货仓库')
    
    delivery_address = models.CharField('送货地址', max_length=500, blank=True, null=True)
    delivery_contact = models.CharField('送货联系人', max_length=100, blank=True, null=True)
    delivery_phone = models.CharField('送货电话', max_length=50, blank=True, null=True)
    
    payment_terms = models.CharField('付款条款', max_length=200, blank=True, null=True)
    delivery_terms = models.CharField('交货条款', max_length=200, blank=True, null=True)
    shipping_method = models.CharField('运输方式', max_length=100, blank=True, null=True)
    carrier = models.CharField('承运人', max_length=100, blank=True, null=True)
    tracking_no = models.CharField('追踪单号', max_length=100, blank=True, null=True)
    
    currency = models.CharField('币种', max_length=10, default='CNY')
    exchange_rate = models.DecimalField('汇率', max_digits=10, decimal_places=4, default=1)
    
    subtotal = models.DecimalField('小计金额', max_digits=18, decimal_places=2, default=0)
    tax_rate = models.DecimalField('税率(%)', max_digits=5, decimal_places=2, default=13)
    tax_amount = models.DecimalField('税额', max_digits=18, decimal_places=2, default=0)
    freight = models.DecimalField('运费', max_digits=18, decimal_places=2, default=0)
    discount = models.DecimalField('折扣', max_digits=18, decimal_places=2, default=0)
    total_amount = models.DecimalField('总金额', max_digits=18, decimal_places=2, default=0)
    
    shipped_qty = models.DecimalField('已发货数量', max_digits=18, decimal_places=4, default=0)
    returned_qty = models.DecimalField('已退货数量', max_digits=18, decimal_places=4, default=0)
    invoiced_amount = models.DecimalField('已开票金额', max_digits=18, decimal_places=2, default=0)
    received_amount = models.DecimalField('已收款金额', max_digits=18, decimal_places=2, default=0)
    
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='draft')
    description = models.TextField('备注', blank=True, null=True)
    
    created_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='created_sales_orders', verbose_name='创建人')
    approved_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name='approved_sales_orders', verbose_name='批准人')
    approved_at = models.DateTimeField('批准时间', null=True, blank=True)
    
    is_deleted = models.BooleanField('是否删除', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'scm_sales_order'
        verbose_name = '销售订单'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return self.order_no


class SalesOrderItem(models.Model):
    """
    销售订单明细
    """
    order = models.ForeignKey(SalesOrder, on_delete=models.CASCADE,
                              related_name='items', verbose_name='销售订单')
    line_no = models.IntegerField('行号')
    product = models.ForeignKey(Product, on_delete=models.PROTECT,
                                related_name='sales_order_items', verbose_name='产品')
    description = models.CharField('描述', max_length=500, blank=True, null=True)
    
    quantity = models.DecimalField('销售数量', max_digits=18, decimal_places=4, default=0)
    unit = models.CharField('单位', max_length=30, default='个')
    unit_price = models.DecimalField('单价', max_digits=18, decimal_places=2, default=0)
    discount_rate = models.DecimalField('折扣率(%)', max_digits=5, decimal_places=2, default=0)
    amount = models.DecimalField('金额', max_digits=18, decimal_places=2, default=0)
    
    shipped_qty = models.DecimalField('已发货数量', max_digits=18, decimal_places=4, default=0)
    returned_qty = models.DecimalField('已退货数量', max_digits=18, decimal_places=4, default=0)
    
    delivery_date = models.DateField('要求交货日期', null=True, blank=True)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='sales_order_items', verbose_name='发货仓库')
    
    remark = models.CharField('备注', max_length=500, blank=True, null=True)
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'scm_sales_order_item'
        verbose_name = '销售订单明细'
        verbose_name_plural = verbose_name
        ordering = ['line_no']
        unique_together = ['order', 'line_no']
    
    def __str__(self):
        return f'{self.order.order_no} - {self.line_no}'


class DeliveryNote(models.Model):
    """
    发货单
    """
    TYPE_CHOICES = [
        ('sales', '销售发货'),
        ('transfer', '调拨发货'),
        ('other', '其他发货'),
    ]
    
    STATUS_CHOICES = [
        ('draft', '草稿'),
        ('submitted', '已提交'),
        ('approved', '已批准'),
        ('picking', '拣货中'),
        ('picked', '已拣货'),
        ('shipped', '已发货'),
        ('received', '已签收'),
        ('cancelled', '已取消'),
    ]
    
    delivery_no = models.CharField('发货单号', max_length=50, unique=True)
    delivery_type = models.CharField('发货类型', max_length=20, choices=TYPE_CHOICES, default='sales')
    subject = models.CharField('主题', max_length=200, blank=True, null=True)
    
    sales_order = models.ForeignKey(SalesOrder, on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name='delivery_notes', verbose_name='关联销售订单')
    customer = models.ForeignKey('crm.Customer', on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='delivery_notes', verbose_name='客户')
    
    warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT,
                                  related_name='delivery_notes', verbose_name='发货仓库')
    
    delivery_date = models.DateField('发货日期', null=True, blank=True)
    actual_delivery_date = models.DateField('实际发货日期', null=True, blank=True)
    
    delivery_address = models.CharField('送货地址', max_length=500, blank=True, null=True)
    delivery_contact = models.CharField('送货联系人', max_length=100, blank=True, null=True)
    delivery_phone = models.CharField('送货电话', max_length=50, blank=True, null=True)
    
    shipping_method = models.CharField('运输方式', max_length=100, blank=True, null=True)
    carrier = models.CharField('承运人', max_length=100, blank=True, null=True)
    tracking_no = models.CharField('追踪单号', max_length=100, blank=True, null=True)
    
    total_quantity = models.DecimalField('总数量', max_digits=18, decimal_places=4, default=0)
    total_amount = models.DecimalField('总金额', max_digits=18, decimal_places=2, default=0)
    
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='draft')
    description = models.TextField('备注', blank=True, null=True)
    
    created_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='created_deliveries', verbose_name='创建人')
    shipper = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='shipped_deliveries', verbose_name='发货人')
    shipped_at = models.DateTimeField('发货时间', null=True, blank=True)
    
    receiver_name = models.CharField('签收人', max_length=100, blank=True, null=True)
    received_at = models.DateTimeField('签收时间', null=True, blank=True)
    
    is_deleted = models.BooleanField('是否删除', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'scm_delivery_note'
        verbose_name = '发货单'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return self.delivery_no


class DeliveryNoteItem(models.Model):
    """
    发货单明细
    """
    delivery_note = models.ForeignKey(DeliveryNote, on_delete=models.CASCADE,
                                       related_name='items', verbose_name='发货单')
    sales_order_item = models.ForeignKey(SalesOrderItem, on_delete=models.SET_NULL, null=True, blank=True,
                                          related_name='delivery_items', verbose_name='关联销售订单行')
    line_no = models.IntegerField('行号')
    product = models.ForeignKey(Product, on_delete=models.PROTECT,
                                related_name='delivery_items', verbose_name='产品')
    description = models.CharField('描述', max_length=500, blank=True, null=True)
    
    quantity = models.DecimalField('应发数量', max_digits=18, decimal_places=4, default=0)
    picked_quantity = models.DecimalField('已拣数量', max_digits=18, decimal_places=4, default=0)
    shipped_quantity = models.DecimalField('实发数量', max_digits=18, decimal_places=4, default=0)
    
    unit = models.CharField('单位', max_length=30, default='个')
    unit_price = models.DecimalField('单价', max_digits=18, decimal_places=2, default=0)
    amount = models.DecimalField('金额', max_digits=18, decimal_places=2, default=0)
    
    warehouse = models.ForeignKey(Warehouse, on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='delivery_items', verbose_name='仓库')
    location = models.ForeignKey(WarehouseLocation, on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='delivery_items', verbose_name='库位')
    batch = models.ForeignKey(InventoryBatch, on_delete=models.SET_NULL, null=True, blank=True,
                              related_name='delivery_items', verbose_name='批次')
    
    remark = models.CharField('备注', max_length=500, blank=True, null=True)
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'scm_delivery_note_item'
        verbose_name = '发货单明细'
        verbose_name_plural = verbose_name
        ordering = ['line_no']
        unique_together = ['delivery_note', 'line_no']
    
    def __str__(self):
        return f'{self.delivery_note.delivery_no} - {self.line_no}'


class SalesInvoice(models.Model):
    """
    销售发票
    """
    TYPE_CHOICES = [
        ('special', '增值税专用发票'),
        ('normal', '增值税普通发票'),
        ('electronic', '电子发票'),
        ('other', '其他发票'),
    ]
    
    STATUS_CHOICES = [
        ('draft', '草稿'),
        ('submitted', '已提交'),
        ('approved', '已批准'),
        ('issued', '已开票'),
        ('voided', '已作废'),
        ('red', '已红冲'),
    ]
    
    invoice_no = models.CharField('发票号码', max_length=50, unique=True)
    invoice_code = models.CharField('发票代码', max_length=50, blank=True, null=True)
    invoice_type = models.CharField('发票类型', max_length=20, choices=TYPE_CHOICES, default='special')
    
    sales_order = models.ForeignKey(SalesOrder, on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name='invoices', verbose_name='关联销售订单')
    delivery_note = models.ForeignKey(DeliveryNote, on_delete=models.SET_NULL, null=True, blank=True,
                                       related_name='invoices', verbose_name='关联发货单')
    customer = models.ForeignKey('crm.Customer', on_delete=models.PROTECT,
                                 related_name='invoices', verbose_name='客户')
    
    invoice_date = models.DateField('开票日期')
    period = models.ForeignKey('finance.AccountingPeriod', on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='sales_invoices', verbose_name='会计期间')
    
    customer_name = models.CharField('客户名称', max_length=200)
    customer_tax_no = models.CharField('客户税号', max_length=50, blank=True, null=True)
    customer_address = models.CharField('客户地址', max_length=500, blank=True, null=True)
    customer_phone = models.CharField('客户电话', max_length=50, blank=True, null=True)
    customer_bank = models.CharField('客户开户银行', max_length=100, blank=True, null=True)
    customer_bank_account = models.CharField('客户银行账号', max_length=50, blank=True, null=True)
    
    subtotal = models.DecimalField('不含税金额', max_digits=18, decimal_places=2, default=0)
    tax_rate = models.DecimalField('税率(%)', max_digits=5, decimal_places=2, default=13)
    tax_amount = models.DecimalField('税额', max_digits=18, decimal_places=2, default=0)
    total_amount = models.DecimalField('价税合计', max_digits=18, decimal_places=2, default=0)
    
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='draft')
    description = models.TextField('备注', blank=True, null=True)
    
    created_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='created_invoices', verbose_name='创建人')
    approved_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name='approved_invoices', verbose_name='批准人')
    approved_at = models.DateTimeField('批准时间', null=True, blank=True)
    
    is_deleted = models.BooleanField('是否删除', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'scm_sales_invoice'
        verbose_name = '销售发票'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return self.invoice_no


class SalesInvoiceItem(models.Model):
    """
    销售发票明细
    """
    invoice = models.ForeignKey(SalesInvoice, on_delete=models.CASCADE,
                                related_name='items', verbose_name='销售发票')
    sales_order_item = models.ForeignKey(SalesOrderItem, on_delete=models.SET_NULL, null=True, blank=True,
                                          related_name='invoice_items', verbose_name='关联销售订单行')
    delivery_item = models.ForeignKey(DeliveryNoteItem, on_delete=models.SET_NULL, null=True, blank=True,
                                       related_name='invoice_items', verbose_name='关联发货单行')
    line_no = models.IntegerField('行号')
    product = models.ForeignKey(Product, on_delete=models.PROTECT,
                                related_name='invoice_items', verbose_name='产品')
    description = models.CharField('描述', max_length=500, blank=True, null=True)
    
    quantity = models.DecimalField('数量', max_digits=18, decimal_places=4, default=0)
    unit = models.CharField('单位', max_length=30, default='个')
    unit_price = models.DecimalField('不含税单价', max_digits=18, decimal_places=6, default=0)
    discount_rate = models.DecimalField('折扣率(%)', max_digits=5, decimal_places=2, default=0)
    amount = models.DecimalField('不含税金额', max_digits=18, decimal_places=2, default=0)
    tax_amount = models.DecimalField('税额', max_digits=18, decimal_places=2, default=0)
    
    remark = models.CharField('备注', max_length=500, blank=True, null=True)
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'scm_sales_invoice_item'
        verbose_name = '销售发票明细'
        verbose_name_plural = verbose_name
        ordering = ['line_no']
        unique_together = ['invoice', 'line_no']
    
    def __str__(self):
        return f'{self.invoice.invoice_no} - {self.line_no}'


class SalesReturn(models.Model):
    """
    销售退货单
    """
    TYPE_CHOICES = [
        ('quality', '质量问题'),
        ('wrong', '发错货物'),
        ('damaged', '运输损坏'),
        ('other', '其他原因'),
    ]
    
    STATUS_CHOICES = [
        ('draft', '草稿'),
        ('submitted', '已提交'),
        ('approved', '已批准'),
        ('received', '已收货'),
        ('inspected', '已检验'),
        ('refunded', '已退款'),
        ('closed', '已关闭'),
        ('cancelled', '已取消'),
    ]
    
    return_no = models.CharField('退货单号', max_length=50, unique=True)
    return_type = models.CharField('退货类型', max_length=20, choices=TYPE_CHOICES, default='other')
    subject = models.CharField('主题', max_length=200, blank=True, null=True)
    
    sales_order = models.ForeignKey(SalesOrder, on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name='returns', verbose_name='关联销售订单')
    delivery_note = models.ForeignKey(DeliveryNote, on_delete=models.SET_NULL, null=True, blank=True,
                                       related_name='returns', verbose_name='关联发货单')
    sales_invoice = models.ForeignKey(SalesInvoice, on_delete=models.SET_NULL, null=True, blank=True,
                                       related_name='returns', verbose_name='关联销售发票')
    customer = models.ForeignKey('crm.Customer', on_delete=models.PROTECT,
                                 related_name='returns', verbose_name='客户')
    
    return_date = models.DateField('退货日期')
    received_date = models.DateField('收货日期', null=True, blank=True)
    
    warehouse = models.ForeignKey(Warehouse, on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='returns', verbose_name='退货仓库')
    
    total_quantity = models.DecimalField('退货数量', max_digits=18, decimal_places=4, default=0)
    total_amount = models.DecimalField('退货金额', max_digits=18, decimal_places=2, default=0)
    refund_amount = models.DecimalField('退款金额', max_digits=18, decimal_places=2, default=0)
    
    reason = models.TextField('退货原因', blank=True, null=True)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='draft')
    description = models.TextField('备注', blank=True, null=True)
    
    created_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='created_returns', verbose_name='创建人')
    approved_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name='approved_returns', verbose_name='批准人')
    approved_at = models.DateTimeField('批准时间', null=True, blank=True)
    
    is_deleted = models.BooleanField('是否删除', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'scm_sales_return'
        verbose_name = '销售退货单'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return self.return_no


class SalesReturnItem(models.Model):
    """
    销售退货单明细
    """
    return_order = models.ForeignKey(SalesReturn, on_delete=models.CASCADE,
                                      related_name='items', verbose_name='销售退货单')
    sales_order_item = models.ForeignKey(SalesOrderItem, on_delete=models.SET_NULL, null=True, blank=True,
                                          related_name='return_items', verbose_name='关联销售订单行')
    delivery_item = models.ForeignKey(DeliveryNoteItem, on_delete=models.SET_NULL, null=True, blank=True,
                                       related_name='return_items', verbose_name='关联发货单行')
    line_no = models.IntegerField('行号')
    product = models.ForeignKey(Product, on_delete=models.PROTECT,
                                related_name='return_items', verbose_name='产品')
    description = models.CharField('描述', max_length=500, blank=True, null=True)
    
    quantity = models.DecimalField('退货数量', max_digits=18, decimal_places=4, default=0)
    received_quantity = models.DecimalField('实收数量', max_digits=18, decimal_places=4, default=0)
    unit = models.CharField('单位', max_length=30, default='个')
    unit_price = models.DecimalField('单价', max_digits=18, decimal_places=2, default=0)
    amount = models.DecimalField('金额', max_digits=18, decimal_places=2, default=0)
    
    warehouse = models.ForeignKey(Warehouse, on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='return_items', verbose_name='仓库')
    location = models.ForeignKey(WarehouseLocation, on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='return_items', verbose_name='库位')
    batch = models.ForeignKey(InventoryBatch, on_delete=models.SET_NULL, null=True, blank=True,
                              related_name='return_items', verbose_name='批次')
    
    return_reason = models.CharField('退货原因', max_length=500, blank=True, null=True)
    inspection_result = models.CharField('检验结果', max_length=20, choices=[
        ('good', '完好'),
        ('damaged', '损坏'),
        ('partial', '部分损坏'),
    ], blank=True, null=True)
    
    remark = models.CharField('备注', max_length=500, blank=True, null=True)
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'scm_sales_return_item'
        verbose_name = '销售退货单明细'
        verbose_name_plural = verbose_name
        ordering = ['line_no']
        unique_together = ['return_order', 'line_no']
    
    def __str__(self):
        return f'{self.return_order.return_no} - {self.line_no}'