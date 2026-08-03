#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sys
from pathlib import Path

# اضافه کردن مسیر پروژه
sys.path.insert(0, str(Path(__file__).resolve().parent))

from dashboard.app import app
from core.database import db
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    logger.info("=" * 60)
    logger.info("Starting Financial Dashboard")
    logger.info(f"Database: {db.database}@{db.host}:{db.port}")
    logger.info("=" * 60)
    
    # تست اتصال
    if not db.test_connection():
        logger.warning("Cannot connect to database! Dashboard may not work properly.")
    
    # اجرای داشبورد
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )

if __name__ == '__main__':
    main()