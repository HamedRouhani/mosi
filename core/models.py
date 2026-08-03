from core.database import db
import logging

logger = logging.getLogger(__name__)

# ============================================
# ماژول Ahrom (صندوق‌های اهرمی) - با پیشوند Ahrom-
# ============================================

class AhromFund:
    """مدل صندوق اهرمی - جدول: Ahrom-Funds"""
    TABLE = '`Ahrom-Funds`'
    
    @staticmethod
    def create(fund_code, fund_name, fund_type='leveraged', website_url=None):
        """
        ایجاد یا بروزرسانی صندوق
        
        Args:
            fund_code: کد صندوق (مثلاً TAVAN)
            fund_name: نام صندوق
            fund_type: نوع صندوق (leveraged, mutual, etf)
            website_url: آدرس وب‌سایت صندوق
        
        Returns:
            int: تعداد رکوردهای تغییر یافته
        """
        query = f"""
            INSERT INTO {AhromFund.TABLE} (fund_code, fund_name, fund_type, website_url)
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
            fund_name = VALUES(fund_name),
            website_url = VALUES(website_url),
            updated_at = CURRENT_TIMESTAMP
        """
        return db.execute_update(query, (fund_code, fund_name, fund_type, website_url))
    
    @staticmethod
    def get_by_code(fund_code):
        """
        دریافت اطلاعات صندوق بر اساس کد
        
        Args:
            fund_code: کد صندوق
        
        Returns:
            dict: اطلاعات صندوق یا None
        """
        query = f"SELECT * FROM {AhromFund.TABLE} WHERE fund_code = %s AND is_active = TRUE"
        result = db.execute_query(query, (fund_code,))
        return result[0] if result else None
    
    @staticmethod
    def get_by_id(fund_id):
        """
        دریافت اطلاعات صندوق بر اساس ID
        
        Args:
            fund_id: شناسه صندوق
        
        Returns:
            dict: اطلاعات صندوق یا None
        """
        query = f"SELECT * FROM {AhromFund.TABLE} WHERE id = %s AND is_active = TRUE"
        result = db.execute_query(query, (fund_id,))
        return result[0] if result else None
    
    @staticmethod
    def get_all_active():
        """
        دریافت لیست تمام صندوق‌های فعال
        
        Returns:
            list: لیست صندوق‌ها
        """
        query = f"SELECT * FROM {AhromFund.TABLE} WHERE is_active = TRUE ORDER BY fund_name"
        return db.execute_query(query)
    
    @staticmethod
    def get_by_type(fund_type):
        """
        دریافت صندوق‌ها بر اساس نوع
        
        Args:
            fund_type: نوع صندوق (leveraged, mutual, etf)
        
        Returns:
            list: لیست صندوق‌ها
        """
        query = f"SELECT * FROM {AhromFund.TABLE} WHERE fund_type = %s AND is_active = TRUE"
        return db.execute_query(query, (fund_type,))
    
    @staticmethod
    def deactivate(fund_code):
        """
        غیرفعال کردن یک صندوق
        
        Args:
            fund_code: کد صندوق
        
        Returns:
            int: تعداد رکوردهای تغییر یافته
        """
        query = f"UPDATE {AhromFund.TABLE} SET is_active = FALSE WHERE fund_code = %s"
        return db.execute_update(query, (fund_code,))
    
    @staticmethod
    def activate(fund_code):
        """
        فعال کردن یک صندوق
        
        Args:
            fund_code: کد صندوق
        
        Returns:
            int: تعداد رکوردهای تغییر یافته
        """
        query = f"UPDATE {AhromFund.TABLE} SET is_active = TRUE WHERE fund_code = %s"
        return db.execute_update(query, (fund_code,))


