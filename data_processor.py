import pandas as pd
from typing import Tuple
import logging
from qiye_he_cha import ExcelProcessor
import os
from datetime import datetime
import shutil

class DataProcessor:
    def __init__(self, db_manager, file_handler):
        self.db_manager = db_manager
        self.file_handler = file_handler
        self.pending_df = None

    def process_original_data(self, file_path: str) -> Tuple[pd.DataFrame, int]:
        """处理原始数据"""
        try:
            processor = ExcelProcessor(file_path)
            processor.read_excel() \
                    .filter_byqxdm() \
                    .select_columns() \
                    .count_by_company_and_college() \
                    .filter_by_total() \
                    .rename_columns()

            self.pending_df = processor.df2
            self._convert_numeric_columns()
            self.file_handler.save_to_cache(self.pending_df)
            return self.pending_df, len(self.pending_df)
        except Exception as e:
            logging.error(f"处理原始数据失败: {str(e)}")
            raise

    def process_tianyan_data(self, file_path: str):
        """处理天眼查数据"""
        if self.pending_df is None:
            raise ValueError("请先上传原始数据")

        try:
            processor = ExcelProcessor(None)
            processor.df2 = self.pending_df.copy()
            processor.df3 = pd.read_excel(file_path)
            
            processor.df2 = processor.df2.merge(
                processor.df3,
                left_on='单位名称',
                right_on='原文件导入名称',
                how='left'
            )
            
            processor.filter_by_small_and_medium_enterprise()
            self.pending_df = processor.df2
            self.file_handler.save_to_cache(self.pending_df)
            return self.pending_df
        except Exception as e:
            logging.error(f"处理天眼查数据失败: {str(e)}")
            raise

    def process_verification_result(self, file_path: str) -> Tuple[pd.DataFrame, int, int]:
        """处理核查结果"""
        if self.pending_df is None:
            raise ValueError("请先上传原始数据")

        try:
            # 复制文件到指定目录
            save_dir = "verification_files"
            os.makedirs(save_dir, exist_ok=True)
            
            # 使用时间戳创建唯一文件名
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            new_file_path = os.path.join(save_dir, f"verification_{timestamp}.xlsx")
            
            # 复制文件
            shutil.copy2(file_path, new_file_path)
            
            result_df = pd.read_excel(file_path)
            self._validate_verification_columns(result_df)
            
            abnormal_companies = self._get_abnormal_companies(result_df)
            if not abnormal_companies.empty:
                original_count = len(self.pending_df)
                self.pending_df = self._remove_abnormal_companies(abnormal_companies)
                removed_count = original_count - len(self.pending_df)
                
                self._record_abnormal_companies(abnormal_companies, new_file_path)  # 使用新的文件路径
                self.file_handler.save_to_cache(self.pending_df)
                
                return self.pending_df, len(abnormal_companies), removed_count
            return self.pending_df, 0, 0
        except Exception as e:
            logging.error(f"处理核查结果失败: {str(e)}")
            raise

    def _validate_verification_columns(self, df: pd.DataFrame):
        """验证核查结果文件的列"""
        required_columns = ['单位名称', '是否专业相关', '校招时间/方式', '合作形式']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            raise ValueError(f"核查结果文件缺少必要的列: {', '.join(missing_columns)}")

    def _get_abnormal_companies(self, df: pd.DataFrame) -> pd.DataFrame:
        """获取异常企业"""
        abnormal_mask = (
            (df['是否专业相关'].fillna('') == "是") |
            df['校招时间/方式'].notna() |
            df['合作形式'].notna()
        )
        return df.loc[abnormal_mask]

    def _remove_abnormal_companies(self, abnormal_companies: pd.DataFrame) -> pd.DataFrame:
        """移除异常企业"""
        return self.pending_df[~self.pending_df['单位名称'].isin(abnormal_companies['单位名称'])]

    def _record_abnormal_companies(self, abnormal_companies: pd.DataFrame, file_path: str):
        """记录正常企业"""
        for _, row in abnormal_companies.iterrows():
            reason = self._get_verification_reason(row)
            self.db_manager.record_operation(
                row['单位名称'], 
                "标记正常",
                f"正常原因：{reason}",
                file_path
            )

    def _get_verification_reason(self, row: pd.Series) -> str:
        """获取企业核查原因"""
        reasons = []
        if row['是否专业相关'] == "是":
            reasons.append("专业相关")
        if pd.notna(row['校招时间/方式']):
            reasons.append(f"校招信息：{row['校招时间/方式']}")
        if pd.notna(row['合作形式']):
            reasons.append(f"合作形式：{row['合作形式']}")
        return "；".join(reasons)

    def _convert_numeric_columns(self):
        """转换数值列"""
        numeric_columns = [col for col in self.pending_df.columns 
                         if col not in ["单位名称", "企业规模", "实缴资本", "原文件导入名称"]]
        for col in numeric_columns:
            try:
                self.pending_df[col] = pd.to_numeric(self.pending_df[col], errors='coerce')
            except:
                continue

    def format_college_distribution(self, row: pd.Series) -> str:
        """格式化学院分布数据"""
        college_info = []
        college_columns = [col for col in row.index if col not in [
            "企业名称", "单位名称", "学院分布", "合计", 
            "参保人数", "企业规模", "实缴资本", "原文件导入名称"
        ]]
        
        for col in college_columns:
            try:
                value = pd.to_numeric(row[col], errors='coerce')
                if pd.notna(value) and value > 0:
                    college_info.append(f"{col}：{int(value)}")
            except (ValueError, TypeError):
                continue
        return "；".join(college_info) if college_info else "" 