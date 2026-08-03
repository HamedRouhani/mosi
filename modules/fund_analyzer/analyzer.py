# -*- coding: utf-8 -*-
"""
analyzer.py - تحلیل و رسم نمودار از داده‌های دیتابیس
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import matplotlib.ticker as mticker
from datetime import datetime
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
    HAS_PERSIAN = True
except ImportError:
    HAS_PERSIAN = False

class FundAnalyzer:
    """تحلیل و رسم نمودار صندوق‌ها"""
    
    TARGET_COLUMNS = [
        "درصد سهام",
        "درصد اوراق",
        "درصد واحد صندوق‌ها",
        "درصد گواهی سپرده",
        "درصد سپرده بانکی",
        "درصد وجه نقد",
        "درصد سایر دارایی‌ها"
    ]
    
    COLOR_PALETTE = [
        "#1B4F72", "#D68910", "#117864", "#B03A2E",
        "#6C3483", "#2874A6", "#7D6608",
    ]
    
    BG_COLOR = "#FAFAFA"
    GRID_COLOR = "#DDDDDD"
    TEXT_COLOR = "#222222"
    
    def __init__(self, db=None, output_dir="reports"):
        self.db = db
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True, parents=True)
        self._setup_font()
    
    def _setup_font(self):
        """تنظیم فونت"""
        font_paths = [
            "/usr/share/fonts/truetype/vazirmatn/Vazirmatn-Regular.ttf",
            "./fonts/Vazirmatn-Regular.ttf",
        ]
        
        font_loaded = False
        for font_path in font_paths:
            if os.path.exists(font_path):
                try:
                    fm.fontManager.addfont(font_path)
                    font_family = fm.FontProperties(fname=font_path).get_name()
                    plt.rcParams["font.family"] = font_family
                    font_loaded = True
                    break
                except:
                    pass
        
        if not font_loaded:
            plt.rcParams["font.family"] = "DejaVu Sans"
        
        plt.rcParams["axes.unicode_minus"] = False
    
    def rtl(self, text):
        """تبدیل متن به راست‌چین"""
        if not text:
            return ""
        if HAS_PERSIAN:
            try:
                reshaped = arabic_reshaper.reshape(str(text))
                return get_display(reshaped)
            except:
                return str(text)
        return str(text)
    
    def get_data_from_db(self, start_date, end_date):
        """دریافت داده از دیتابیس"""
        from utils.date_utils import convert_persian_to_gregorian
        
        start_g = convert_persian_to_gregorian(start_date)
        end_g = convert_persian_to_gregorian(end_date)
        
        if not start_g or not end_g:
            logger.error("Invalid date format")
            return pd.DataFrame()
        
        query = """
            SELECT 
                report_date,
                avg_stock_percent,
                avg_bond_percent,
                avg_fund_units_percent,
                avg_certificate_percent,
                avg_bank_deposit_percent,
                avg_cash_percent,
                avg_other_assets_percent,
                fund_count
            FROM `Ahrom-DailyAverages`
            WHERE report_date BETWEEN %s AND %s
            ORDER BY report_date ASC
        """
        
        try:
            result = self.db.execute_query(query, (start_g, end_g))
            
            if not result:
                logger.warning("No data found in database")
                return pd.DataFrame()
            
            df = pd.DataFrame(result)
            
            column_mapping = {
                'report_date': 'تاریخ',
                'avg_stock_percent': 'درصد سهام',
                'avg_bond_percent': 'درصد اوراق',
                'avg_fund_units_percent': 'درصد واحد صندوق‌ها',
                'avg_certificate_percent': 'درصد گواهی سپرده',
                'avg_bank_deposit_percent': 'درصد سپرده بانکی',
                'avg_cash_percent': 'درصد وجه نقد',
                'avg_other_assets_percent': 'درصد سایر دارایی‌ها',
                'fund_count': 'تعداد صندوق'
            }
            
            df = df.rename(columns=column_mapping)
            
            for col in self.TARGET_COLUMNS:
                if col in df.columns:
                    df[col] = df[col].round(2)
            
            logger.info(f"✅ Retrieved {len(df)} records from database")
            return df
            
        except Exception as e:
            logger.error(f"Error getting data: {e}")
            return pd.DataFrame()
    
    def save_excel(self, df, filename=None):
        """ذخیره در اکسل"""
        if df.empty:
            logger.warning("No data to save")
            return None
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"average_report_{timestamp}.xlsx"
        
        filepath = self.output_dir / filename
        
        try:
            with pd.ExcelWriter(filepath, engine="openpyxl") as writer:
                df.to_excel(writer, sheet_name="میانگین روزانه", index=False)
                
                ws = writer.sheets["میانگین روزانه"]
                for column in ws.columns:
                    max_length = max(
                        (len(str(cell.value)) if cell.value is not None else 0)
                        for cell in column
                    )
                    ws.column_dimensions[column[0].column_letter].width = min(max_length + 3, 22)
            
            logger.info(f"✅ Excel saved: {filepath}")
            return str(filepath)
            
        except Exception as e:
            logger.error(f"Error saving Excel: {e}")
            return None
    
    def save_chart(self, df, filename=None, title=None):
        """رسم و ذخیره نمودار"""
        if df.empty:
            logger.warning("No data to plot")
            return None
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"average_chart_{timestamp}.png"
        
        filepath = self.output_dir / filename
        
        try:
            dates = df["تاریخ"].tolist()
            x = list(range(len(dates)))
            
            fig, ax = plt.subplots(figsize=(15, 8.5), dpi=200)
            fig.patch.set_facecolor(self.BG_COLOR)
            ax.set_facecolor(self.BG_COLOR)
            
            for i, col in enumerate(self.TARGET_COLUMNS):
                if col in df.columns:
                    color = self.COLOR_PALETTE[i % len(self.COLOR_PALETTE)]
                    ax.plot(
                        x, df[col],
                        marker="o", markersize=5.5, linewidth=2.4, color=color,
                        label=self.rtl(col), solid_capstyle="round",
                        markeredgecolor=self.BG_COLOR, markeredgewidth=0.8, zorder=3,
                    )
            
            ax.set_xticks(x)
            ax.set_xticklabels(dates, rotation=45, ha="right", fontsize=9, color=self.TEXT_COLOR)
            ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:.0f}%"))
            ax.tick_params(axis="y", labelsize=10, colors=self.TEXT_COLOR)
            
            ax.set_ylabel(self.rtl("درصد از کل دارایی"), fontsize=12, color=self.TEXT_COLOR, labelpad=12)
            ax.set_xlabel(self.rtl("تاریخ"), fontsize=12, color=self.TEXT_COLOR, labelpad=12)
            
            ax.grid(axis="y", color=self.GRID_COLOR, linewidth=0.8, linestyle="--", zorder=0)
            ax.set_axisbelow(True)
            
            for spine_name in ["top", "right", "left"]:
                ax.spines[spine_name].set_visible(False)
            ax.spines["bottom"].set_color("#AAAAAA")
            
            if title:
                fig.suptitle(self.rtl(title), fontsize=18, fontweight="bold", color="#111111", y=0.985)
            
            ax.legend(
                loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=4,
                frameon=False, fontsize=10, labelcolor=self.TEXT_COLOR,
            )
            
            fig.text(
                0.99, 0.01, self.rtl("تحلیل داده صندوق‌های سرمایه‌گذاری"),
                ha="right", va="bottom", fontsize=8.5, color="#999999", style="italic",
            )
            
            fig.tight_layout(rect=[0, 0.05, 1, 0.96])
            fig.savefig(filepath, facecolor=self.BG_COLOR, bbox_inches="tight")
            plt.close(fig)
            
            logger.info(f"✅ Chart saved: {filepath}")
            return str(filepath)
            
        except Exception as e:
            logger.error(f"Error saving chart: {e}")
            return None
    
    def generate_report(self, start_date, end_date, title=None):
        """تولید کامل گزارش"""
        logger.info("=" * 60)
        logger.info("📊 Generating Fund Analysis Report")
        logger.info(f"📅 Period: {start_date} to {end_date}")
        logger.info("=" * 60)
        
        result = {
            'status': 'failed',
            'excel_file': None,
            'chart_file': None,
            'records': 0,
            'error': None
        }
        
        try:
            df = self.get_data_from_db(start_date, end_date)
            
            if df.empty:
                result['error'] = "No data available in database"
                logger.error("❌ No data available")
                return result
            
            result['records'] = len(df)
            
            excel_file = self.save_excel(df)
            if excel_file:
                result['excel_file'] = excel_file
            
            chart_title = title or f"میانگین ترکیب دارایی‌های روزانه صندوق‌های درآمد ثابت\nبازه زمانی: {start_date} تا {end_date}"
            chart_file = self.save_chart(df, title=chart_title)
            if chart_file:
                result['chart_file'] = chart_file
            
            result['status'] = 'success'
            logger.info("✅ Report generated successfully!")
            
        except Exception as e:
            result['error'] = str(e)
            logger.error(f"❌ Error generating report: {e}")
        
        return result