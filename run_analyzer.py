#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
run_analyzer.py - تحلیل و تولید گزارش از داده‌های دیتابیس
"""

import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))
os.environ['PYTHONPATH'] = str(PROJECT_ROOT)

from core.database import db
from modules.fund_analyzer.analyzer import FundAnalyzer
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    logger.info("=" * 60)
    logger.info("📊 Fund Analyzer")
    logger.info("=" * 60)
    
    if not db.test_connection():
        logger.error("❌ Cannot connect to database!")
        sys.exit(1)
    
    logger.info("✅ Database connected")
    
    # تولید گزارش
    logger.info("\n📊 Generating report...")
    analyzer = FundAnalyzer(db=db, output_dir="reports")
    
    START_DATE = "1405/04/21"
    END_DATE = "1405/05/10"
    
    result = analyzer.generate_report(START_DATE, END_DATE)
    
    if result['status'] == 'success':
        logger.info("\n✅ Report generated successfully!")
        logger.info(f"📄 Excel: {result['excel_file']}")
        logger.info(f"📈 Chart: {result['chart_file']}")
        logger.info(f"📊 Records: {result['records']}")
    else:
        logger.error(f"❌ Failed: {result.get('error', 'Unknown error')}")
        sys.exit(1)

if __name__ == '__main__':
    main()