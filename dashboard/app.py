from flask import Flask, render_template, jsonify
from config.settings import settings
from core.models import AhromDailyAverage
import logging

logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = settings.SECRET_KEY


@app.route('/')
def index():
    """صفحه اصلی با نمودار"""
    return render_template('index.html', app_name=settings.APP_NAME)


@app.route('/leveraged-funds')
def leveraged_funds():
    """صفحه صندوق‌های اهرمی"""
    return render_template('leveraged_funds.html', app_name=settings.APP_NAME)


@app.route('/api/averages')
def get_averages():
    """API دریافت میانگین روزانه"""
    try:
        data = AhromDailyAverage.get_last_n_days(30)
        
        if not data:
            return jsonify({'status': 'success', 'data': []})
        
        result = []
        for row in data:
            result.append({
                'date': row['report_date'].strftime('%Y-%m-%d'),
                'stock': float(row['avg_stock_percent'] or 0),
                'bond': float(row['avg_bond_percent'] or 0),
                'fund_units': float(row['avg_fund_units_percent'] or 0),
                'certificate': float(row['avg_certificate_percent'] or 0),
                'bank_deposit': float(row['avg_bank_deposit_percent'] or 0),
                'cash': float(row['avg_cash_percent'] or 0),
                'other': float(row['avg_other_assets_percent'] or 0),
                'fund_count': row['fund_count'] or 0
            })
        
        return jsonify({'status': 'success', 'data': result})
        
    except Exception as e:
        logger.error(f"API error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500


if __name__ == '__main__':
    app.run(
        host=settings.DASHBOARD_HOST,
        port=settings.DASHBOARD_PORT,
        debug=settings.DEBUG
    )