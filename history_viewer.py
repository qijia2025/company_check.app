import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import pandas as pd
from datetime import datetime
from tkcalendar import DateEntry  # 需要安装: pip install tkcalendar
import os

class HistoryViewer:
    def __init__(self, parent, db_path):
        self.parent = parent
        self.db_path = db_path
        self.window = None
        self.operation_types = ["全部", "标记正常", "新增待核查"]  # 可用的操作类型
        
    def show(self):
        """显示历史记录窗口"""
        self.window = tk.Toplevel(self.parent)
        self.window.title("操作历史记录")
        self.window.geometry("1000x700")
        
        self._create_widgets()
        self._load_history()
        
    def _create_widgets(self):
        """创建窗口组件"""
        # 创建筛选框架
        self._create_filter_frame()
        
        # 创建表格框架
        self._create_table_frame()
        
    def _create_filter_frame(self):
        """创建筛选框架"""
        filter_frame = ttk.LabelFrame(self.window, text="筛选条件")
        filter_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # 第一行：日期选择
        date_frame = ttk.Frame(filter_frame)
        date_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(date_frame, text="开始日期:").pack(side=tk.LEFT)
        self.start_date = DateEntry(date_frame, width=12, background='darkblue',
                                  foreground='white', borderwidth=2)
        self.start_date.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(date_frame, text="结束日期:").pack(side=tk.LEFT)
        self.end_date = DateEntry(date_frame, width=12, background='darkblue',
                                foreground='white', borderwidth=2)
        self.end_date.pack(side=tk.LEFT, padx=5)
        
        # 第二行：企业名称和操作类型
        search_frame = ttk.Frame(filter_frame)
        search_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(search_frame, text="企业名称:").pack(side=tk.LEFT)
        self.company_var = tk.StringVar()
        ttk.Entry(search_frame, textvariable=self.company_var).pack(side=tk.LEFT, padx=5)
        
        ttk.Label(search_frame, text="操作类型:").pack(side=tk.LEFT)
        self.operation_var = tk.StringVar(value="全部")
        ttk.Combobox(search_frame, textvariable=self.operation_var, 
                    values=self.operation_types, state='readonly').pack(side=tk.LEFT, padx=5)
        
        # 按钮框架
        btn_frame = ttk.Frame(filter_frame)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(btn_frame, text="搜索", command=self._apply_filters).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="重置", command=self._reset_filters).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="导出当前结果", command=self._export_current).pack(side=tk.RIGHT, padx=5)
        
    def _create_table_frame(self):
        """创建表格框架"""
        table_frame = ttk.Frame(self.window)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 创建Treeview，添加file_path作为隐藏列
        columns = ("序号", "时间", "企业名称", "操作", "详细信息", "查看核查", "file_path")
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings')

        # 设置列标题和宽度
        widths = {"序号": 60, "时间": 150, "企业名称": 200, "操作": 100, "详细信息": 350, "查看核查": 100}
        for col in columns:
            if col != "file_path":  # 跳过隐藏列的显示设置
                self.tree.heading(col, text=col)
                self.tree.column(col, width=widths.get(col, 100))
        
        # 隐藏file_path列
        self.tree.column("file_path", width=0, stretch=False)

        # 创建按钮样式
        style = ttk.Style()
        style.configure(
            "Clickable.Treeview",
            background="#F5F5F5",
            foreground="black",
            fieldbackground="#F5F5F5"
        )
        
        # 设置鼠标悬停效果
        style.map(
            "Clickable.Treeview",
            background=[("selected", "#0078D7")],
            foreground=[("selected", "white")]
        )
        
        self.tree.configure(style="Clickable.Treeview")

        # 绑定点击和悬停事件
        self.tree.bind('<Double-1>', self._on_tree_double_click)
        self.tree.bind('<Motion>', self._on_mouse_motion)
        self.tree.bind('<Leave>', self._on_mouse_leave)

        # 添加滚动条
        self._add_scrollbars(table_frame)
        
    def _add_scrollbars(self, frame):
        """添加滚动条"""
        vsb = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        hsb.pack(side=tk.BOTTOM, fill=tk.X)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
    def _apply_filters(self):
        """应用筛选条件"""
        self._load_history()
        
    def _reset_filters(self):
        """重置筛选条件"""
        self.start_date.set_date(datetime.now().replace(year=datetime.now().year-1))
        self.end_date.set_date(datetime.now())
        self.company_var.set("")
        self.operation_var.set("全部")
        self._load_history()
        
    def _load_history(self):
        """加载历史记录"""
        # 清空现有数据
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            with sqlite3.connect(self.db_path) as conn:
                # 设置时区为本地时区
                conn.execute("PRAGMA datetime_format = 'YYYY-MM-DD HH:mm:ss'")
                
                query = """
                    SELECT datetime(timestamp, 'localtime'), company_name, operation, details, file_path 
                    FROM operation_history 
                    WHERE 1=1
                """
                params = []

                # 添加日期筛选
                start_date = datetime.combine(self.start_date.get_date(), datetime.min.time())
                end_date = datetime.combine(self.end_date.get_date(), datetime.max.time())
                
                query += " AND timestamp BETWEEN ? AND ?"
                params.extend([
                    start_date.strftime('%Y-%m-%d %H:%M:%S'),
                    end_date.strftime('%Y-%m-%d %H:%M:%S')
                ])

                # 添加企业名称筛选
                company_name = self.company_var.get().strip()
                if company_name:
                    query += " AND company_name LIKE ?"
                    params.append(f'%{company_name}%')

                # 添加操作类型筛选
                operation_type = self.operation_var.get()
                if operation_type != "全部":
                    query += " AND operation = ?"
                    params.append(operation_type)

                query += " ORDER BY timestamp DESC"
                
                cursor = conn.cursor()
                cursor.execute(query, params)
                
                for idx, row in enumerate(cursor.fetchall(), 1):
                    timestamp, company_name, operation, details, file_path = row
                    # 修改显示文本
                    view_button = "👆 点击查看" if file_path and file_path != "None" else "无文件"
                    values = [idx, timestamp, company_name, operation, details, view_button, file_path]
                    self.tree.insert('', 'end', values=values)
                    
        except Exception as e:
            messagebox.showerror("错误", f"加载历史记录失败: {str(e)}")
            
    def _export_current(self):
        """导出当前筛选结果"""
        if not self.tree.get_children():
            messagebox.showwarning("警告", "没有可导出的数据")
            return
            
        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            initialfile=f"操作历史记录_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        )
        
        if not file_path:
            return
            
        try:
            # 获取当前表格数据
            data = []
            for item in self.tree.get_children():
                data.append(self.tree.item(item)['values'])
                
            # 创建DataFrame并导出
            df = pd.DataFrame(data, columns=["序号", "时间", "企业名称", "操作", "详细信息", "查看核查"])
            df.to_excel(file_path, index=False)
            messagebox.showinfo("成功", f"历史记录已导出至: {file_path}")
            
        except Exception as e:
            messagebox.showerror("错误", f"导出失败: {str(e)}") 

    def _on_mouse_motion(self, event):
        """处理鼠标悬停事件"""
        item = self.tree.identify_row(event.y)
        col = self.tree.identify_column(event.x)
        
        # 重置所有项的样式
        for all_item in self.tree.get_children():
            self.tree.item(all_item, tags=())
        
        if item and col:
            col_name = self.tree.heading(col)['text']
            if col_name == "查看核查":
                values = self.tree.item(item)['values']
                if values and values[6] and values[6] != "None":  # 检查是否有文件路径
                    self.tree.item(item, tags=('hoverable',))
                    # 显示提示文本
                    self.tree.tag_configure('hoverable', foreground='blue')
                    return
        
        self.tree.configure(cursor="")

    def _on_mouse_leave(self, event):
        """处理鼠标离开事件"""
        for item in self.tree.get_children():
            self.tree.item(item, tags=())

    def _on_tree_double_click(self, event):
        """处理双击事件"""
        item = self.tree.selection()[0]
        col = self.tree.identify_column(event.x)
        col_name = self.tree.heading(col)['text']
        
        if col_name == "查看核查":
            values = self.tree.item(item)['values']
            file_path = values[6]  # 获取file_path
            if file_path and file_path != "None" and os.path.exists(file_path):
                # 添加点击效果
                self.tree.item(item, tags=('clicked',))
                self.tree.tag_configure('clicked', background='#E1E1E1')
                self.window.after(200, lambda: self.tree.item(item, tags=()))  # 200ms后恢复正常
                
                try:
                    df = pd.read_excel(file_path)
                    self._show_verification_result(df)
                except Exception as e:
                    messagebox.showerror("错误", f"打开核查结果失败: {str(e)}")
            else:
                messagebox.showerror("错误", "找不到核查结果文件")

    def _show_verification_result(self, df):
        """显示核查结果"""
        result_window = tk.Toplevel(self.window)
        result_window.title("核查结果详情")
        result_window.geometry("800x600")

        # 创建表格
        table_frame = ttk.Frame(result_window)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 获取所有列
        columns = list(df.columns)
        tree = ttk.Treeview(table_frame, columns=columns, show='headings', style="Custom.Treeview")

        # 设置列标题和宽度
        for col in columns:
            tree.heading(col, text=col)
            width = 150 if col in ["单位名称", "校招时间/方式", "合作形式", "上报学院"] else 100
            tree.column(col, width=width)

        # 添加数据
        for idx, row in df.iterrows():
            values = [str(row[col]) if pd.notna(row[col]) else "" for col in columns]
            tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
            tree.insert('', 'end', values=values, tags=(tag,))

        # 设置交替行颜色
        tree.tag_configure('evenrow', background='#F0F8FF')
        tree.tag_configure('oddrow', background='white')

        # 添加滚动条
        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        hsb.pack(side=tk.BOTTOM, fill=tk.X)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # 添加导出按钮
        btn_frame = ttk.Frame(result_window)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(btn_frame, text="导出", 
                   command=lambda: self._export_verification_result(df)).pack(side=tk.RIGHT, padx=5)

    def _export_verification_result(self, df):
        """导出核查结果"""
        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            initialfile=f"核查结果_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        )
        
        if file_path:
            try:
                df.to_excel(file_path, index=False)
                messagebox.showinfo("成功", f"核查结果已导出至: {file_path}")
            except Exception as e:
                messagebox.showerror("错误", f"导出失败: {str(e)}") 