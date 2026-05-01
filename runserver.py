#!/usr/bin/env python
"""
Public ERP 系统启动脚本
"""
import os
import sys


def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    
    import django
    django.setup()
    
    from django.core.management import execute_from_command_line
    
    print("=" * 50)
    print("Public ERP 系统")
    print("=" * 50)
    print("\n启动开发服务器...")
    print("访问地址:")
    print("  管理后台: http://127.0.0.1:8000/admin/")
    print("  API文档: http://127.0.0.1:8000/swagger/")
    print("  Redoc文档: http://127.0.0.1:8000/redoc/")
    print("\n默认管理员账号:")
    print("  用户名: admin")
    print("  密码: admin123456")
    print("=" * 50 + "\n")
    
    execute_from_command_line(['manage.py', 'runserver', '0.0.0.0:8000'])


if __name__ == '__main__':
    main()
