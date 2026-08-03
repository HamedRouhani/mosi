#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
run_fund_loader_tsetmc.py - بارگذاری داده‌های صندوق‌ها از TSETMC
"""

import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))
os.environ['PYTHONPATH'] = str(PROJECT_ROOT)

from core.database import db
from modules.leveraged_funds.tsetmc_loader import TSETMCLoader
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    logger.info("=" * 60)
    logger.info("📊 Fund Data Loader (TSETMC)")
    logger.info("=" * 60)
    
    if not db.test_connection():
        logger.error("❌ Cannot connect to database!")
        sys.exit(1)
    
    logger.info("✅ Database connected")
    
    loader = TSETMCLoader(db=db)
    
    logger.info("\n📥 Fetching data from TSETMC...")
    data = loader.fetch_all_funds_data()
    
    if data:
        logger.info(f"✅ Found {len(data)} funds")
        saved = loader.save_to_database(data)
        logger.info(f"✅ Saved {saved} records to database")
    else:
        logger.warning("⚠️ No data from TSETMC!")
        logger.info("\n📥 Creating sample data for testing...")
        saved = loader.create_sample_data()
        logger.info(f"✅ Created {saved} sample records")
    
    logger.info("=" * 60)
    logger.info("✅ Done!")
    logger.info("=" * 60)

if __name__ == '__main__':
    main()