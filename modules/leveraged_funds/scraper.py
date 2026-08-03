import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import logging
import time
import re
import json
from .loader import LeveragedFundLoader
from utils.date_utils import convert_persian_to_gregorian

logger = logging.getLogger(__name__)


class LeveragedFundScraper:
    """اسکرپر صندوق‌های اهرمی - نسخه با روش‌های جایگزین"""
    
    FUNDS = [
        {
            'code': 'TAVAN',
            'name': 'صندوق اهرمی توان',
            'url': 'https://tavanfund.com/Reports/FundDailyAssetDistribution',
            'api_url': 'https://tavanfund.com/api/GetFundDailyAssetDistribution'
        },
        {
            'code': 'KIAN',
            'name': 'صندوق اهرمی کیان',
            'url': 'https://kianfunds10.ir/reports/assets-classification?perpage=3000'
        },
        {
            'code': 'SHETAB',
            'name': 'صندوق اهرمی شتاب',
            'url': 'https://shetabfund.ir/Reports/FundDailyAssetDistribution'
        },
        {
            'code': 'NARENJ',
            'name': 'صندوق اهرمی نارنج',
            'url': 'https://narenj.fund/Reports/FundDailyAssetDistribution'
        },
        {
            'code': 'AHROM1',
            'name': 'صندوق اهرمی احروم ۱',
            'url': 'https://ahrom.charismafunds.ir/Reports/FundDailyAssetDistribution'
        },
        {
            'code': 'AHROM2',
            'name': 'صندوق اهرمی احروم ۲',
            'url': 'https://ahrom.ebidar.ir/Reports/FundDailyAssetDistribution'
        },
        {
            'code': 'AHROM3',
            'name': 'صندوق اهرمی احروم ۳',
            'url': 'https://ahrom.fund/Reports/FundDailyAssetDistribution'
        },
        {
            'code': 'JAHESH',
            'name': 'صندوق اهرمی جهش',
            'url': 'https://jahesh.irfarabi.ir/Reports/FundDailyAssetDistribution'
        },
        {
            'code': 'MOJ',
            'name': 'صندوق اهرمی موج',
            'url': 'https://mojfund.ir/Reports/FundDailyAssetDistribution'
        }
    ]
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'fa-IR,fa;q=0.9,en-US;q=0.8,en;q=0.7',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        })
        self.loader = LeveragedFundLoader()
    
    def scrape_all(self):
        """اسکرپ تمام صندوق‌ها"""
        results = []
        
        logger.info("=" * 60)
        logger.info("🚀 Starting leveraged funds scraper...")
        logger.info(f"📊 Total funds: {len(self.FUNDS)}")
        logger.info("=" * 60)
        
        for index, fund_info in enumerate(self.FUNDS, 1):
            logger.info(f"\n[{index}/{len(self.FUNDS)}] Processing {fund_info['name']}...")
            
            try:
                # بارگذاری اطلاعات صندوق
                fund_id = self.loader.load_fund(fund_info)
                if not fund_id:
                    logger.error(f"❌ Failed to load fund: {fund_info['code']}")
                    results.append({
                        'fund_code': fund_info['code'],
                        'records': 0,
                        'status': 'failed'
                    })
                    continue
                
                # تلاش با روش‌های مختلف
                data = None
                
                # روش 1: API
                if fund_info.get('api_url'):
                    data = self.fetch_api(fund_info['api_url'])
                
                # روش 2: HTML
                if not data:
                    data = self.fetch_html_with_selenium_style(fund_info['url'])
                
                # روش 3: دانلود مستقیم فایل (اگر جدول در صفحه نباشد)
                if not data:
                    data = self.fetch_data_from_embedded_script(fund_info['url'])
                
                if data:
                    records_count = 0
                    for item in data:
                        gregorian_date = convert_persian_to_gregorian(item['date'])
                        if gregorian_date:
                            self.loader.load_daily_data(fund_id, gregorian_date, item)
                            records_count += 1
                    
                    results.append({
                        'fund_code': fund_info['code'],
                        'records': records_count,
                        'status': 'success'
                    })
                    logger.info(f"✅ Loaded {records_count} records for {fund_info['code']}")
                else:
                    results.append({
                        'fund_code': fund_info['code'],
                        'records': 0,
                        'status': 'failed'
                    })
                    logger.warning(f"❌ No data for {fund_info['code']}")
                    
            except Exception as e:
                logger.error(f"❌ Error processing {fund_info['code']}: {e}")
                results.append({
                    'fund_code': fund_info['code'],
                    'records': 0,
                    'status': 'failed'
                })
            
            time.sleep(2)
        
        # محاسبه میانگین روزانه
        today = datetime.now().date()
        logger.info(f"\n📊 Calculating daily average for {today}...")
        self.loader.calculate_averages(today)
        
        stats = self.loader.get_stats()
        logger.info("\n" + "=" * 60)
        logger.info("📊 FINAL STATISTICS:")
        logger.info("=" * 60)
        logger.info(f"🏦 Total funds: {stats['total_funds']}")
        logger.info(f"📝 Total records: {stats['total_records']}")
        logger.info(f"✅ Inserted: {stats['inserted']}")
        logger.info(f"🔄 Updated: {stats['updated']}")
        logger.info(f"❌ Failed: {stats['failed']}")
        logger.info("=" * 60)
        
        return results
    
    def fetch_api(self, url):
        """دریافت داده از API"""
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            return self.parse_api_response(data)
            
        except Exception as e:
            logger.error(f"API error: {e}")
            return None
    
    def fetch_html_with_selenium_style(self, url):
        """دریافت داده از HTML (شبیه به Selenium)"""
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # پیدا کردن جدول
            table = soup.find('table')
            if not table:
                table = soup.find('div', {'class': 'table-responsive'})
                if table:
                    table = table.find('table')
            
            if not table:
                return None
            
            # استخراج داده‌ها از جدول
            data = []
            rows = table.find_all('tr')
            
            for row in rows[1:]:  # رد کردن هدر
                cols = row.find_all('td')
                if len(cols) >= 8:
                    date_text = cols[0].get_text(strip=True)
                    date_text = self._convert_persian_numbers(date_text)
                    
                    # بررسی فرمت تاریخ
                    if re.match(r'\d{4}[/-]\d{1,2}[/-]\d{1,2}', date_text):
                        data.append({
                            'date': date_text,
                            'stock_percent': self._clean_percent(cols[1].get_text(strip=True)),
                            'bond_percent': self._clean_percent(cols[2].get_text(strip=True)),
                            'fund_units_percent': self._clean_percent(cols[3].get_text(strip=True)),
                            'certificate_percent': self._clean_percent(cols[4].get_text(strip=True)),
                            'bank_deposit_percent': self._clean_percent(cols[5].get_text(strip=True)),
                            'cash_percent': self._clean_percent(cols[6].get_text(strip=True)),
                            'other_assets_percent': self._clean_percent(cols[7].get_text(strip=True))
                        })
            
            return data if data else None
            
        except Exception as e:
            logger.error(f"HTML error: {e}")
            return None
    
    def fetch_data_from_embedded_script(self, url):
        """استخراج داده از اسکریپت‌های توکار صفحه"""
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # پیدا کردن اسکریپت‌های حاوی داده
            scripts = soup.find_all('script')
            data_patterns = [
                r'var\s+data\s*=\s*(\[.*?\]);',
                r'var\s+chartData\s*=\s*(\[.*?\]);',
                r'data:\s*(\[.*?\])',
                r'"data":\s*(\[.*?\])'
            ]
            
            for script in scripts:
                if script.string:
                    for pattern in data_patterns:
                        match = re.search(pattern, script.string, re.DOTALL)
                        if match:
                            try:
                                json_data = json.loads(match.group(1))
                                if isinstance(json_data, list) and len(json_data) > 0:
                                    return self.parse_api_response({'data': json_data})
                            except:
                                continue
            
            return None
            
        except Exception as e:
            logger.error(f"Script error: {e}")
            return None
    
    def parse_api_response(self, data):
        """پردازش پاسخ API"""
        result = []
        try:
            items = []
            if 'data' in data:
                items = data['data']
            elif 'result' in data:
                items = data['result']
            elif isinstance(data, list):
                items = data
            
            for item in items:
                if isinstance(item, dict):
                    date_val = item.get('date') or item.get('Date') or item.get('تاریخ')
                    if date_val:
                        parsed = {
                            'date': self._convert_persian_numbers(str(date_val)),
                            'stock_percent': self._get_float(item, ['stock', 'Stock', 'سهام', 'stockPercent']),
                            'bond_percent': self._get_float(item, ['bond', 'Bond', 'اوراق', 'bondPercent']),
                            'fund_units_percent': self._get_float(item, ['fund_units', 'fundUnits', 'واحد صندوق', 'fundPercent']),
                            'certificate_percent': self._get_float(item, ['certificate', 'Certificate', 'گواهی', 'certificatePercent']),
                            'bank_deposit_percent': self._get_float(item, ['bank_deposit', 'bankDeposit', 'سپرده', 'bankPercent']),
                            'cash_percent': self._get_float(item, ['cash', 'Cash', 'نقد', 'cashPercent']),
                            'other_assets_percent': self._get_float(item, ['other', 'Other', 'سایر', 'otherPercent'])
                        }
                        result.append(parsed)
        except Exception as e:
            logger.error(f"Parse API error: {e}")
        
        return result if result else None
    
    def _convert_persian_numbers(self, text):
        """تبدیل اعداد فارسی به انگلیسی"""
        if not text:
            return text
        
        persian_map = {
            '۰': '0', '۱': '1', '۲': '2', '۳': '3', '۴': '4',
            '۵': '5', '۶': '6', '۷': '7', '۸': '8', '۹': '9',
            '٠': '0', '١': '1', '٢': '2', '٣': '3', '٤': '4',
            '٥': '5', '٦': '6', '٧': '7', '٨': '8', '٩': '9'
        }
        
        for p, e in persian_map.items():
            text = text.replace(p, e)
        return text
    
    def _clean_percent(self, value):
        """پاکسازی درصد"""
        if not value:
            return 0.0
        
        value = self._convert_persian_numbers(str(value))
        value = value.replace('%', '').replace('٪', '').replace(',', '').strip()
        
        try:
            return float(value) if value else 0.0
        except:
            return 0.0
    
    def _get_float(self, item, keys):
        """استخراج float از دیکشنری"""
        for key in keys:
            if key in item:
                return self._clean_percent(str(item[key]))
        return 0.0