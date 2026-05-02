from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.models import Group, Permission
from django.db.models import Q
from django_filters.rest_framework import DjangoFilterBackend
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import User, Role, Menu, OperationLog
from .serializers import (
    UserSerializer, UserCreateSerializer, UserPasswordResetSerializer,
    RoleSerializer, RoleCreateSerializer, MenuSerializer, MenuTreeSerializer,
    OperationLogSerializer, PermissionSerializer, LoginSerializer, UserInfoSerializer
)


User = get_user_model()


class UserViewSet(viewsets.ModelViewSet):
    """
    用户管理视图集
    """
    queryset = User.objects.filter(is_deleted=False).order_by('-created_at')
    serializer_class = UserSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['is_active', 'is_staff', 'department']
    search_fields = ['username', 'email', 'phone', 'first_name', 'last_name']
    
    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return UserCreateSerializer
        return UserSerializer
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_deleted = True
        instance.is_active = False
        instance.save()
        return Response(status=status.HTTP_204_NO_CONTENT)
    
    @action(detail=True, methods=['post'], url_path='reset-password')
    def reset_password(self, request, pk=None):
        user = self.get_object()
        new_password = request.data.get('new_password')
        if not new_password or len(new_password) < 6:
            return Response({'error': '密码长度至少6位'}, status=status.HTTP_400_BAD_REQUEST)
        user.set_password(new_password)
        user.save()
        return Response({'message': '密码重置成功'})


class RoleViewSet(viewsets.ModelViewSet):
    """
    角色管理视图集
    """
    queryset = Role.objects.filter(is_deleted=False).order_by('-created_at')
    serializer_class = RoleSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['is_active']
    search_fields = ['name', 'code']
    
    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return RoleCreateSerializer
        return RoleSerializer
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_deleted = True
        instance.is_active = False
        instance.save()
        return Response(status=status.HTTP_204_NO_CONTENT)
    
    @action(detail=True, methods=['post'], url_path='assign-users')
    def assign_users(self, request, pk=None):
        role = self.get_object()
        user_ids = request.data.get('user_ids', [])
        users = User.objects.filter(id__in=user_ids, is_deleted=False)
        role.users.set(users)
        return Response({'message': '用户分配成功', 'count': users.count()})
    
    @action(detail=True, methods=['post'], url_path='assign-permissions')
    def assign_permissions(self, request, pk=None):
        role = self.get_object()
        permission_ids = request.data.get('permission_ids', [])
        permissions = Permission.objects.filter(id__in=permission_ids)
        role.permissions.set(permissions)
        return Response({'message': '权限分配成功', 'count': permissions.count()})


class MenuViewSet(viewsets.ModelViewSet):
    """
    菜单管理视图集
    """
    queryset = Menu.objects.filter(is_deleted=False).order_by('sort', '-created_at')
    serializer_class = MenuSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['menu_type', 'is_active', 'is_visible']
    search_fields = ['name', 'code', 'path']
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_deleted = True
        instance.is_active = False
        instance.save()
        return Response(status=status.HTTP_204_NO_CONTENT)
    
    @action(detail=False, methods=['get'], url_path='tree')
    def get_menu_tree(self, request):
        root_menus = Menu.objects.filter(parent=None, is_deleted=False).order_by('sort')
        serializer = MenuTreeSerializer(root_menus, many=True)
        return Response(serializer.data)


class PermissionViewSet(viewsets.ReadOnlyModelViewSet):
    """
    权限列表视图集
    """
    queryset = Permission.objects.all().order_by('content_type__app_label', 'codename')
    serializer_class = PermissionSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['content_type__app_label']
    search_fields = ['name', 'codename']


class OperationLogViewSet(viewsets.ReadOnlyModelViewSet):
    """
    操作日志视图集
    """
    queryset = OperationLog.objects.all().order_by('-created_at')
    serializer_class = OperationLogSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['log_type', 'module', 'status']
    search_fields = ['user__username', 'content', 'request_url']


