from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from .models import User, Role, Menu, OperationLog, MenuPermission


User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    roles = serializers.SerializerMethodField()
    role_names = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'phone', 'first_name', 'last_name', 
                  'avatar', 'gender', 'department', 'position', 'is_active', 'is_staff', 
                  'is_superuser', 'is_deleted', 'roles', 'role_names', 'last_login', 'date_joined',
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'is_superuser', 'is_deleted', 'last_login', 'date_joined', 
                           'created_at', 'updated_at']
        extra_kwargs = {'password': {'write_only': True}}
    
    def get_roles(self, obj):
        return [{'id': role.id, 'name': role.name, 'code': role.code} for role in obj.roles.all()]
    
    def get_role_names(self, obj):
        return [role.name for role in obj.roles.all()]


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'phone', 'password', 'first_name', 'last_name',
                  'avatar', 'gender', 'department', 'position', 'is_active', 'is_staff']
        extra_kwargs = {'password': {'write_only': True}}
    
    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user
    
    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class UserPasswordResetSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True, required=True)
    new_password = serializers.CharField(write_only=True, min_length=6, required=True)
    
    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError('原密码错误')
        return value


class RoleSerializer(serializers.ModelSerializer):
    user_count = serializers.SerializerMethodField()
    permission_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Role
        fields = ['id', 'name', 'code', 'description', 'is_active', 'is_deleted', 
                  'user_count', 'permission_count', 'created_at', 'updated_at']
        read_only_fields = ['id', 'is_deleted', 'created_at', 'updated_at']
    
    def get_user_count(self, obj):
        return obj.users.count()
    
    def get_permission_count(self, obj):
        return obj.permissions.count()


class RoleCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ['id', 'name', 'code', 'description', 'is_active']


class MenuSerializer(serializers.ModelSerializer):
    children = serializers.SerializerMethodField()
    parent_name = serializers.CharField(source='parent.name', read_only=True)
    
    class Meta:
        model = Menu
        fields = ['id', 'parent', 'parent_name', 'name', 'code', 'path', 'icon', 
                  'menu_type', 'sort', 'is_active', 'is_visible', 'is_deleted', 
                  'children', 'created_at', 'updated_at']
        read_only_fields = ['id', 'is_deleted', 'created_at', 'updated_at']
    
    def get_children(self, obj):
        children = obj.children.filter(is_deleted=False, is_active=True).order_by('sort')
        return MenuSerializer(children, many=True, context=self.context).data


class MenuTreeSerializer(serializers.ModelSerializer):
    children = serializers.SerializerMethodField()
    
    class Meta:
        model = Menu
        fields = ['id', 'parent', 'name', 'code', 'path', 'icon', 'menu_type', 
                  'sort', 'is_active', 'is_visible', 'children']
    
    def get_children(self, obj):
        children = obj.children.filter(is_deleted=False).order_by('sort')
        return MenuTreeSerializer(children, many=True, context=self.context).data


class OperationLogSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = OperationLog
        fields = ['id', 'user', 'username', 'log_type', 'module', 'content', 
                  'request_method', 'request_url', 'request_params', 'response_data',
                  'ip_address', 'user_agent', 'status', 'error_msg', 'duration', 'created_at']
        read_only_fields = fields


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ['id', 'name', 'codename', 'content_type']


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(required=True)
    password = serializers.CharField(required=True, write_only=True)
    
    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')
        
        if username and password:
            try:
                user = User.objects.get(username=username)
            except User.DoesNotExist:
                raise serializers.ValidationError('用户名或密码错误')
            
            if not user.is_active:
                raise serializers.ValidationError('用户已被禁用')
            
            if not user.check_password(password):
                raise serializers.ValidationError('用户名或密码错误')
            
            attrs['user'] = user
        else:
            raise serializers.ValidationError('请提供用户名和密码')
        
        return attrs


class UserInfoSerializer(serializers.ModelSerializer):
    roles = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()
    menus = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'phone', 'first_name', 'last_name',
                  'avatar', 'gender', 'department', 'position', 'is_superuser',
                  'roles', 'permissions', 'menus']
    
    def get_roles(self, obj):
        return [{'id': role.id, 'name': role.name, 'code': role.code} for role in obj.roles.all()]
    
    def get_permissions(self, obj):
        if obj.is_superuser:
            permissions = Permission.objects.all()
        else:
            permissions = Permission.objects.filter(roles__in=obj.roles.all()).distinct()
        return [{'id': perm.id, 'name': perm.name, 'codename': perm.codename} for perm in permissions]
    
    def get_menus(self, obj):
        if obj.is_superuser:
            menus = Menu.objects.filter(menu_type='menu', is_deleted=False, is_active=True, is_visible=True)
        else:
            menu_ids = MenuPermission.objects.filter(
                menu__menu_type='menu',
                menu__is_deleted=False,
                menu__is_active=True,
                menu__is_visible=True,
                permission__roles__in=obj.roles.all()
            ).values_list('menu_id', flat=True).distinct()
            menus = Menu.objects.filter(id__in=menu_ids)
        
        root_menus = menus.filter(parent=None).order_by('sort')
        return MenuTreeSerializer(root_menus, many=True, context=self.context).data
