import logging
from datetime import datetime
from core.models import Fund, DailyData

logger = logging.getLogger(__name__)

class MutualFundLoader:
    """بارگذاری داده‌های صندوق‌های سرمایه‌گذاری - برای آینده"""
    
    def __init__(self):
        self.stats = {
            'total_funds': 0,
            'total_records': 0,
            'inserted': 0,
            'updated': 0,
            'failed': 0
        }
    
    def load_fund(self, fund_data):
        """بارگذاری اطلاعات صندوق"""
        try:
            fund_id = Fund.create(
                fund_code=fund_data['code'],
                fund_name=fund_data['name'],
                fund_type='mutual',  # نوع صندوق سرمایه‌گذاری
                website_url=fund_data['url']
            )
            
            fund_info = Fund.get_by_code(fund_data['code'])
            if fund_info:
                self.stats['total_funds'] += 1
                return fund_info['id']
            return None
            
        except Exception as e:
            logger.error(f"Error loading fund: {e}")
            self.stats['failed'] += 1
            return None
    
    def load_daily_data(self, fund_id, report_date, data):
        """بارگذاری داده‌های روزانه"""
        try:
            if isinstance(report_date, str):
                report_date = datetime.strptime(report_date, '%Y-%m-%d').date()
            
            # داده‌های صندوق‌های سرمایه‌گذاری ممکن است ساختار متفاوتی داشته باشند
            daily_data = {
                'stock_percent': data.get('stock_percent', 0),
                'bond_percent': data.get('bond_percent', 0),
                'fund_units_percent': data.get('fund_units_percent', 0),
                'certificate_percent': data.get('certificate_percent', 0),
                'bank_deposit_percent': data.get('bank_deposit_percent', 0),
                'cash_percent': data.get('cash_percent', 0),
                'other_assets_percent': data.get('other_assets_percent', 0)
            }
            
            result = DailyData.create_or_update(fund_id, report_date, daily_data)
            
            if result > 0:
                if result == 1:
                    self.stats['inserted'] += 1
                else:
                    self.stats['updated'] += 1
            
            self.stats['total_records'] += 1
            return result
            
        except Exception as e:
            logger.error(f"Error loading daily data: {e}")
            self.stats['failed'] += 1
            return None
    
    def get_stats(self):
        return self.stats