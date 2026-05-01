from django.db import models


class Employee(models.Model):
    """
    员工（占位模型）
    """
    GENDER_CHOICES = [
        ('M', '男'),
        ('F', '女'),
        ('U', '未知'),
    ]
    
    MARITAL_STATUS_CHOICES = [
        ('single', '未婚'),
        ('married', '已婚'),
        ('divorced', '离异'),
        ('widowed', '丧偶'),
    ]
    
    EMPLOYMENT_STATUS_CHOICES = [
        ('active', '在职'),
        ('inactive', '离职'),
        ('retired', '退休'),
        ('suspended', '停职'),
    ]
    
    EMPLOYMENT_TYPE_CHOICES = [
        ('full_time', '全职'),
        ('part_time', '兼职'),
        ('contract', '合同工'),
        ('intern', '实习生'),
    ]
    
    employee_no = models.CharField('员工工号', max_length=50, unique=True)
    name = models.CharField('姓名', max_length=100)
    pinyin = models.CharField('拼音', max_length=200, blank=True, null=True)
    gender = models.CharField('性别', max_length=1, choices=GENDER_CHOICES, default='U')
    birth_date = models.DateField('出生日期', null=True, blank=True)
    id_card = models.CharField('身份证号', max_length=18, blank=True, null=True)
    marital_status = models.CharField('婚姻状况', max_length=20, choices=MARITAL_STATUS_CHOICES, blank=True, null=True)
    nationality = models.CharField('国籍', max_length=50, blank=True, null=True)
    ethnicity = models.CharField('民族', max_length=50, blank=True, null=True)
    
    phone = models.CharField('联系电话', max_length=50, blank=True, null=True)
    mobile = models.CharField('手机号', max_length=11, blank=True, null=True)
    email = models.EmailField('邮箱', blank=True, null=True)
    emergency_contact = models.CharField('紧急联系人', max_length=100, blank=True, null=True)
    emergency_phone = models.CharField('紧急联系电话', max_length=50, blank=True, null=True)
    
    address = models.CharField('现住址', max_length=500, blank=True, null=True)
    home_address = models.CharField('户籍地址', max_length=500, blank=True, null=True)
    zip_code = models.CharField('邮编', max_length=20, blank=True, null=True)
    
    department = models.ForeignKey('core.Department', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='employees', verbose_name='所属部门')
    position = models.CharField('职位', max_length=100, blank=True, null=True)
    job_title = models.CharField('职称', max_length=100, blank=True, null=True)
    
    entry_date = models.DateField('入职日期', null=True, blank=True)
    probation_end_date = models.DateField('试用期结束日期', null=True, blank=True)
    regular_date = models.DateField('转正日期', null=True, blank=True)
    leave_date = models.DateField('离职日期', null=True, blank=True)
    retirement_date = models.DateField('退休日期', null=True, blank=True)
    
    employment_status = models.CharField('雇佣状态', max_length=20, choices=EMPLOYMENT_STATUS_CHOICES, default='active')
    employment_type = models.CharField('雇佣类型', max_length=20, choices=EMPLOYMENT_TYPE_CHOICES, default='full_time')
    
    bank_name = models.CharField('开户银行', max_length=100, blank=True, null=True)
    bank_account = models.CharField('银行账号', max_length=50, blank=True, null=True)
    social_security_no = models.CharField('社保号', max_length=50, blank=True, null=True)
    housing_fund_no = models.CharField('公积金号', max_length=50, blank=True, null=True)
    
    education = models.CharField('学历', max_length=50, blank=True, null=True)
    major = models.CharField('专业', max_length=100, blank=True, null=True)
    graduate_school = models.CharField('毕业院校', max_length=200, blank=True, null=True)
    graduate_date = models.DateField('毕业日期', null=True, blank=True)
    
    description = models.TextField('备注', blank=True, null=True)
    
    avatar = models.ImageField('头像', upload_to='employee_avatars/', blank=True, null=True)
    
    is_deleted = models.BooleanField('是否删除', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'hr_employee'
        verbose_name = '员工'
        verbose_name_plural = verbose_name
        ordering = ['employee_no']
    
    def __str__(self):
        return f'{self.employee_no} - {self.name}'
