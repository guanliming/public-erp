from django.contrib.auth.models import AbstractUser, Group, Permission
from django.db import models
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    GENDER_CHOICES = [
        ('M', '男'),
        ('F', '女'),
        ('U', '未知'),
    ]
    
    phone = models.CharField('手机号', max_length=11, blank=True, null=True)
    avatar = models.ImageField('头像', upload_to='avatars/', blank=True, null=True)
    gender = models.CharField('性别', max_length=1, choices=GENDER_CHOICES, default='U')
    department = models.CharField('部门', max_length=100, blank=True, null=True)
    position = models.CharField('职位', max_length=100, blank=True, null=True)
    is_deleted = models.BooleanField('是否删除', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'sys_user'
        verbose_name = '用户'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return self.username

    def delete(self, *args, **kwargs):
        self.is_deleted = True
        self.is_active = False
        self.save()


class Role(models.Model):
    name = models.CharField('角色名称', max_length=50, unique=True)
    code = models.CharField('角色代码', max_length=50, unique=True)
    description = models.TextField('描述', blank=True, null=True)
    is_active = models.BooleanField('是否启用', default=True)
    is_deleted = models.BooleanField('是否删除', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    permissions = models.ManyToManyField(
        Permission,
        through='RolePermission',
        related_name='roles',
        verbose_name='权限'
    )
    users = models.ManyToManyField(
        User,
        through='UserRole',
        related_name='roles',
        verbose_name='用户'
    )

    class Meta:
        db_table = 'sys_role'
        verbose_name = '角色'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class UserRole(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='用户')
    role = models.ForeignKey(Role, on_delete=models.CASCADE, verbose_name='角色')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'sys_user_role'
        verbose_name = '用户角色关联'
        verbose_name_plural = verbose_name
        unique_together = ['user', 'role']

    def __str__(self):
        return f'{self.user.username} - {self.role.name}'


class RolePermission(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE, verbose_name='角色')
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE, verbose_name='权限')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'sys_role_permission'
        verbose_name = '角色权限关联'
        verbose_name_plural = verbose_name
        unique_together = ['role', 'permission']

    def __str__(self):
        return f'{self.role.name} - {self.permission.name}'


class Menu(models.Model):
    MENU_TYPE_CHOICES = [
        ('menu', '菜单'),
        ('button', '按钮'),
        ('api', '接口'),
    ]
    
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, 
                              related_name='children', verbose_name='父菜单')
    name = models.CharField('菜单名称', max_length=50)
    code = models.CharField('菜单代码', max_length=100, unique=True)
    path = models.CharField('路由路径', max_length=200, blank=True, null=True)
    icon = models.CharField('图标', max_length=50, blank=True, null=True)
    menu_type = models.CharField('菜单类型', max_length=20, choices=MENU_TYPE_CHOICES, default='menu')
    sort = models.IntegerField('排序', default=0)
    is_active = models.BooleanField('是否启用', default=True)
    is_visible = models.BooleanField('是否显示', default=True)
    is_deleted = models.BooleanField('是否删除', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    permissions = models.ManyToManyField(
        Permission,
        through='MenuPermission',
        related_name='menus',
        verbose_name='权限'
    )

    class Meta:
        db_table = 'sys_menu'
        verbose_name = '菜单'
        verbose_name_plural = verbose_name
        ordering = ['sort', '-created_at']

    def __str__(self):
        return self.name


class MenuPermission(models.Model):
    menu = models.ForeignKey(Menu, on_delete=models.CASCADE, verbose_name='菜单')
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE, verbose_name='权限')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'sys_menu_permission'
        verbose_name = '菜单权限关联'
        verbose_name_plural = verbose_name
        unique_together = ['menu', 'permission']

    def __str__(self):
        return f'{self.menu.name} - {self.permission.name}'


class Department(models.Model):
    """
    部门
    """
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True,
                              related_name='children', verbose_name='上级部门')
    name = models.CharField('部门名称', max_length=100)
    code = models.CharField('部门编码', max_length=30, unique=True)
    description = models.TextField('描述', blank=True, null=True)
    manager = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='managed_departments', verbose_name='部门负责人')
    sort = models.IntegerField('排序', default=0)
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'sys_department'
        verbose_name = '部门'
        verbose_name_plural = verbose_name
        ordering = ['sort', 'code']
    
    def __str__(self):
        return self.name


class OperationLog(models.Model):
    LOG_TYPE_CHOICES = [
        ('login', '登录'),
        ('logout', '登出'),
        ('create', '新增'),
        ('update', '修改'),
        ('delete', '删除'),
        ('query', '查询'),
        ('export', '导出'),
        ('import', '导入'),
        ('other', '其他'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, 
                            related_name='operation_logs', verbose_name='操作用户')
    log_type = models.CharField('操作类型', max_length=20, choices=LOG_TYPE_CHOICES, default='other')
    module = models.CharField('操作模块', max_length=50, blank=True, null=True)
    content = models.TextField('操作内容', blank=True, null=True)
    request_method = models.CharField('请求方法', max_length=10, blank=True, null=True)
    request_url = models.CharField('请求URL', max_length=500, blank=True, null=True)
    request_params = models.TextField('请求参数', blank=True, null=True)
    response_data = models.TextField('响应数据', blank=True, null=True)
    ip_address = models.CharField('IP地址', max_length=50, blank=True, null=True)
    user_agent = models.CharField('用户代理', max_length=500, blank=True, null=True)
    status = models.BooleanField('操作状态', default=True)
    error_msg = models.TextField('错误信息', blank=True, null=True)
    duration = models.FloatField('执行时长(秒)', default=0)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'sys_operation_log'
        verbose_name = '操作日志'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.get_log_type_display()} - {self.created_at}'
