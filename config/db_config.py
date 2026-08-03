import os
from dotenv import load_dotenv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(os.path.join(BASE_DIR, '.env'))

class DatabaseConfig:
    # تنظیمات دیتابیس
    HOST = os.getenv('DB_HOST', 'localhost')
    PORT = int(os.getenv('DB_PORT', 3306))
    USER = os.getenv('DB_USER', 'root')
    PASSWORD = os.getenv('DB_PASSWORD', '')
    DATABASE = os.getenv('DB_NAME', '')
    DB_TYPE = os.getenv('DB_TYPE', 'mysql')
    ACTIVE = os.getenv('DB_ACTIVE', 'true').lower() == 'true'
    CHARSET = 'utf8mb4'
    
    # سوکت MySQL (برای هاست‌های cPanel)
    UNIX_SOCKET = os.getenv('DB_UNIX_SOCKET', '/tmp/mysql.sock')

db_config = DatabaseConfig()