import os
from dotenv import load_dotenv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(os.path.join(BASE_DIR, '.env'))

class Settings:
    # Database (AHROM)
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_PORT = int(os.getenv('DB_PORT', 3306))
    DB_USER = os.getenv('DB_USER', 'root')
    DB_PASSWORD = os.getenv('DB_PASSWORD', '')
    DB_NAME = os.getenv('DB_NAME', 'db')
    DB_TYPE = os.getenv('DB_TYPE', 'mysql')
    DB_ACTIVE = os.getenv('DB_ACTIVE', 'true').lower() == 'true'
    
    # Application
    APP_NAME = os.getenv('APP_NAME', 'Financial Dashboard')
    DEBUG = os.getenv('DEBUG', 'True') == 'True'
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    
    # Scraper
    SCRAPER_TIMEOUT = int(os.getenv('SCRAPER_TIMEOUT', 30))
    SCRAPER_RETRY = int(os.getenv('SCRAPER_RETRY', 3))
    SCRAPER_DELAY = int(os.getenv('SCRAPER_DELAY', 2))
    
    # Dashboard
    DASHBOARD_PORT = int(os.getenv('DASHBOARD_PORT', 5000))
    DASHBOARD_HOST = os.getenv('DASHBOARD_HOST', '0.0.0.0')

settings = Settings()