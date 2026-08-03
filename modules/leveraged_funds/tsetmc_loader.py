# -*- coding: utf-8 -*-
"""
tsetmc_loader.py - دریافت داده‌های صندوق‌ها از API رسمی TSETMC
"""

import logging
import requests
import pandas as pd
from datetime import datetime, timedelta
import time
import json
import random

logger = logging.getLogger(__name__)

class TSETMCLoader:
    """دریافت داده‌های صندوق‌ها از API رسمی TSETMC"""
    
    BASE_URL = "https://cdn.tsetmc.com/api"
    FUND_LIST_URL = "/Fund/GetFunds/"
    
    FUND_TYPES = {
        'equity': 6,
        'fixed_income': 4,
        'gold': 5,
        'mixed': 7,
    }
    
    # نگاشت صندوق‌های اهرمی
    LEVERAGED_FUNDS = {
        'TAVAN': {'name': 'صندوق اهرمی توان', 'symbol': 'توان'},
        'KIAN': {'name': 'صندوق اهرمی کیان', 'symbol': 'کیان'},
        'SHETAB': {'name': 'صندوق اهرمی شتاب', 'symbol': 'شتاب'},
        'NARENJ': {'name': 'صندوق اهرمی نارنج', 'symbol': 'نارنج'},
        'AHROM1': {'name': 'صندوق اهرمی احروم ۱', 'symbol': 'اهرم1'},
        'AHROM2': {'name': 'صندوق اهرمی احروم ۲', 'symbol': 'اهرم2'},
        'AHROM3': {'name': 'صندوق اهرمی احروم ۳', 'symbol': 'اهرم3'},
        'JAHESH': {'name': 'صندوق اهرمی جهش', 'symbol': 'جهش'},
        'MOJ': {'name': 'صندوق اهرمی موج', 'symbol': 'موج'}
    }
    
    def __init__(self, db=None):
        self.db = db
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'application/json',
            'Accept-Language': 'fa-IR,fa;q=0.9',
            'Connection': 'keep-alive',
        })
        self.timeout = 30
    
    def fetch_funds(self, fund_type='equity'):
        """دریافت لیست صندوق‌ها از TSETMC"""
        try:
            url = self.BASE_URL + self.FUND_LIST_URL + str(self.FUND_TYPES.get(fund_type, 6))
            logger.info(f"📊 Fetching {fund_type} funds from TSETMC...")
            
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            
            if data and 'data' in data:
                funds = data['data']
                logger.info(f"✅ Found {len(funds)} {fund_type} funds")
                return funds
            
            return None
            
        except requests.Timeout:
            logger.warning(f"⏰ Timeout fetching {fund_type} funds")
            return None
        except Exception as e:
            logger.error(f"❌ Error fetching funds: {e}")
            return None
    
    def fetch_fund_daily_data(self, fund_id, days=30):
        """دریافت داده‌های روزانه یک صندوق"""
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            start = start_date.strftime('%Y%m%d')
            end = end_date.strftime('%Y%m%d')
            
            url = f"{self.BASE_URL}/Fund/GetFundDailyInfo/{fund_id}/{start}/{end}"
            
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            
            if data and 'data' in data:
                return data['data']
            
            return None
            
        except Exception as e:
            logger.error(f"Error fetching daily data: {e}")
            return None
    
    def fetch_all_funds_data(self):
        """دریافت داده‌های تمام صندوق‌های اهرمی"""
        fund_data = []
        
        funds = self.fetch_funds('equity')
        
        if not funds:
            logger.warning("⚠️ No funds received from TSETMC")
            return None
        
        # پیدا کردن صندوق‌های اهرمی
        ahrom_funds = []
        for fund in funds:
            fund_name = fund.get('name', '')
            fund_symbol = fund.get('symbol', '')
            
            for code, info in self.LEVERAGED_FUNDS.items():
                if info['symbol'] in fund_name or info['symbol'] in fund_symbol:
                    ahrom_funds.append({
                        'id': fund.get('id'),
                        'code': code,
                        'name': fund_name,
                        'symbol': fund_symbol,
                    })
                    break
        
        logger.info(f"✅ Found {len(ahrom_funds)} leveraged funds")
        
        # دریافت داده‌های روزانه
        for fund in ahrom_funds:
            try:
                daily_data = self.fetch_fund_daily_data(fund['id'])
                
                if daily_data and len(daily_data) > 0:
                    last_data = daily_data[-1]
                    
                    fund_data.append({
                        'fund_code': fund['code'],
                        'fund_name': fund['name'],
                        'symbol': fund['symbol'],
                        'nav': last_data.get('nav', 0),
                        'total_assets': last_data.get('totalAssets', 0),
                        'unit_count': last_data.get('unitCount', 0),
                        'return_rate': last_data.get('returnRate', 0),
                    })
                    
                    logger.debug(f"✅ Data for {fund['code']}: NAV={last_data.get('nav', 0)}")
                
                time.sleep(0.5)
                
            except Exception as e:
                logger.error(f"Error fetching data for {fund.get('code')}: {e}")
        
        return fund_data if fund_data else None
    
    def save_to_database(self, fund_data):
        """ذخیره داده‌ها در دیتابیس"""
        if not fund_data:
            logger.warning("No data to save")
            return 0
        
        from core.models import AhromFund, AhromDailyData, AhromDailyAverage
        
        saved = 0
        today = datetime.now().date()
        
        for item in fund_data:
            try:
                AhromFund.create(
                    fund_code=item['fund_code'],
                    fund_name=item['fund_name'],
                    fund_type='leveraged',
                    website_url=None
                )
                
                fund = AhromFund.get_by_code(item['fund_code'])
                if not fund:
                    continue
                
                fund_id = fund['id']
                
                daily_data = {
                    'stock_percent': 0,
                    'bond_percent': 0,
                    'fund_units_percent': 0,
                    'certificate_percent': 0,
                    'bank_deposit_percent': 0,
                    'cash_percent': 0,
                    'other_assets_percent': 0,
                    'total_assets_billion': item.get('total_assets', 0) / 1000000000 if item.get('total_assets') else 0,
                    'net_asset_value': item.get('nav', 0),
                    'unit_price': 0
                }
                
                AhromDailyData.create_or_update(fund_id, today, daily_data)
                saved += 1
                
            except Exception as e:
                logger.error(f"Error saving {item.get('fund_code')}: {e}")
        
        # محاسبه میانگین روزانه
        if saved > 0:
            try:
                AhromDailyAverage.calculate_and_save(today)
                logger.info(f"✅ Daily average calculated for {today}")
            except Exception as e:
                logger.error(f"Error calculating average: {e}")
        
        logger.info(f"✅ Saved {saved} records to database")
        return saved
    
    def create_sample_data(self):
        """ایجاد داده‌های نمونه برای تست"""
        from core.models import AhromFund, AhromDailyData, AhromDailyAverage
        
        logger.info("📊 Creating sample data for testing...")
        
        funds = AhromFund.get_all_active()
        
        if not funds:
            logger.error("❌ No funds found in database!")
            return 0
        
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=20)
        
        saved = 0
        for fund in funds:
            fund_id = fund['id']
            current_date = start_date
            
            while current_date <= end_date:
                stock = random.uniform(15, 35)
                bond = random.uniform(15, 30)
                fund_units = random.uniform(5, 15)
                certificate = random.uniform(5, 15)
                bank_deposit = random.uniform(5, 20)
                cash = random.uniform(3, 10)
                other = 100 - (stock + bond + fund_units + certificate + bank_deposit + cash)
                
                if other < 0:
                    other = 0
                    stock = 30
                    bond = 25
                    fund_units = 15
                    certificate = 10
                    bank_deposit = 10
                    cash = 5
                    other = 5
                
                data = {
                    'stock_percent': round(stock, 2),
                    'bond_percent': round(bond, 2),
                    'fund_units_percent': round(fund_units, 2),
                    'certificate_percent': round(certificate, 2),
                    'bank_deposit_percent': round(bank_deposit, 2),
                    'cash_percent': round(cash, 2),
                    'other_assets_percent': round(other, 2)
                }
                
                try:
                    AhromDailyData.create_or_update(fund_id, current_date, data)
                    saved += 1
                except Exception as e:
                    logger.error(f"Error inserting data: {e}")
                
                current_date += timedelta(days=1)
        
        # محاسبه میانگین‌ها
        current_date = start_date
        while current_date <= end_date:
            try:
                AhromDailyAverage.calculate_and_save(current_date)
            except Exception as e:
                logger.error(f"Error calculating average: {e}")
            current_date += timedelta(days=1)
        
        logger.info(f"✅ Created {saved} sample records")
        return saved