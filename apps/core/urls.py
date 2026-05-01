from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    UserViewSet, RoleViewSet, MenuViewSet, PermissionViewSet,
    OperationLogViewSet, LoginView, LogoutView, UserInfoView,
    PasswordChangeView
)

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')
router.register(r'roles', RoleViewSet, basename='role')
router.register(r'menus', MenuViewSet, basename='menu')
router.register(r'permissions', PermissionViewSet, basename='permission')
router.register(r'operation-logs', OperationLogViewSet, basename='operation-log')

urlpatterns = [
    path('', include(router.urls)),
    
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('user-info/', UserInfoView.as_view(), name='user-info'),
    path('change-password/', PasswordChangeView.as_view(), name='change-password'),
]
