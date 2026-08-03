import logging
from datetime import datetime
from core.models import AhromFund, AhromDailyData, AhromDailyAverage

logger = logging.getLogger(__name__)

class LeveragedFundLoader:
    """بارگذاری داده‌های صندوق‌های اهرمی"""
    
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
            fund_id = AhromFund.create(
                fund_code=fund_data['code'],
                fund_name=fund_data['name'],
                fund_type='leveraged',
                website_url=fund_data['url']
            )
            
            fund_info = AhromFund.get_by_code(fund_data['code'])
            if fund_info:
                self.stats['total_funds'] += 1
                return fund_info['id']
            return None
            
        except Exception as e:
            logger.error(f"Error loading fund {fund_data.get('code', 'unknown')}: {e}")
            self.stats['failed'] += 1
            return None
    
    def load_daily_data(self, fund_id, report_date, data):
        """بارگذاری داده‌های روزانه"""
        try:
            if isinstance(report_date, str):
                report_date = datetime.strptime(report_date, '%Y-%m-%d').date()
            
            daily_data = {
                'stock_percent': data.get('stock_percent', 0),
                'bond_percent': data.get('bond_percent', 0),
                'fund_units_percent': data.get('fund_units_percent', 0),
                'certificate_percent': data.get('certificate_percent', 0),
                'bank_deposit_percent': data.get('bank_deposit_percent', 0),
                'cash_percent': data.get('cash_percent', 0),
                'other_assets_percent': data.get('other_assets_percent', 0)
            }
            
            result = AhromDailyData.create_or_update(fund_id, report_date, daily_data)
            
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
    
    def calculate_averages(self, report_date):
        """محاسبه میانگین روزانه"""
        try:
            result = AhromDailyAverage.calculate_and_save(report_date)
            if result > 0:
                logger.info(f"✅ Daily average calculated for {report_date}")
            return result
        except Exception as e:
            logger.error(f"Error calculating averages: {e}")
            return 0
    
    def get_stats(self):
        return self.stats
    
    def reset_stats(self):
        self.stats = {
            'total_funds': 0,
            'total_records': 0,
            'inserted': 0,
            'updated': 0,
            'failed': 0
        }