class AhromDailyData:
    """مدل داده‌های روزانه - جدول: Ahrom-DailyData"""
    TABLE = '`Ahrom-DailyData`'
    
    @staticmethod
    def create_or_update(fund_id, report_date, data):
        """
        ایجاد یا بروزرسانی داده‌های روزانه یک صندوق
        
        Args:
            fund_id: شناسه صندوق
            report_date: تاریخ گزارش (میلادی)
            data: دیکشنری شامل داده‌های درصدی
        
        Returns:
            int: تعداد رکوردهای تغییر یافته
        """
        query = f"""
            INSERT INTO {AhromDailyData.TABLE} (
                fund_id, report_date,
                stock_percent, bond_percent, fund_units_percent,
                certificate_percent, bank_deposit_percent,
                cash_percent, other_assets_percent,
                total_assets_billion, net_asset_value, unit_price
            ) VALUES (
                %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
            ) ON DUPLICATE KEY UPDATE
                stock_percent = VALUES(stock_percent),
                bond_percent = VALUES(bond_percent),
                fund_units_percent = VALUES(fund_units_percent),
                certificate_percent = VALUES(certificate_percent),
                bank_deposit_percent = VALUES(bank_deposit_percent),
                cash_percent = VALUES(cash_percent),
                other_assets_percent = VALUES(other_assets_percent),
                total_assets_billion = VALUES(total_assets_billion),
                net_asset_value = VALUES(net_asset_value),
                unit_price = VALUES(unit_price),
                updated_at = CURRENT_TIMESTAMP
        """
        params = (
            fund_id, report_date,
            data.get('stock_percent', 0),
            data.get('bond_percent', 0),
            data.get('fund_units_percent', 0),
            data.get('certificate_percent', 0),
            data.get('bank_deposit_percent', 0),
            data.get('cash_percent', 0),
            data.get('other_assets_percent', 0),
            data.get('total_assets_billion', 0),
            data.get('net_asset_value', 0),
            data.get('unit_price', 0)
        )
        return db.execute_update(query, params)
    
    @staticmethod
    def get_by_fund_and_date(fund_id, report_date):
        """
        دریافت داده‌های یک صندوق در یک تاریخ خاص
        
        Args:
            fund_id: شناسه صندوق
            report_date: تاریخ گزارش
        
        Returns:
            dict: داده‌های روزانه یا None
        """
        query = f"SELECT * FROM {AhromDailyData.TABLE} WHERE fund_id = %s AND report_date = %s"
        result = db.execute_query(query, (fund_id, report_date))
        return result[0] if result else None
    
    @staticmethod
    def get_by_fund(fund_id, limit=30):
        """
        دریافت آخرین داده‌های یک صندوق
        
        Args:
            fund_id: شناسه صندوق
            limit: تعداد رکوردها
        
        Returns:
            list: لیست داده‌ها
        """
        query = f"""
            SELECT * FROM {AhromDailyData.TABLE} 
            WHERE fund_id = %s AND is_valid = TRUE
            ORDER BY report_date DESC
            LIMIT %s
        """
        return db.execute_query(query, (fund_id, limit))
    
    @staticmethod
    def get_by_date_range(start_date, end_date, fund_code=None):
        """
        دریافت داده‌ها در بازه زمانی
        
        Args:
            start_date: تاریخ شروع
            end_date: تاریخ پایان
            fund_code: کد صندوق (اختیاری)
        
        Returns:
            list: لیست داده‌ها
        """
        query = f"""
            SELECT 
                d.*,
                f.fund_code,
                f.fund_name
            FROM {AhromDailyData.TABLE} d
            JOIN {AhromFund.TABLE} f ON d.fund_id = f.id
            WHERE d.report_date BETWEEN %s AND %s
            AND d.is_valid = TRUE
        """
        params = [start_date, end_date]
        
        if fund_code:
            query += " AND f.fund_code = %s"
            params.append(fund_code)
        
        query += " ORDER BY d.report_date ASC"
        
        return db.execute_query(query, tuple(params))
    
    @staticmethod
    def get_latest_date(fund_id=None):
        """
        دریافت آخرین تاریخ موجود در داده‌ها
        
        Args:
            fund_id: شناسه صندوق (اختیاری)
        
        Returns:
            date: آخرین تاریخ یا None
        """
        query = f"""
            SELECT MAX(report_date) as latest_date 
            FROM {AhromDailyData.TABLE}
            WHERE is_valid = TRUE
        """
        params = []
        
        if fund_id:
            query += " AND fund_id = %s"
            params.append(fund_id)
        
        result = db.execute_query(query, tuple(params) if params else None)
        return result[0]['latest_date'] if result and result[0]['latest_date'] else None
    
    @staticmethod
    def mark_invalid(fund_id, report_date):
        """
        نامعتبر کردن داده‌های یک تاریخ خاص
        
        Args:
            fund_id: شناسه صندوق
            report_date: تاریخ گزارش
        
        Returns:
            int: تعداد رکوردهای تغییر یافته
        """
        query = f"""
            UPDATE {AhromDailyData.TABLE} 
            SET is_valid = FALSE 
            WHERE fund_id = %s AND report_date = %s
        """
        return db.execute_update(query, (fund_id, report_date))