class LoginView(APIView):
    """
    用户登录视图
    """
    permission_classes = [permissions.AllowAny]
    serializer_class = LoginSerializer
    
    @swagger_auto_schema(
        request_body=LoginSerializer,
        responses={
            200: openapi.Response(
                description='登录成功',
                examples={
                    'application/json': {
                        'code': 200,
                        'message': '登录成功',
                        'data': {
                            'access': 'eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...',
                            'refresh': 'eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...',
                            'user': {
                                'id': 1,
                                'username': 'admin',
                                'email': 'admin@example.com'
                            }
                        }
                    }
                }
            )
        }
    )
    def post(self, request):
        import logging
        logger = logging.getLogger(__name__)
        
        try:
            username = request.data.get('username', 'N/A')
            logger.info(f'[Login] Login attempt from user: {username}')
            
            serializer = LoginSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            
            user = serializer.validated_data['user']
            logger.info(f'[Login] User authenticated successfully: {user.username}')
            
            refresh = RefreshToken.for_user(user)
            
            OperationLog.objects.create(
                user=user,
                log_type='login',
                module='认证',
                content=f'用户 {user.username} 登录系统',
                request_method='POST',
                request_url=request.path,
                ip_address=request.META.get('REMOTE_ADDR'),
                user_agent=request.META.get('HTTP_USER_AGENT'),
                status=True
            )
            
            user_serializer = UserSerializer(user)
            
            logger.info(f'[Login] Login successful for user: {user.username}')
            
            return Response({
                'code': 200,
                'message': '登录成功',
                'data': {
                    'access': str(refresh.access_token),
                    'refresh': str(refresh),
                    'user': user_serializer.data
                }
            })
            
        except Exception as e:
            logger.error(f'[Login] Login failed: {str(e)}', exc_info=True)
            return Response(
                {'code': 401, 'message': f'登录失败: {str(e)}'},
                status=status.HTTP_401_UNAUTHORIZED
            )


class LogoutView(APIView):
    """
    用户登出视图
    """
    def post(self, request):
        import logging
        logger = logging.getLogger(__name__)
        
        try:
            user = request.user
            logger.info(f'[Logout] User logout attempt: {user.username if user.is_authenticated else "Anonymous"}')
            
            if user.is_authenticated:
                OperationLog.objects.create(
                    user=user,
                    log_type='logout',
                    module='认证',
                    content=f'用户 {user.username} 登出系统',
                    request_method='POST',
                    request_url=request.path,
                    ip_address=request.META.get('REMOTE_ADDR'),
                    user_agent=request.META.get('HTTP_USER_AGENT'),
                    status=True
                )
                
                logger.info(f'[Logout] User logged out successfully: {user.username}')
            
            return Response({
                'code': 200,
                'message': '登出成功'
            })
            
        except Exception as e:
            logger.error(f'[Logout] Logout failed: {str(e)}', exc_info=True)
            return Response(
                {'code': 500, 'message': f'登出失败: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class UserInfoView(APIView):
    """
    获取当前用户信息
    """
    def get(self, request):
        import logging
        logger = logging.getLogger(__name__)
        
        try:
            user = request.user
            logger.info(f'[UserInfo] Getting user info for: {user.username if user.is_authenticated else "Anonymous"}')
            
            serializer = UserInfoSerializer(user)
            return Response({
                'code': 200,
                'message': '获取成功',
                'data': serializer.data
            })
            
        except Exception as e:
            logger.error(f'[UserInfo] Failed to get user info: {str(e)}', exc_info=True)
            return Response(
                {'code': 500, 'message': f'获取用户信息失败: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class PasswordChangeView(APIView):
    """
    修改密码视图
    """
    def post(self, request):
        serializer = UserPasswordResetSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        
        user = request.user
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        
        OperationLog.objects.create(
            user=user,
            log_type='update',
            module='个人中心',
            content=f'用户 {user.username} 修改了密码',
            request_method='POST',
            request_url=request.path,
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT'),
            status=True
        )
        
        return Response({
            'code': 200,
            'message': '密码修改成功'
        })
