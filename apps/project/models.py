from django.db import models


class Project(models.Model):
    """
    项目（占位模型）
    """
    STATUS_CHOICES = [
        ('planning', '规划中'),
        ('active', '进行中'),
        ('on_hold', '暂停'),
        ('completed', '已完成'),
        ('cancelled', '已取消'),
        ('closed', '已关闭'),
    ]
    
    PRIORITY_CHOICES = [
        (1, '低'),
        (2, '中'),
        (3, '高'),
        (4, '紧急'),
    ]
    
    project_no = models.CharField('项目编号', max_length=50, unique=True)
    name = models.CharField('项目名称', max_length=200)
    short_name = models.CharField('项目简称', max_length=100, blank=True, null=True)
    description = models.TextField('项目描述', blank=True, null=True)
    
    project_manager = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True,
                                        related_name='managed_projects', verbose_name='项目经理')
    department = models.ForeignKey('core.Department', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='projects', verbose_name='所属部门')
    
    customer = models.ForeignKey('crm.Customer', on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='projects', verbose_name='客户')
    
    start_date = models.DateField('计划开始日期', null=True, blank=True)
    end_date = models.DateField('计划结束日期', null=True, blank=True)
    actual_start_date = models.DateField('实际开始日期', null=True, blank=True)
    actual_end_date = models.DateField('实际结束日期', null=True, blank=True)
    
    budget = models.DecimalField('预算金额', max_digits=18, decimal_places=2, default=0)
    actual_cost = models.DecimalField('实际成本', max_digits=18, decimal_places=2, default=0)
    
    priority = models.IntegerField('优先级', choices=PRIORITY_CHOICES, default=2)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='planning')
    progress = models.IntegerField('进度(%)', default=0)
    
    location = models.CharField('项目地点', max_length=500, blank=True, null=True)
    
    is_deleted = models.BooleanField('是否删除', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'proj_project'
        verbose_name = '项目'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return f'{self.project_no} - {self.name}'
