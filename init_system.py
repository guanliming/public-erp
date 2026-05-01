import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

sys.path.insert(0, str(BASE_DIR))

DB_CONFIG = {
    'host': '127.0.0.1',
    'port': 3306,
    'user': 'dawn',
    'password': '123456',
    'database': 'public_erp',
    'charset': 'utf8mb4',
}


def drop_and_create_database():
    """删除数据库并重新创建"""
    config = DB_CONFIG.copy()
    db_name = config.pop('database')
    
    try:
        try:
            import MySQLdb
            from MySQLdb.cursors import DictCursor
            print("使用 MySQLdb (mysqlclient) 连接数据库...")
        except ImportError:
            import pymysql
            from pymysql.cursors import DictCursor
            pymysql.install_as_MySQLdb()
            print("使用 pymysql 连接数据库...")
        
        connection = None
        try:
            connection = MySQLdb.connect(**config)
        except NameError:
            connection = pymysql.connect(
                host=config['host'],
                port=config['port'],
                user=config['user'],
                password=config['password'],
                charset=config['charset'],
                cursorclass=DictCursor
            )
        
        with connection.cursor() as cursor:
            cursor.execute(f"DROP DATABASE IF EXISTS `{db_name}`;")
            connection.commit()
            print(f"数据库 '{db_name}' 已删除（如果存在）")
            
            cursor.execute(f"CREATE DATABASE `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
            connection.commit()
            print(f"数据库 '{db_name}' 创建成功")
            
            cursor.execute(f"SHOW DATABASES LIKE '{db_name}';")
            if cursor.fetchone():
                print(f"数据库 '{db_name}' 已确认存在")
                
    except Exception as e:
        print(f"创建数据库失败: {e}")
        print("\n可能的解决方案:")
        print("1. 确保MySQL服务已启动")
        print("2. 确保用户名/密码正确 (dawn/123456)")
        print("3. 确保用户 'dawn' 有创建数据库的权限")
        sys.exit(1)
    finally:
        if connection:
            connection.close()


def delete_existing_migrations():
    """删除现有的迁移文件，保留 __init__.py"""
    apps_dir = BASE_DIR / 'apps'
    for app_dir in apps_dir.iterdir():
        if app_dir.is_dir():
            migrations_dir = app_dir / 'migrations'
            if migrations_dir.exists():
                for f in migrations_dir.iterdir():
                    if f.name != '__init__.py' and f.name.endswith('.py'):
                        f.unlink()
                        print(f"  删除迁移文件: {f.name}")


def run_migrations():
    """按照正确的顺序执行数据库迁移"""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    
    import django
    django.setup()
    
    from django.core.management import execute_from_command_line
    
    print("\n步骤 1: 删除现有的迁移文件...")
    delete_existing_migrations()
    
    print("\n步骤 2: 为 core 应用生成迁移（包含自定义 User 模型）...")
    execute_from_command_line(['manage.py', 'makemigrations', 'core'])
    
    print("\n步骤 3: 为 finance 应用生成迁移...")
    execute_from_command_line(['manage.py', 'makemigrations', 'finance'])
    
    print("\n步骤 4: 为其他应用生成迁移...")
    other_apps = ['crm', 'supply_chain', 'hr', 'production', 'project']
    for app in other_apps:
        print(f"  为 {app} 生成迁移...")
        try:
            execute_from_command_line(['manage.py', 'makemigrations', app])
        except SystemExit:
            print(f"  跳过 {app}（可能没有变更）")
    
    print("\n步骤 5: 执行迁移...")
    execute_from_command_line(['manage.py', 'migrate'])
    
    print("\n数据库迁移完成")


def create_superuser():
    """创建超级用户"""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    
    import django
    django.setup()
    
    from django.contrib.auth import get_user_model
    
    User = get_user_model()
    
    username = 'admin'
    email = 'admin@example.com'
    password = 'admin123456'
    
    if not User.objects.filter(username=username).exists():
        User.objects.create_superuser(
            username=username,
            email=email,
            password=password
        )
        print(f"超级用户创建成功:")
        print(f"  用户名: {username}")
        print(f"  密码: {password}")
        print(f"  邮箱: {email}")
    else:
        print(f"超级用户 '{username}' 已存在")


def init_initial_data():
    """初始化基础数据"""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    
    import django
    django.setup()
    
    from apps.finance.models import (
        AccountingPeriod, AccountCategory, Account, VoucherType
    )
    from datetime import date
    from dateutil.relativedelta import relativedelta
    
    print("正在初始化基础数据...")
    
    today = date.today()
    year = today.year
    month = today.month
    
    period_name = f"{year}年{month}月"
    start_date = date(year, month, 1)
    end_date = start_date + relativedelta(months=1) - relativedelta(days=1)
    
    period, created = AccountingPeriod.objects.get_or_create(
        year=year,
        period=month,
        defaults={
            'name': period_name,
            'start_date': start_date,
            'end_date': end_date,
            'status': 'active',
            'is_closed': False
        }
    )
    if created:
        print(f"  创建会计期间: {period_name}")
    
    categories_data = [
        {'name': '资产类', 'code': '1', 'category_type': 'asset', 'balance_direction': 'debit'},
        {'name': '负债类', 'code': '2', 'category_type': 'liability', 'balance_direction': 'credit'},
        {'name': '权益类', 'code': '3', 'category_type': 'equity', 'balance_direction': 'credit'},
        {'name': '成本类', 'code': '4', 'category_type': 'cost', 'balance_direction': 'debit'},
        {'name': '收入类', 'code': '5', 'category_type': 'revenue', 'balance_direction': 'credit'},
        {'name': '费用类', 'code': '6', 'category_type': 'expense', 'balance_direction': 'debit'},
    ]
    
    for cat_data in categories_data:
        cat, created = AccountCategory.objects.get_or_create(
            code=cat_data['code'],
            defaults=cat_data
        )
        if created:
            print(f"  创建科目分类: {cat_data['name']}")
    
    accounts_data = [
        {'code': '1001', 'name': '库存现金', 'account_type': 'asset', 'level': 1, 'balance_direction': 'debit', 'is_cash_account': True},
        {'code': '1002', 'name': '银行存款', 'account_type': 'asset', 'level': 1, 'balance_direction': 'debit', 'is_bank_account': True},
        {'code': '1101', 'name': '应收账款', 'account_type': 'asset', 'level': 1, 'balance_direction': 'debit', 'is_customer_account': True},
        {'code': '1202', 'name': '其他应收款', 'account_type': 'asset', 'level': 1, 'balance_direction': 'debit', 'is_employee_account': True},
        {'code': '1401', 'name': '原材料', 'account_type': 'asset', 'level': 1, 'balance_direction': 'debit'},
        {'code': '1405', 'name': '库存商品', 'account_type': 'asset', 'level': 1, 'balance_direction': 'debit'},
        {'code': '1601', 'name': '固定资产', 'account_type': 'asset', 'level': 1, 'balance_direction': 'debit'},
        {'code': '1602', 'name': '累计折旧', 'account_type': 'asset', 'level': 1, 'balance_direction': 'credit'},
        {'code': '1604', 'name': '在建工程', 'account_type': 'asset', 'level': 1, 'balance_direction': 'debit'},
        {'code': '1901', 'name': '待处理财产损溢', 'account_type': 'asset', 'level': 1, 'balance_direction': 'debit'},
        
        {'code': '2001', 'name': '短期借款', 'account_type': 'liability', 'level': 1, 'balance_direction': 'credit'},
        {'code': '2201', 'name': '应付票据', 'account_type': 'liability', 'level': 1, 'balance_direction': 'credit'},
        {'code': '2202', 'name': '应付账款', 'account_type': 'liability', 'level': 1, 'balance_direction': 'credit', 'is_supplier_account': True},
        {'code': '2211', 'name': '应付职工薪酬', 'account_type': 'liability', 'level': 1, 'balance_direction': 'credit'},
        {'code': '2221', 'name': '应交税费', 'account_type': 'liability', 'level': 1, 'balance_direction': 'credit'},
        {'code': '2241', 'name': '其他应付款', 'account_type': 'liability', 'level': 1, 'balance_direction': 'credit'},
        {'code': '2501', 'name': '长期借款', 'account_type': 'liability', 'level': 1, 'balance_direction': 'credit'},
        
        {'code': '3001', 'name': '实收资本', 'account_type': 'equity', 'level': 1, 'balance_direction': 'credit'},
        {'code': '3002', 'name': '资本公积', 'account_type': 'equity', 'level': 1, 'balance_direction': 'credit'},
        {'code': '3101', 'name': '盈余公积', 'account_type': 'equity', 'level': 1, 'balance_direction': 'credit'},
        {'code': '3103', 'name': '本年利润', 'account_type': 'equity', 'level': 1, 'balance_direction': 'credit'},
        {'code': '3104', 'name': '利润分配', 'account_type': 'equity', 'level': 1, 'balance_direction': 'credit'},
        
        {'code': '4001', 'name': '生产成本', 'account_type': 'cost', 'level': 1, 'balance_direction': 'debit'},
        {'code': '4101', 'name': '制造费用', 'account_type': 'cost', 'level': 1, 'balance_direction': 'debit'},
        
        {'code': '5001', 'name': '主营业务收入', 'account_type': 'revenue', 'level': 1, 'balance_direction': 'credit'},
        {'code': '5051', 'name': '其他业务收入', 'account_type': 'revenue', 'level': 1, 'balance_direction': 'credit'},
        {'code': '5111', 'name': '投资收益', 'account_type': 'revenue', 'level': 1, 'balance_direction': 'credit'},
        {'code': '5301', 'name': '营业外收入', 'account_type': 'revenue', 'level': 1, 'balance_direction': 'credit'},
        
        {'code': '5401', 'name': '主营业务成本', 'account_type': 'expense', 'level': 1, 'balance_direction': 'debit'},
        {'code': '5402', 'name': '税金及附加', 'account_type': 'expense', 'level': 1, 'balance_direction': 'debit'},
        {'code': '5403', 'name': '其他业务成本', 'account_type': 'expense', 'level': 1, 'balance_direction': 'debit'},
        {'code': '5601', 'name': '销售费用', 'account_type': 'expense', 'level': 1, 'balance_direction': 'debit'},
        {'code': '5602', 'name': '管理费用', 'account_type': 'expense', 'level': 1, 'balance_direction': 'debit'},
        {'code': '5603', 'name': '财务费用', 'account_type': 'expense', 'level': 1, 'balance_direction': 'debit'},
        {'code': '5711', 'name': '营业外支出', 'account_type': 'expense', 'level': 1, 'balance_direction': 'debit'},
        {'code': '5801', 'name': '所得税费用', 'account_type': 'expense', 'level': 1, 'balance_direction': 'debit'},
    ]
    
    for acc_data in accounts_data:
        category_code = acc_data['code'][0]
        try:
            category = AccountCategory.objects.get(code=category_code)
            acc_data['category'] = category
            acc, created = Account.objects.get_or_create(
                code=acc_data['code'],
                defaults=acc_data
            )
            if created:
                print(f"  创建会计科目: {acc_data['code']} - {acc_data['name']}")
        except AccountCategory.DoesNotExist:
            print(f"  警告: 找不到科目分类 '{category_code}', 跳过科目 {acc_data['code']}")
    
    voucher_types_data = [
        {'name': '记账凭证', 'code': '记', 'prefix': '记', 'sort': 1},
        {'name': '收款凭证', 'code': '收', 'prefix': '收', 'sort': 2},
        {'name': '付款凭证', 'code': '付', 'prefix': '付', 'sort': 3},
        {'name': '转账凭证', 'code': '转', 'prefix': '转', 'sort': 4},
    ]
    
    for vt_data in voucher_types_data:
        vt, created = VoucherType.objects.get_or_create(
            code=vt_data['code'],
            defaults=vt_data
        )
        if created:
            print(f"  创建凭证类型: {vt_data['name']}")
    
    print("基础数据初始化完成")


if __name__ == '__main__':
    print("=" * 50)
    print("Public ERP 系统初始化")
    print("=" * 50)
    
    print("\n【警告】此脚本将删除并重新创建数据库!")
    print("数据库中所有现有数据将被清除!")
    
    print("\n1. 删除并重新创建数据库...")
    drop_and_create_database()
    
    print("\n2. 执行数据库迁移...")
    run_migrations()
    
    print("\n3. 创建超级用户...")
    create_superuser()
    
    print("\n4. 初始化基础数据...")
    init_initial_data()
    
    print("\n" + "=" * 50)
    print("初始化完成!")
    print("=" * 50)
    print("\n访问地址:")
    print("  管理后台: http://127.0.0.1:8000/admin/")
    print("  API文档: http://127.0.0.1:8000/swagger/")
    print("  Redoc文档: http://127.0.0.1:8000/redoc/")
    print("\n默认管理员账号:")
    print("  用户名: admin")
    print("  密码: admin123456")
