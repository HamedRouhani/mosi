import pymysql
import pymysql.cursors
from contextlib import contextmanager
from config.db_config import db_config
import logging
import os

logger = logging.getLogger(__name__)

class Database:
    """اتصال به دیتابیس با پشتیبانی از سوکت"""
    
    def __init__(self):
        self.host = db_config.HOST
        self.port = db_config.PORT
        self.user = db_config.USER
        self.password = db_config.PASSWORD
        self.database = db_config.DATABASE
        self.charset = db_config.CHARSET
        self.unix_socket = db_config.UNIX_SOCKET
        
        # بررسی وجود سوکت
        self.use_socket = os.path.exists(self.unix_socket)
        if self.use_socket:
            logger.info(f"✅ Using socket: {self.unix_socket}")
        else:
            logger.info(f"ℹ️ Socket not found, using TCP: {self.host}:{self.port}")
    
    @contextmanager
    def get_connection(self):
        """مدیریت اتصال دیتابیس"""
        conn = None
        try:
            if self.use_socket:
                # اتصال از طریق سوکت
                conn = pymysql.connect(
                    user=self.user,
                    password=self.password,
                    database=self.database,
                    charset=self.charset,
                    unix_socket=self.unix_socket,
                    cursorclass=pymysql.cursors.DictCursor,
                    autocommit=False
                )
                logger.debug(f"Connected via socket: {self.unix_socket}")
            else:
                # اتصال از طریق TCP
                conn = pymysql.connect(
                    host=self.host,
                    port=self.port,
                    user=self.user,
                    password=self.password,
                    database=self.database,
                    charset=self.charset,
                    cursorclass=pymysql.cursors.DictCursor,
                    autocommit=False
                )
                logger.debug(f"Connected via TCP: {self.host}:{self.port}")
            
            yield conn
        except Exception as e:
            logger.error(f"Database connection error: {e}")
            raise
        finally:
            if conn:
                conn.close()
    
    def execute_query(self, query, params=None):
        """اجرای کوئری SELECT"""
        with self.get_connection() as conn:
            if conn is None:
                return []
            cursor = conn.cursor()
            try:
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                return cursor.fetchall()
            except Exception as e:
                logger.error(f"Query error: {e}")
                raise
    
    def execute_update(self, query, params=None):
        """اجرای کوئری INSERT/UPDATE/DELETE"""
        with self.get_connection() as conn:
            if conn is None:
                return 0
            cursor = conn.cursor()
            try:
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                conn.commit()
                return cursor.rowcount
            except Exception as e:
                conn.rollback()
                logger.error(f"Update error: {e}")
                raise
    
    def execute_many(self, query, params_list):
        """اجرای چندین کوئری با هم"""
        with self.get_connection() as conn:
            if conn is None:
                return 0
            cursor = conn.cursor()
            try:
                cursor.executemany(query, params_list)
                conn.commit()
                return cursor.rowcount
            except Exception as e:
                conn.rollback()
                logger.error(f"Batch error: {e}")
                raise
    
    def test_connection(self):
        """تست اتصال به دیتابیس"""
        try:
            with self.get_connection() as conn:
                if conn is None:
                    return False
                cursor = conn.cursor()
                cursor.execute("SELECT 1")
                return True
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False
    
    def get_db_info(self):
        """دریافت اطلاعات دیتابیس"""
        return {
            'name': self.database,
            'host': self.host,
            'port': self.port,
            'socket': self.unix_socket if self.use_socket else None,
            'use_socket': self.use_socket,
            'active': True,
            'connected': self.test_connection()
        }

# نمونه دیتابیس
db = Database()