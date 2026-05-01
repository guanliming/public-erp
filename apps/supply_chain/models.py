from django.db import models


class Supplier(models.Model):
    """
    供应商（占位模型）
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
