#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
run_daily_updater.py - جاب روزانه برای به‌روزرسانی داده‌های صندوق‌ها
این اسکریپت هر روز ساعت 21:00 اجرا می‌شود
"""

import os
import sys
from pathlib import Path
from datetime import datetime
import logging

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))
os.environ['PYTHONPATH'] = str(PROJECT_ROOT)

from core.database import db
from modules.leveraged_funds.tsetmc_loader import TSETMCLoader

# تنظیم لاگ
LOG_DIR = PROJECT_ROOT / 'logs'
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_DIR / f'daily_updater_{datetime.now().strftime("%Y%m%d")}.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def main():
    logger.info("=" * 60)
    logger.info(f"📊 Daily Updater - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 60)
    
    # تست اتصال به دیتابیس
    if not db.test_connection():
        logger.error("❌ Cannot connect to database!")
        return False
    
    logger.info("✅ Database connected")
    
    # بارگذاری داده‌ها
    loader = TSETMCLoader(db=db)
    
    logger.info("\n📥 Fetching data from TSETMC...")
    data = loader.fetch_all_funds_data()
    
    if data:
        logger.info(f"✅ Found {len(data)} funds")
        saved = loader.save_to_database(data)
        logger.info(f"✅ Saved {saved} records to database")
        
        # محاسبه میانگین روزانه
        from core.models import AhromDailyAverage
        today = datetime.now().date()
        avg_count = AhromDailyAverage.calculate_and_save(today)
        logger.info(f"✅ Daily average calculated: {avg_count} funds")
        
        logger.info("=" * 60)
        logger.info("✅ Daily update completed successfully!")
        logger.info("=" * 60)
        return True
    else:
        logger.warning("⚠️ No data from TSETMC!")
        logger.info("=" * 60)
        logger.info("⚠️ Daily update failed - no data received")
        logger.info("=" * 60)
        return False

if __name__ == '__main__':
    main()