class AhromDailyAverage:
    """مدل میانگین روزانه - جدول: Ahrom-DailyAverages"""
    TABLE = '`Ahrom-DailyAverages`'
    
    @staticmethod
    def calculate_and_save(report_date):
        """
        محاسبه و ذخیره میانگین روزانه از داده‌های تمام صندوق‌ها
        
        Args:
            report_date: تاریخ گزارش
        
        Returns:
            int: تعداد صندوق‌های محاسبه شده
        """
        # محاسبه میانگین از داده‌های روزانه
        query = f"""
            SELECT 
                AVG(stock_percent) as avg_stock,
                AVG(bond_percent) as avg_bond,
                AVG(fund_units_percent) as avg_fund_units,
                AVG(certificate_percent) as avg_certificate,
                AVG(bank_deposit_percent) as avg_bank_deposit,
                AVG(cash_percent) as avg_cash,
                AVG(other_assets_percent) as avg_other,
                COUNT(*) as fund_count
            FROM {AhromDailyData.TABLE}
            WHERE report_date = %s AND is_valid = TRUE
        """
        result = db.execute_query(query, (report_date,))
        
        if not result or not result[0]['fund_count'] or result[0]['fund_count'] == 0:
            logger.warning(f"No data found for {report_date}")
            return 0
        
        avg_data = result[0]
        
        # ذخیره میانگین
        insert_query = f"""
            INSERT INTO {AhromDailyAverage.TABLE} (
                report_date,
                avg_stock_percent, avg_bond_percent,
                avg_fund_units_percent, avg_certificate_percent,
                avg_bank_deposit_percent, avg_cash_percent,
                avg_other_assets_percent, fund_count
            ) VALUES (
                %s, %s, %s, %s, %s, %s, %s, %s, %s
            ) ON DUPLICATE KEY UPDATE
                avg_stock_percent = VALUES(avg_stock_percent),
                avg_bond_percent = VALUES(avg_bond_percent),
                avg_fund_units_percent = VALUES(avg_fund_units_percent),
                avg_certificate_percent = VALUES(avg_certificate_percent),
                avg_bank_deposit_percent = VALUES(avg_bank_deposit_percent),
                avg_cash_percent = VALUES(avg_cash_percent),
                avg_other_assets_percent = VALUES(avg_other_assets_percent),
                fund_count = VALUES(fund_count),
                updated_at = CURRENT_TIMESTAMP
        """
        params = (
            report_date,
            avg_data['avg_stock'] or 0,
            avg_data['avg_bond'] or 0,
            avg_data['avg_fund_units'] or 0,
            avg_data['avg_certificate'] or 0,
            avg_data['avg_bank_deposit'] or 0,
            avg_data['avg_cash'] or 0,
            avg_data['avg_other'] or 0,
            avg_data['fund_count']
        )
        
        result = db.execute_update(insert_query, params)
        logger.info(f"✅ Daily average saved for {report_date} with {avg_data['fund_count']} funds")
        return avg_data['fund_count']
    
    @staticmethod
    def get_by_date(report_date):
        """
        دریافت میانگین یک تاریخ خاص
        
        Args:
            report_date: تاریخ گزارش
        
        Returns:
            dict: میانگین روزانه یا None
        """
        query = f"SELECT * FROM {AhromDailyAverage.TABLE} WHERE report_date = %s"
        result = db.execute_query(query, (report_date,))
        return result[0] if result else None
    
    @staticmethod
    def get_last_n_days(n=30):
        """
        دریافت n روز آخر
        
        Args:
            n: تعداد روزها
        
        Returns:
            list: لیست میانگین‌ها (مرتب شده صعودی)
        """
        query = f"SELECT * FROM {AhromDailyAverage.TABLE} ORDER BY report_date DESC LIMIT %s"
        result = db.execute_query(query, (n,))
        return list(reversed(result)) if result else []
    
    @staticmethod
    def get_by_date_range(start_date, end_date):
        """
        دریافت میانگین‌ها در بازه زمانی
        
        Args:
            start_date: تاریخ شروع
            end_date: تاریخ پایان
        
        Returns:
            list: لیست میانگین‌ها
        """
        query = f"""
            SELECT * FROM {AhromDailyAverage.TABLE} 
            WHERE report_date BETWEEN %s AND %s
            ORDER BY report_date ASC
        """
        return db.execute_query(query, (start_date, end_date))
    
    @staticmethod
    def recalculate_all():
        """
        بازمحاسبه تمام میانگین‌ها از ابتدا
        
        Returns:
            int: تعداد روزهای محاسبه شده
        """
        # دریافت تمام تاریخ‌های موجود
        query = f"""
            SELECT DISTINCT report_date 
            FROM {AhromDailyData.TABLE} 
            WHERE is_valid = TRUE
            ORDER BY report_date ASC
        """
        dates = db.execute_query(query)
        
        if not dates:
            logger.warning("No dates found for recalculation")
            return 0
        
        count = 0
        for row in dates:
            report_date = row['report_date']
            AhromDailyAverage.calculate_and_save(report_date)
            count += 1
        
        logger.info(f"✅ Recalculated {count} days")
        return count


