import tkinter as tk
from tkinter import ttk
import pandas as pd

class DataTableView:
    def __init__(self, parent):
        self.parent = parent
        self.tree = None
        self._create_table()
        self._setup_style()
        
    def _setup_style(self):
        """设置表格样式"""
        style = ttk.Style()
        
        # 创建自定义样式
        style.configure(
            "Custom.Treeview",
            background="#F5F5F5",  # 默认背景色
            foreground="black",    # 默认文字颜色
            rowheight=30,         # 行高
            fieldbackground="#F5F5F5",  # 表格背景色
            borderwidth=0,        # 边框宽度
            font=('Microsoft YaHei', 10)    # 字体和大小
        )
        
        # 设置选中行的样式
        style.configure(
            "Custom.Treeview.Heading",
            background="#E1E1E1",     # 表头背景色
            foreground="black",        # 表头文字颜色
            relief="flat",            # 表头边框样式
            font=('Arial', 10, 'bold') # 表头字体
        )
        
        # 设置交替行颜色
        style.map(
            "Custom.Treeview",
            background=[("selected", "#0078D7")],  # 选中行的背景色
            foreground=[("selected", "white")]     # 选中行的文字颜色
        )
        
    def _create_table(self):
        """创建数据表格"""
        # 创建表格框架
        table_frame = ttk.Frame(self.parent)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 创建基础列
        base_columns = ["序号", "企业名称", "学院分布", "合计", "参保人数", "企业规模", "实缴资本"]
        self.tree = ttk.Treeview(
            table_frame, 
            columns=base_columns, 
            show='headings',
            style="Custom.Treeview"  # 使用自定义样式
        )
        
        # 设置列标题和宽度
        for col in base_columns:
            self.tree.heading(col, text=col)
            if col == "序号":
                width = 60
            elif col == "学院分布":
                width = 300
            else:
                width = 120
            self.tree.column(col, width=width, minwidth=width)

        # 添加滚动条
        self._add_scrollbars(table_frame)
        
        # 绑定鼠标悬停事件
        self.tree.bind('<Motion>', self._on_motion)
        
        # 设置标签和提示框
        self.hover_label = ttk.Label(
            self.parent,
            background='#FFE4B5',
            relief='solid',
            borderwidth=1,
            font=('Arial', 9)
        )

    def _add_scrollbars(self, frame):
        """添加滚动条"""
        # 创建带样式的滚动条
        style = ttk.Style()
        style.configure("Custom.Vertical.TScrollbar", 
                       background="#E1E1E1",
                       bordercolor="#E1E1E1",
                       arrowcolor="black")
        style.configure("Custom.Horizontal.TScrollbar",
                       background="#E1E1E1",
                       bordercolor="#E1E1E1",
                       arrowcolor="black")
        
        vsb = ttk.Scrollbar(
            frame, 
            orient="vertical", 
            command=self.tree.yview,
            style="Custom.Vertical.TScrollbar"
        )
        hsb = ttk.Scrollbar(
            frame, 
            orient="horizontal", 
            command=self.tree.xview,
            style="Custom.Horizontal.TScrollbar"
        )
        
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        hsb.pack(side=tk.BOTTOM, fill=tk.X)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    def update_data(self, df: pd.DataFrame, format_college_func=None):
        """更新表格数据"""
        # 清空现有数据
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        if df is not None:
            # 添加新数据
            for index, row in df.iterrows():
                college_distribution = format_college_func(row) if format_college_func else ""
                values = [
                    index + 1,
                    row.get("单位名称", ""),
                    college_distribution,
                    row.get("合计", ""),
                    row.get("参保人数", ""),
                    row.get("企业规模", ""),
                    row.get("实缴资本", "")
                ]
                
                # 设置交替行颜色
                tag = 'evenrow' if index % 2 == 0 else 'oddrow'
                self.tree.insert('', 'end', values=values, tags=(tag,))
                
        # 设置交替行的颜色
        self.tree.tag_configure('evenrow', background='#F0F8FF')  # 浅蓝色
        self.tree.tag_configure('oddrow', background='white')
        
    def _on_motion(self, event):
        """处理鼠标悬停事件"""
        # 获取鼠标所在的单元格
        region = self.tree.identify_region(event.x, event.y)
        if region == "cell":
            # 获取单元格信息
            item = self.tree.identify_row(event.y)
            column = self.tree.identify_column(event.x)
            
            # 如果是学院分布列，显示完整内容
            if column == '#3':  # 学院分布列
                cell_value = self.tree.item(item)['values'][2]
                if cell_value:
                    # 显示悬浮提示
                    self.hover_label.configure(text=cell_value)
                    self.hover_label.place(x=event.x + self.tree.winfo_rootx() + 10,
                                         y=event.y + self.tree.winfo_rooty() + 10)
                    return
                    
        # 隐藏提示框
        self.hover_label.place_forget() 