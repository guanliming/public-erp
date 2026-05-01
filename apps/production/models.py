from django.db import models


class ProductionOrder(models.Model):
    """
    生产订单（占位模型）
    """
    STATUS_CHOICES = [
        ('draft', '草稿'),
        ('planned', '已计划'),
        ('released', '已下达'),
        ('in_progress', '生产中'),
        ('completed', '已完成'),
        ('closed', '已关闭'),
        ('cancelled', '已取消'),
    ]
    
    order_no = models.CharField('生产单号', max_length=50, unique=True)
    order_type = models.CharField('订单类型', max_length=50, default='standard')
    
    product_code = models.CharField('产品编码', max_length=50, blank=True, null=True)
    product_name = models.CharField('产品名称', max_length=200, blank=True, null=True)
    specification = models.CharField('规格型号', max_length=200, blank=True, null=True)
    unit = models.CharField('单位', max_length=30, default='个')
    
    quantity = models.DecimalField('计划数量', max_digits=18, decimal_places=4, default=0)
    completed_quantity = models.DecimalField('已完成数量', max_digits=18, decimal_places=4, default=0)
    scrapped_quantity = models.DecimalField('报废数量', max_digits=18, decimal_places=4, default=0)
    
    start_date = models.DateField('计划开始日期', null=True, blank=True)
    end_date = models.DateField('计划结束日期', null=True, blank=True)
    actual_start_date = models.DateTimeField('实际开始时间', null=True, blank=True)
    actual_end_date = models.DateTimeField('实际结束时间', null=True, blank=True)
    
    work_center = models.CharField('工作中心', max_length=100, blank=True, null=True)
    department = models.ForeignKey('core.Department', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='production_orders', verbose_name='生产部门')
    
    sales_order_no = models.CharField('销售单号', max_length=50, blank=True, null=True)
    customer_name = models.CharField('客户名称', max_length=200, blank=True, null=True)
    
    priority = models.IntegerField('优先级', default=1)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='draft')
    
    description = models.TextField('备注', blank=True, null=True)
    
    is_deleted = models.BooleanField('是否删除', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'prod_production_order'
        verbose_name = '生产订单'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return self.order_no
