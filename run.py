#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))
os.environ['PYTHONPATH'] = str(PROJECT_ROOT)

from dotenv import load_dotenv
load_dotenv(PROJECT_ROOT / '.env')

from dashboard.app import app
from core.database import db
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

if __name__ == '__main__':
    PORT = 5003
    
    print("=" * 50)
    print("🚀 Financial Dashboard")
    print("=" * 50)
    
    if db.test_connection():
        logger.info("✅ Database connected")
    else:
        logger.warning("⚠️ Database connection failed")
    
    print(f"📍 http://localhost:{PORT}")
    print(f"📍 http://185.235.196.13:{PORT}")
    print("=" * 50)
    print("🛑 Press CTRL+C to stop")
    print("=" * 50)
    
    app.run(
        host='0.0.0.0',
        port=PORT,
        debug=True,
        use_reloader=False
    )