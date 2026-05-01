from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Role, UserRole, RolePermission, Menu, MenuPermission, OperationLog


@admin.register(User)
class UserAdmin(UserAdmin):
    list_display = ['id', 'username', 'email', 'phone', 'is_active', 'is_staff', 'is_deleted', 'created_at']
    list_filter = ['is_active', 'is_staff', 'is_deleted', 'created_at']
    search_fields = ['username', 'email', 'phone']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = UserAdmin.fieldsets + (
        ('额外信息', {'fields': ('phone', 'avatar', 'gender', 'department', 'position', 'is_deleted')}),
    )
    list_per_page = 20


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'code', 'is_active', 'is_deleted', 'created_at']
    list_filter = ['is_active', 'is_deleted', 'created_at']
    search_fields = ['name', 'code']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 20


@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'role', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'role__name']
    readonly_fields = ['created_at']
    list_per_page = 20


@admin.register(RolePermission)
class RolePermissionAdmin(admin.ModelAdmin):
    list_display = ['id', 'role', 'permission', 'created_at']
    list_filter = ['created_at']
    search_fields = ['role__name', 'permission__name']
    readonly_fields = ['created_at']
    list_per_page = 20


@admin.register(Menu)
class MenuAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'code', 'parent', 'menu_type', 'sort', 'is_active', 'is_visible', 'is_deleted']
    list_filter = ['menu_type', 'is_active', 'is_visible', 'is_deleted']
    search_fields = ['name', 'code', 'path']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 20


@admin.register(MenuPermission)
class MenuPermissionAdmin(admin.ModelAdmin):
    list_display = ['id', 'menu', 'permission', 'created_at']
    list_filter = ['created_at']
    search_fields = ['menu__name', 'permission__name']
    readonly_fields = ['created_at']
    list_per_page = 20


@admin.register(OperationLog)
class OperationLogAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'log_type', 'module', 'status', 'duration', 'created_at']
    list_filter = ['log_type', 'status', 'created_at']
    search_fields = ['user__username', 'module', 'content', 'request_url']
    readonly_fields = ['created_at']
    list_per_page = 20
