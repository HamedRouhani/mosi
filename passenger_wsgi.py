#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
passenger_wsgi.py - براي اجراي اپليكيشن Flask روي cPanel با Passenger
"""

import os
import sys
import logging
from pathlib import Path

# ============================================
# تنظيم مسير پروژه
# ============================================

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))
os.environ['PYTHONPATH'] = str(PROJECT_ROOT)

# ============================================
# تنظيم كدگذاري (براي رفع خطاي Unicode)
# ============================================

# اين خط را براي رفع مشكل كدگذاري اضافه كنيد
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

# ============================================
# بارگذاري .env
# ============================================

try:
    from dotenv import load_dotenv
    env_file = PROJECT_ROOT / '.env'
    if env_file.exists():
        load_dotenv(env_file)
        print("Loaded .env from " + str(env_file))
    else:
        print(".env file not found")
except ImportError:
    print("python-dotenv not installed")

# ============================================
# تنظيم لاگ
# ============================================

LOG_DIR = PROJECT_ROOT / 'logs'
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_DIR / 'passenger.log', encoding='utf-8'),
    ]
)

logger = logging.getLogger(__name__)
logger.info("=" * 60)
logger.info("Starting Passenger WSGI Application")
logger.info("Project Root: " + str(PROJECT_ROOT))
logger.info("=" * 60)

# ============================================
# تست ديتابيس
# ============================================

def test_database():
    try:
        from core.database import db
        if db.test_connection():
            logger.info("Database connected: " + db.database + "@" + db.host + ":" + str(db.port))
            return True
        else:
            logger.warning("Database connection failed! Check .env")
            return False
    except Exception as e:
        logger.error("Database error: " + str(e))
        return False

# ============================================
# بارگذاري اپليكيشن
# ============================================

try:
    from dashboard.app import app as application
    
    # تست ديتابيس (اختياري)
    test_database()
    
    logger.info("Application loaded successfully!")
    logger.info("=" * 60)
    
except Exception as e:
    logger.error("Failed to load application: " + str(e))
    import traceback
    traceback.print_exc()
    
    # ايجاد يك اپليكيشن ساده براي نمايش خطا
    from flask import Flask
    application = Flask(__name__)
    
    @application.route('/')
    def error_page():
        return """
        <h1>Application Error</h1>
        <p>Failed to load application:</p>
        <pre style="background: #f5f5f5; padding: 15px; border-radius: 5px; overflow: auto;">
        """ + str(e) + """
        </pre>
        <hr>
        <p><strong>Project Root:</strong> """ + str(PROJECT_ROOT) + """</p>
        <p><strong>Python Path:</strong> """ + str(sys.path) + """</p>
        """