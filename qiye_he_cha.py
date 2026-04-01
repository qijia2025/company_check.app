import pandas as pd
import os

class ExcelProcessor:
    def __init__(self, input_file):
        """初始化类，读取输入文件"""
        self.input_file = input_file
        self.df = None
        self.df2 = None

    def read_excel(self):
        """读取Excel文件"""
        self.df = pd.read_excel(self.input_file)
        return self

    def filter_byqxdm(self):
        """筛选BYQXDM为指定值的行"""
        valid_codes = [10, 11, 12, 751, 752, 753, 754]
        self.df = self.df[self.df['BYQXDM'].isin(valid_codes)]
        return self

    def select_columns(self):
        """只保留需要的列"""
        self.df = self.df[['DWMC', 'SZYX', 'XM']]
        return self

    def count_by_company_and_college(self):
        """统计每个公司在各学院的人数"""
        # 使用pivot_table进行统计
        self.df2 = pd.pivot_table(
            self.df,
            values='XM',
            index='DWMC',
            columns='SZYX',
            aggfunc='count',
            fill_value=0
        ).reset_index()
        
        # 添加合计列
        self.df2['合计'] = self.df2.iloc[:, 1:].sum(axis=1)
        return self

    def filter_by_total(self, min_total=3):
        """筛选合计大于等于指定值的行"""
        self.df2 = self.df2[self.df2['合计'] >= min_total]
        return self

    def rename_columns(self):
        """重命名列"""
        # 将DWMC改为单位名称
        self.df2 = self.df2.rename(columns={'DWMC': '单位名称','XM':'姓名','SZYX':'所在学院'})
        return self

    def save_result(self, output_file):
        """
        保存结果到新的Excel文件
        output_file: 输出文件的完整路径
        """
        # 确保输出目录存在
        output_dir = os.path.dirname(output_file)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        self.df2.to_excel(output_file, index=False)
        print(f"处理完成！文件已保存至: {output_file}")
        return self
    def tianyan_merge(self):
        """
        天眼查合并
        """
        tianyan_path = input('请输入天眼查文件路径')
        self.df3 = pd.read_excel(tianyan_path)
        self.df2 = self.df2.merge(self.df3, left_on='单位名称', right_on='原文件导入名称', how='left')
        return self
 
    #企业规模及社保人数筛选
    def filter_by_small_and_medium_enterprise(self):

    # 筛选参保人数等于0或-
        condition1 = (self.df2['参保人数'] == "0") | (self.df2['参保人数'] == "-")
    
    # 筛选企业规模等于-或微型或小型
        condition2 = (self.df2['企业规模'] == '-') | (self.df2['企业规模'] == '微型') | (self.df2['企业规模'] == '小型')
        condition3 = (self.df2['实缴资本'] == '-') | (self.df2['实缴资本'] == '0')
    
    # 合并两个筛选条件
        combined_condition = condition1 & condition2
    
    # 应用筛选条件到DataFrame
        self.df2 = self.df2[combined_condition]
    
        return self
def main():
    # 指定输入和输出文件的完整路径
    input_path = r'D:\下载\db1700.xlsx'  # 替换为你的输入文件路径
    output_path = r'D:\下载\output1700.xlsx' # 替换为你想要的输出文件路径
    output_path2 = r'D:\下载\output1700_tianyan.xlsx' # 替换为你想要的输出文件路径
    output_path3 = r'D:\下载\output1700_small_and_medium_enterprise.xlsx' # 替换为你想要的输出文件路径

    processor = ExcelProcessor(input_path)
    processor.read_excel() \
            .filter_byqxdm() \
            .select_columns() \
            .count_by_company_and_college() \
            .filter_by_total() \
            .rename_columns() \
            .save_result(output_path) \
            .tianyan_merge() \
            .save_result(output_path2) \
            .filter_by_small_and_medium_enterprise() \
            .save_result(output_path3)
    



if __name__ == "__main__":
    main() 