class AhromLog:
    """مدل لاگ - جدول: Ahrom-Logs"""
    TABLE = '`Ahrom-Logs`'
    
    @staticmethod
    def create(status, records_processed=0, error_message=None, duration_seconds=0):
        """
        ایجاد لاگ جدید
        
        Args:
            status: وضعیت (success, failed, partial)
            records_processed: تعداد رکوردهای پردازش شده
            error_message: پیام خطا
            duration_seconds: مدت زمان اجرا
        
        Returns:
            int: تعداد رکوردهای تغییر یافته
        """
        query = f"""
            INSERT INTO {AhromLog.TABLE} (
                run_date, status, records_processed, error_message, duration_seconds
            ) VALUES (CURDATE(), %s, %s, %s, %s)
        """
        return db.execute_update(query, (status, records_processed, error_message, duration_seconds))
    
    @staticmethod
    def get_last_run():
        """
        دریافت آخرین لاگ اجرا
        
        Returns:
            dict: آخرین لاگ یا None
        """
        query = f"""
            SELECT * FROM {AhromLog.TABLE} 
            ORDER BY run_date DESC, created_at DESC 
            LIMIT 1
        """
        result = db.execute_query(query)
        return result[0] if result else None
    
    @staticmethod
    def get_by_date(run_date):
        """
        دریافت لاگ‌های یک تاریخ خاص
        
        Args:
            run_date: تاریخ اجرا
        
        Returns:
            list: لیست لاگ‌ها
        """
        query = f"SELECT * FROM {AhromLog.TABLE} WHERE run_date = %s ORDER BY created_at DESC"
        return db.execute_query(query, (run_date,))
    
    @staticmethod
    def get_by_status(status):
        """
        دریافت لاگ‌ها بر اساس وضعیت
        
        Args:
            status: وضعیت (success, failed, partial)
        
        Returns:
            list: لیست لاگ‌ها
        """
        query = f"SELECT * FROM {AhromLog.TABLE} WHERE status = %s ORDER BY run_date DESC"
        return db.execute_query(query, (status,))


