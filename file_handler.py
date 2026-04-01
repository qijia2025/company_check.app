import pandas as pd
from tkinter import filedialog, messagebox
from datetime import datetime
import os
import logging

class FileHandler:
    def __init__(self, cache_path):
        self.cache_path = cache_path

    def save_to_cache(self, df: pd.DataFrame):
        """保存数据到缓存文件"""
        try:
            df.to_excel(self.cache_path, index=False)
        except Exception as e:
            logging.error(f"保存缓存失败: {str(e)}")
            raise

    def load_from_cache(self):
        """从缓存文件加载数据"""
        try:
            if os.path.exists(self.cache_path):
                df = pd.read_excel(self.cache_path)
                return self._convert_numeric_columns(df)
            return None
        except Exception as e:
            logging.error(f"加载缓存失败: {str(e)}")
            raise

    def export_data(self, df: pd.DataFrame, data_type: str):
        """导出数据到Excel"""
        if df is None or df.empty:
            messagebox.showwarning("警告", "没有可导出的数据")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            initialfile=f"企业核查_{data_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        )
        
        if not file_path:
            return
            
        try:
            df.to_excel(file_path, index=False)
            messagebox.showinfo("成功", 
                f"文件已保存至: {file_path}\n"
                f"共导出 {len(df)} 条记录")
        except Exception as e:
            messagebox.showerror("错误", f"保存失败: {str(e)}")

    def _convert_numeric_columns(self, df: pd.DataFrame):
        """转换数值列"""
        numeric_columns = [col for col in df.columns 
                         if col not in ["单位名称", "企业规模", "实缴资本", "原文件导入名称"]]
        for col in numeric_columns:
            try:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            except:
                continue
        return df 