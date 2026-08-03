import re
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

# تلاش برای استفاده از persiantools
try:
    from persiantools.jdatetime import JalaliDate
    HAS_PERSIANTOOLS = True
except ImportError:
    HAS_PERSIANTOOLS = False
    logger.warning("persiantools not installed. Using fallback conversion.")


def convert_persian_to_gregorian(persian_date):
    """
    تبدیل تاریخ شمسی به میلادی
    
    Args:
        persian_date: تاریخ شمسی به صورت string (مثال: '1405/04/21' یا '1405-04-21')
    
    Returns:
        datetime.date: تاریخ میلادی
    """
    if not persian_date:
        return None
    
    try:
        persian_date = str(persian_date).strip()
        match = re.search(r'(\d{4})[/-](\d{1,2})[/-](\d{1,2})', persian_date)
        if not match:
            logger.warning(f"Invalid date format: {persian_date}")
            return None
        
        year = int(match.group(1))
        month = int(match.group(2))
        day = int(match.group(3))
        
        if HAS_PERSIANTOOLS:
            try:
                jalali = JalaliDate(year, month, day)
                return jalali.to_gregorian()
            except Exception as e:
                logger.warning(f"persiantools conversion failed: {e}")
        
        # Fallback: تبدیل دستی
        return _persian_to_gregorian_fallback(year, month, day)
        
    except Exception as e:
        logger.error(f"Date conversion error: {e}")
        return None


def _persian_to_gregorian_fallback(year, month, day):
    """تبدیل دستی تاریخ شمسی به میلادی"""
    # تاریخ مبنا: 1300/01/01 = 1921/03/21
    base_persian = (1300, 1, 1)
    base_gregorian = datetime(1921, 3, 21)
    
    persian_months = [31, 31, 31, 31, 31, 31, 30, 30, 30, 30, 30, 29]
    
    days_diff = 0
    for y in range(base_persian[0], year):
        days_diff += 366 if _is_persian_leap_year(y) else 365
    
    for m in range(1, month):
        days_diff += persian_months[m-1]
        if m == 12 and _is_persian_leap_year(year):
            days_diff += 1
    
    days_diff += day - 1
    result = base_gregorian + timedelta(days=days_diff)
    return result.date()


def _is_persian_leap_year(year):
    """بررسی کبیسه بودن سال شمسی"""
    remainders = [1, 5, 9, 13, 17, 22, 26, 30]
    return (year % 33) in remainders


def convert_gregorian_to_persian(gregorian_date, format_type='YYYY/MM/DD'):
    """
    تبدیل تاریخ میلادی به شمسی
    
    Args:
        gregorian_date: تاریخ میلادی (datetime.date یا datetime.datetime)
        format_type: فرمت خروجی (YYYY/MM/DD, YYYY-MM-DD)
    
    Returns:
        str: تاریخ شمسی فرمت‌شده
    """
    if not gregorian_date:
        return None
    
    try:
        if HAS_PERSIANTOOLS:
            jalali = JalaliDate.to_jalali(gregorian_date)
            year, month, day = jalali.year, jalali.month, jalali.day
        else:
            # Fallback
            base_gregorian = datetime(1921, 3, 21).date()
            base_persian = (1300, 1, 1)
            days_diff = (gregorian_date - base_gregorian).days
            
            year = base_persian[0]
            persian_months = [31, 31, 31, 31, 31, 31, 30, 30, 30, 30, 30, 29]
            
            while True:
                days_in_year = 366 if _is_persian_leap_year(year) else 365
                if days_diff < days_in_year:
                    break
                days_diff -= days_in_year
                year += 1
            
            month = 1
            for m in range(12):
                days_in_month = persian_months[m]
                if m == 11 and _is_persian_leap_year(year):
                    days_in_month = 30
                if days_diff < days_in_month:
                    month = m + 1
                    day = days_diff + 1
                    break
                days_diff -= days_in_month
        
        if format_type == 'YYYY/MM/DD':
            return f"{year:04d}/{month:02d}/{day:02d}"
        elif format_type == 'YYYY-MM-DD':
            return f"{year:04d}-{month:02d}-{day:02d}"
        return f"{year:04d}/{month:02d}/{day:02d}"
        
    except Exception as e:
        logger.error(f"Gregorian to Persian conversion error: {e}")
        return None


def get_today_persian(format_type='YYYY/MM/DD'):
    """دریافت تاریخ امروز به شمسی"""
    today = datetime.now().date()
    return convert_gregorian_to_persian(today, format_type)


def validate_persian_date(date_str):
    """اعتبارسنجی تاریخ شمسی"""
    if not date_str:
        return False
    
    match = re.search(r'(\d{4})[/-](\d{1,2})[/-](\d{1,2})', str(date_str))
    if not match:
        return False
    
    year = int(match.group(1))
    month = int(match.group(2))
    day = int(match.group(3))
    
    persian_months = [31, 31, 31, 31, 31, 31, 30, 30, 30, 30, 30, 29]
    max_day = persian_months[month-1]
    if month == 12 and _is_persian_leap_year(year):
        max_day = 30
    
    return 1 <= day <= max_day


def get_date_range_persian(days_back=30):
    """دریافت بازه زمانی به شمسی"""
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days_back)
    return convert_gregorian_to_persian(start_date), convert_gregorian_to_persian(end_date)


def add_days_to_persian_date(persian_date, days):
    """اضافه کردن روز به تاریخ شمسی"""
    gregorian = convert_persian_to_gregorian(persian_date)
    if not gregorian:
        return None
    new_date = gregorian + timedelta(days=days)
    return convert_gregorian_to_persian(new_date)


class PersianDate:
    """کلاس کار با تاریخ شمسی"""
    
    def __init__(self, year, month, day):
        if not validate_persian_date(f"{year}/{month}/{day}"):
            raise ValueError(f"Invalid persian date: {year}/{month}/{day}")
        self.year = year
        self.month = month
        self.day = day
    
    @classmethod
    def today(cls):
        today = datetime.now().date()
        year, month, day = convert_gregorian_to_persian(today, format_type='raw')
        if isinstance(year, str):
            # اگر تاریخ به صورت رشته برگردانده شد
            parts = year.split('/')
            year, month, day = int(parts[0]), int(parts[1]), int(parts[2])
        return cls(year, month, day)
    
    def to_gregorian(self):
        return convert_persian_to_gregorian(f"{self.year}/{self.month}/{self.day}")
    
    def to_string(self, format_type='YYYY/MM/DD'):
        if format_type == 'YYYY/MM/DD':
            return f"{self.year:04d}/{self.month:02d}/{self.day:02d}"
        elif format_type == 'YYYY-MM-DD':
            return f"{self.year:04d}-{self.month:02d}-{self.day:02d}"
        return f"{self.year:04d}/{self.month:02d}/{self.day:02d}"
    
    def __str__(self):
        return self.to_string()
    
    def __repr__(self):
        return f"PersianDate({self.year}, {self.month}, {self.day})"