# ============================================
# ماژول FA (Fund Analysis) - با پیشوند FA-
# ============================================

class FAPortfolio:
    """مدل پورتفوی - جدول: FA-Portfolio"""
    TABLE = '`FA-Portfolio`'
    
    @staticmethod
    def create(fund_code, fund_name, report_date, data, source_file=None):
        """
        ایجاد رکورد پورتفوی
        
        Args:
            fund_code: کد صندوق
            fund_name: نام صندوق
            report_date: تاریخ گزارش
            data: دیکشنری داده‌ها
            source_file: فایل مبدأ
        
        Returns:
            int: تعداد رکوردهای تغییر یافته
        """
        query = f"""
            INSERT INTO {FAPortfolio.TABLE} (
                fund_code, fund_name, report_date,
                stock_percent, bond_percent, fund_units_percent,
                certificate_percent, bank_deposit_percent,
                cash_percent, other_assets_percent,
                source_file
            ) VALUES (
                %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
            ) ON DUPLICATE KEY UPDATE
                fund_name = VALUES(fund_name),
                stock_percent = VALUES(stock_percent),
                bond_percent = VALUES(bond_percent),
                fund_units_percent = VALUES(fund_units_percent),
                certificate_percent = VALUES(certificate_percent),
                bank_deposit_percent = VALUES(bank_deposit_percent),
                cash_percent = VALUES(cash_percent),
                other_assets_percent = VALUES(other_assets_percent),
                source_file = VALUES(source_file),
                updated_at = CURRENT_TIMESTAMP
        """
        params = (
            fund_code, fund_name, report_date,
            data.get('stock_percent', 0),
            data.get('bond_percent', 0),
            data.get('fund_units_percent', 0),
            data.get('certificate_percent', 0),
            data.get('bank_deposit_percent', 0),
            data.get('cash_percent', 0),
            data.get('other_assets_percent', 0),
            source_file
        )
        return db.execute_update(query, params)
    
    @staticmethod
    def get_by_fund_and_date(fund_code, report_date):
        """
        دریافت پورتفوی یک صندوق در تاریخ خاص
        
        Args:
            fund_code: کد صندوق
            report_date: تاریخ گزارش
        
        Returns:
            dict: داده‌های پورتفوی یا None
        """
        query = f"SELECT * FROM {FAPortfolio.TABLE} WHERE fund_code = %s AND report_date = %s"
        result = db.execute_query(query, (fund_code, report_date))
        return result[0] if result else None


class FAAverage:
    """مدل میانگین تحلیل - جدول: FA-Averages"""
    TABLE = '`FA-Averages`'
    
    @staticmethod
    def save(report_date, averages, fund_count):
        """
        ذخیره میانگین تحلیل
        
        Args:
            report_date: تاریخ گزارش
            averages: دیکشنری میانگین‌ها
            fund_count: تعداد صندوق‌ها
        
        Returns:
            int: تعداد رکوردهای تغییر یافته
        """
        query = f"""
            INSERT INTO {FAAverage.TABLE} (
                report_date,
                avg_stock_percent, avg_bond_percent,
                avg_fund_units_percent, avg_certificate_percent,
                avg_bank_deposit_percent, avg_cash_percent,
                avg_other_assets_percent, fund_count
            ) VALUES (
                %s, %s, %s, %s, %s, %s, %s, %s, %s
            ) ON DUPLICATE KEY UPDATE
                avg_stock_percent = VALUES(avg_stock_percent),
                avg_bond_percent = VALUES(avg_bond_percent),
                avg_fund_units_percent = VALUES(avg_fund_units_percent),
                avg_certificate_percent = VALUES(avg_certificate_percent),
                avg_bank_deposit_percent = VALUES(avg_bank_deposit_percent),
                avg_cash_percent = VALUES(avg_cash_percent),
                avg_other_assets_percent = VALUES(avg_other_assets_percent),
                fund_count = VALUES(fund_count),
                updated_at = CURRENT_TIMESTAMP
        """
        params = (
            report_date,
            averages.get('avg_stock', 0),
            averages.get('avg_bond', 0),
            averages.get('avg_fund_units', 0),
            averages.get('avg_certificate', 0),
            averages.get('avg_bank_deposit', 0),
            averages.get('avg_cash', 0),
            averages.get('avg_other', 0),
            fund_count
        )
        return db.execute_update(query, params)


