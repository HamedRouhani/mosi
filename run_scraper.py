#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import sys
import warnings
from pathlib import Path

# غیرفعال کردن هشدارهای requests
warnings.filterwarnings("ignore")

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))
os.environ['PYTHONPATH'] = str(PROJECT_ROOT)

from modules.leveraged_funds.scraper import LeveragedFundScraper
from core.database import db
import logging

# تنظیم لاگ
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scraper.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def main():
    logger.info("=" * 60)
    logger.info("🚀 Starting Leveraged Funds Scraper")
    logger.info(f"🗄️  Database: {db.database}@{db.host}:{db.port}")
    logger.info("=" * 60)
    
    # تست اتصال به دیتابیس
    if not db.test_connection():
        logger.error("❌ Cannot connect to database! Exiting...")
        sys.exit(1)
    
    logger.info("✅ Database connected successfully")
    
    # اجرای اسکرپر
    try:
        scraper = LeveragedFundScraper()
        results = scraper.scrape_all()
        
        # خلاصه نهایی
        success = len([r for r in results if r['status'] == 'success'])
        failed = len([r for r in results if r['status'] == 'failed'])
        
        logger.info("\n" + "=" * 60)
        logger.info("✅ Scraper finished!")
        logger.info("=" * 60)
        logger.info(f"📈 Successful: {success}")
        logger.info(f"❌ Failed: {failed}")
        logger.info("=" * 60)
        
        if failed > 0:
            failed_codes = [r['fund_code'] for r in results if r['status'] == 'failed']
            logger.warning(f"⚠️ Failed funds: {failed_codes}")
        
        return results
        
    except Exception as e:
        logger.error(f"❌ Scraper failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()