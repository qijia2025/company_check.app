import sqlite3
from datetime import datetime
import logging

class DatabaseManager:
    def __init__(self, db_path):
        self.db_path = db_path
        self._init_database()
        self._migrate_database()
        
    def _init_database(self):
        """初始化数据库表"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute('''
                    CREATE TABLE IF NOT EXISTS operation_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        company_name TEXT NOT NULL,
                        operation TEXT NOT NULL,
                        details TEXT,
                        file_path TEXT,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
        except Exception as e:
            logging.error(f"数据库初始化失败: {str(e)}")
            raise

    def _migrate_database(self):
        """数据库迁移"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                # 检查file_path列是否存在
                cursor = conn.cursor()
                cursor.execute("PRAGMA table_info(operation_history)")
                columns = [column[1] for column in cursor.fetchall()]
                
                # 如果file_path列不存在，添加它
                if 'file_path' not in columns:
                    conn.execute("ALTER TABLE operation_history ADD COLUMN file_path TEXT")
                    logging.info("成功添加file_path列")
        except Exception as e:
            logging.error(f"数据库迁移失败: {str(e)}")
            raise

    def record_operation(self, company_name: str, operation: str, details: str = None, file_path: str = None):
        """记录操作历史"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(
                    "INSERT INTO operation_history (company_name, operation, details, file_path) VALUES (?, ?, ?, ?)",
                    (company_name, operation, details, file_path)
                )
        except Exception as e:
            logging.error(f"记录操作失败: {str(e)}")
            raise

    def get_abnormal_companies(self):
        """获取所有标记为已核查的企业"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT DISTINCT company_name, details
                    FROM operation_history 
                    WHERE operation = '标记正常'
                """)
                return cursor.fetchall()
        except Exception as e:
            logging.error(f"获取正常企业失败: {str(e)}")
            raise 

    def update_history_records(self):
        """更新历史记录"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                # 更新操作类型
                conn.execute("""
                    UPDATE operation_history 
                    SET operation = '标记正常'
                    WHERE operation = '标记异常'
                """)
                
                # 更新详细信息
                conn.execute("""
                    UPDATE operation_history 
                    SET details = REPLACE(details, '异常原因', '正常原因')
                    WHERE details LIKE '%异常原因%'
                """)
                
                logging.info("成功更新历史记录")
        except Exception as e:
            logging.error(f"更新历史记录失败: {str(e)}")
            raise 