class FAReport:
    """مدل گزارشات - جدول: FA-Reports"""
    TABLE = '`FA-Reports`'
    
    @staticmethod
    def create(report_name, report_date, start_date, end_date, total_funds=0):
        """
        ایجاد گزارش جدید
        
        Args:
            report_name: نام گزارش
            report_date: تاریخ گزارش
            start_date: تاریخ شروع
            end_date: تاریخ پایان
            total_funds: تعداد صندوق‌ها
        
        Returns:
            int: شناسه گزارش ایجاد شده
        """
        query = f"""
            INSERT INTO {FAReport.TABLE} (
                report_name, report_date, start_date, end_date, total_funds, status
            ) VALUES (%s, %s, %s, %s, %s, 'pending')
        """
        return db.execute_update(query, (report_name, report_date, start_date, end_date, total_funds))
    
    @staticmethod
    def update_status(report_id, status, file_path=None, chart_path=None, error_message=None):
        """
        بروزرسانی وضعیت گزارش
        
        Args:
            report_id: شناسه گزارش
            status: وضعیت جدید
            file_path: مسیر فایل اکسل
            chart_path: مسیر فایل نمودار
            error_message: پیام خطا
        
        Returns:
            int: تعداد رکوردهای تغییر یافته
        """
        query = f"""
            UPDATE {FAReport.TABLE} 
            SET status = %s,
                file_path = COALESCE(%s, file_path),
                chart_path = COALESCE(%s, chart_path),
                error_message = COALESCE(%s, error_message),
                updated_at = CURRENT_TIMESTAMP
            WHERE id = %s
        """
        return db.execute_update(query, (status, file_path, chart_path, error_message, report_id))
    
    @staticmethod
    def get_by_id(report_id):
        """
        دریافت گزارش بر اساس ID
        
        Args:
            report_id: شناسه گزارش
        
        Returns:
            dict: اطلاعات گزارش یا None
        """
        query = f"SELECT * FROM {FAReport.TABLE} WHERE id = %s"
        result = db.execute_query(query, (report_id,))
        return result[0] if result else None


class FALog:
    """مدل لاگ تحلیل - جدول: FA-Logs"""
    TABLE = '`FA-Logs`'
    
    @staticmethod
    def create(action, status, records_processed=0, error_message=None, duration_seconds=0, details=None):
        """
        ایجاد لاگ تحلیل
        
        Args:
            action: نام عملیات
            status: وضعیت
            records_processed: تعداد رکوردها
            error_message: پیام خطا
            duration_seconds: مدت زمان
            details: اطلاعات تکمیلی (JSON)
        
        Returns:
            int: تعداد رکوردهای تغییر یافته
        """
        import json
        query = f"""
            INSERT INTO {FALog.TABLE} (
                run_date, action, status, records_processed, error_message, duration_seconds, details
            ) VALUES (CURDATE(), %s, %s, %s, %s, %s, %s)
        """
        return db.execute_update(
            query,
            (action, status, records_processed, error_message, duration_seconds, 
             json.dumps(details) if details else None)
        )