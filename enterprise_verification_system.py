import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pandas as pd
import sqlite3
from datetime import datetime
import threading
import os
from typing import Optional
import logging
from qiye_he_cha import ExcelProcessor
from database_manager import DatabaseManager
from data_table_view import DataTableView
from file_handler import FileHandler
from data_processor import DataProcessor
from history_viewer import HistoryViewer

class EnterpriseVerificationSystem:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("企业核查管理系统")
        self.root.geometry("1200x800")
        
        # 数据存储
        self.pending_df: Optional[pd.DataFrame] = None
        self.db_path = "enterprise_history.db"
        self.cache_path = "cache.xlsx"
        
        # 初始化组件
        self.db_manager = DatabaseManager(self.db_path)
        self.db_manager.update_history_records()  # 更新历史记录
        self.file_handler = FileHandler(self.cache_path)
        self.data_processor = DataProcessor(self.db_manager, self.file_handler)
        
        # 创建UI组件
        self._create_widgets()
        
        # 加载缓存数据
        self._load_cache()

    def _create_widgets(self):
        """创建GUI组件"""
        # 顶部按钮框架
        self._create_button_frame()
        
        # 搜索框架
        self._create_search_frame()
        
        # 进度条和状态栏
        self._create_status_frame()
        
        # 数据表格
        self.table_view = DataTableView(self.root)

    def _create_button_frame(self):
        """创建按钮框架"""
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)

        # 上传按钮
        ttk.Button(btn_frame, text="上传原始数据", 
                  command=self._upload_original_data).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="上传天眼查数据", 
                  command=self._upload_tianyan_data).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="上传核查结果", 
                  command=self._upload_verification_result).pack(side=tk.LEFT, padx=5)
        
        # 同步历史核查按钮
        ttk.Button(btn_frame, text="同步历史核查", 
                  command=self._sync_historical_verification).pack(side=tk.LEFT, padx=5)

        # 下载按钮
        ttk.Button(btn_frame, text="下载当前数据", 
                  command=self._download_current_data).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="下载天眼查合并", 
                  command=lambda: self.file_handler.export_data(
                      self.data_processor.pending_df, "tianyan")).pack(side=tk.LEFT, padx=5)
        
        # 历史记录按钮
        ttk.Button(btn_frame, text="查看历史记录", 
                  command=self._show_history).pack(side=tk.LEFT, padx=5)

    def _create_search_frame(self):
        """创建搜索框架"""
        search_frame = ttk.Frame(self.root)
        search_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(search_frame, text="企业搜索:").pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self._on_search_change)
        ttk.Entry(search_frame, textvariable=self.search_var).pack(
            side=tk.LEFT, fill=tk.X, expand=True)

    def _create_status_frame(self):
        """创建状态框架"""
        self.progress_var = tk.DoubleVar()
        self.progress = ttk.Progressbar(
            self.root, variable=self.progress_var, maximum=100)
        self.progress.pack(fill=tk.X, padx=5, pady=5)

        self.status_var = tk.StringVar(value="就绪")
        self.status_label = ttk.Label(
            self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        self.status_label.pack(side=tk.BOTTOM, fill=tk.X)

    def _load_cache(self):
        """加载缓存数据"""
        try:
            self.data_processor.pending_df = self.file_handler.load_from_cache()
            if self.data_processor.pending_df is not None:
                self.table_view.update_data(
                    self.data_processor.pending_df,
                    self.data_processor.format_college_distribution
                )
        except Exception as e:
            logging.error(f"加载缓存失败: {str(e)}")
            messagebox.showerror("错误", "加载缓存数据失败")

    def _upload_original_data(self):
        """上传原始数据"""
        file_path = filedialog.askopenfilename(
            filetypes=[("Excel files", "*.xlsx *.xls")])
        if not file_path:
            return

        def process_file():
            try:
                self.status_var.set(f"正在处理文件: {os.path.basename(file_path)}...")
                self.progress_var.set(10)
                
                df, count = self.data_processor.process_original_data(file_path)
                
                self.progress_var.set(90)
                self.table_view.update_data(df, self.data_processor.format_college_distribution)
                
                self.status_var.set(f"成功处理 {count} 条记录")
                messagebox.showinfo("成功", f"数据处理完成\n共处理 {count} 条记录")
                
            except Exception as e:
                self.status_var.set(f"处理失败: {str(e)}")
                messagebox.showerror("错误", f"处理失败: {str(e)}")
            finally:
                self.progress_var.set(0)

        threading.Thread(target=process_file, daemon=True).start()

    def _upload_tianyan_data(self):
        """上传天眼查数据"""
        file_path = filedialog.askopenfilename(
            filetypes=[("Excel files", "*.xlsx *.xls")])
        if not file_path:
            return

        def process_file():
            try:
                self.status_var.set("正在处理天眼查数据...")
                self.progress_var.set(30)
                
                df = self.data_processor.process_tianyan_data(file_path)
                
                self.progress_var.set(90)
                self.table_view.update_data(df, self.data_processor.format_college_distribution)
                
                self.status_var.set("天眼查数据处理完成")
                messagebox.showinfo("成功", "天眼查数据处理完成")
                
            except Exception as e:
                self.status_var.set(f"处理失败: {str(e)}")
                messagebox.showerror("错误", f"处理失败: {str(e)}")
            finally:
                self.progress_var.set(0)

        threading.Thread(target=process_file, daemon=True).start()

    def _upload_verification_result(self):
        """上传核查结果"""
        self._show_template_dialog()

    def _show_template_dialog(self):
        """显示模板下载对话框"""
        dialog = tk.Toplevel(self.root)
        dialog.title("上传核查结果")
        dialog.geometry("400x200")
        dialog.transient(self.root)
        dialog.grab_set()

        # 居中显示
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")

        # 提示信息
        ttk.Label(dialog, text="请先下载模板，按要求填写后再上传",
                 font=("Arial", 11)).pack(pady=20)
        ttk.Label(dialog, text="必需字段：单位名称、是否专业相关、校招时间/方式、合作形式",
                 foreground="red").pack(pady=5)

        # 按钮框架
        btn_frame = ttk.Frame(dialog)
        btn_frame.pack(pady=20)

        ttk.Button(btn_frame, text="下载模板",
                  command=lambda: self._download_template(dialog)).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="选择文件上传",
                  command=lambda: self._select_and_upload(dialog)).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="取消",
                  command=dialog.destroy).pack(side=tk.LEFT, padx=10)

    def _download_template(self, dialog):
        """下载核查结果模板"""
        try:
            save_path = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx")],
                initialfile="核查结果模板.xlsx")

            if save_path:
                template_df = pd.DataFrame(columns=['单位名称', '是否专业相关', '校招时间/方式', '合作形式'])
                template_df.to_excel(save_path, index=False)
                messagebox.showinfo("成功", "模板下载成功！")
        except Exception as e:
            messagebox.showerror("错误", f"模板下载失败: {str(e)}")

    def _select_and_upload(self, dialog):
        """选择文件并上传"""
        dialog.destroy()
        file_path = filedialog.askopenfilename(
            filetypes=[("Excel files", "*.xlsx *.xls")])
        if not file_path:
            return

        def process_file():
            try:
                self.status_var.set("正在处理核查结果...")
                self.progress_var.set(30)

                df, abnormal_count, removed_count = self.data_processor.process_verification_result(file_path)

                self.progress_var.set(90)
                self.table_view.update_data(df, self.data_processor.format_college_distribution)

                if abnormal_count > 0:
                    self.status_var.set(f"成功移除 {removed_count} 家异常企业")
                    messagebox.showinfo("成功",
                        f"处理完成\n"
                        f"共发现 {abnormal_count} 家异常企业\n"
                        f"成功移除 {removed_count} 家企业")
                else:
                    self.status_var.set("未发现异常企业")
                    messagebox.showinfo("提示", "未发现异常企业")

            except Exception as e:
                self.status_var.set(f"处理失败: {str(e)}")
                messagebox.showerror("错误", f"处理失败: {str(e)}")
            finally:
                self.progress_var.set(0)

        threading.Thread(target=process_file, daemon=True).start()

    def _sync_historical_verification(self):
        """同步历史核查信息"""
        if self.data_processor.pending_df is None:
            messagebox.showwarning("警告", "没有待处理的数据")
            return

        def process_sync():
            try:
                self.status_var.set("正在同步历史核查信息...")
                self.progress_var.set(30)
                
                abnormal_companies = self.db_manager.get_abnormal_companies()
                if not abnormal_companies:
                    self.status_var.set("未找到历史核查记录")
                    messagebox.showinfo("提示", "未找到历史核查记录")
                    return

                companies_to_remove = [company[0] for company in abnormal_companies]
                original_count = len(self.data_processor.pending_df)
                
                self.data_processor.pending_df = self.data_processor.pending_df[
                    ~self.data_processor.pending_df['单位名称'].isin(companies_to_remove)]
                
                removed_count = original_count - len(self.data_processor.pending_df)
                
                self.file_handler.save_to_cache(self.data_processor.pending_df)
                self.table_view.update_data(
                    self.data_processor.pending_df,
                    self.data_processor.format_college_distribution
                )

                self.status_var.set(f"成功移除 {removed_count} 家历史异常企业")
                messagebox.showinfo("成功", 
                    f"同步完成\n"
                    f"历史异常企业总数：{len(companies_to_remove)} 家\n"
                    f"本次移除企业数：{removed_count} 家")
                
            except Exception as e:
                self.status_var.set(f"同步失败: {str(e)}")
                messagebox.showerror("错误", f"同步失败: {str(e)}")
            finally:
                self.progress_var.set(0)

        threading.Thread(target=process_sync, daemon=True).start()

    def _download_current_data(self):
        """下载当前显示的数据"""
        search_text = self.search_var.get().strip()
        if search_text:
            df = self.data_processor.pending_df[
                self.data_processor.pending_df['单位名称'].str.contains(search_text, na=False)
            ]
        else:
            df = self.data_processor.pending_df
            
        self.file_handler.export_data(df, "current")

    def _show_history(self):
        """显示历史记录"""
        history_viewer = HistoryViewer(self.root, self.db_manager.db_path)
        history_viewer.show()

    def _on_search_change(self, *args):
        """搜索框内容变化时的回调"""
        search_text = self.search_var.get().strip()
        if not search_text:
            self.table_view.update_data(
                self.data_processor.pending_df,
                self.data_processor.format_college_distribution
            )
            return

        if self.data_processor.pending_df is not None:
            filtered_df = self.data_processor.pending_df[
                self.data_processor.pending_df['单位名称'].str.contains(search_text, na=False)
            ]
            self.table_view.update_data(
                filtered_df,
                self.data_processor.format_college_distribution
            )

def main():
    root = tk.Tk()
    app = EnterpriseVerificationSystem(root)
    root.mainloop()

if __name__ == "__main__":
    main()