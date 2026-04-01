# 企业核查管理系统

一个基于 Python 和 Tkinter 的企业信息核查管理工具，用于处理企业数据、天眼查信息合并以及核查结果管理。

## 功能特性

- **数据上传与处理**
  - 上传原始企业数据（Excel 格式）
  - 上传天眼查数据并自动合并
  - 上传核查结果并标记异常企业

- **历史记录管理**
  - 自动记录所有核查操作
  - 查看历史核查记录
  - 同步历史异常企业信息

- **数据导出**
  - 导出当前数据
  - 导出天眼查合并数据
  - 支持搜索过滤后导出

- **企业搜索**
  - 实时搜索企业名称
  - 快速定位目标企业

## 技术栈

- Python 3.x
- Tkinter (GUI)
- Pandas (数据处理)
- SQLite (数据库)
- openpyxl (Excel 处理)

## 安装依赖

```bash
pip install pandas openpyxl
```

## 使用方法

运行主程序：

```bash
python enterprise_verification_system.py
```

## 项目结构

```
company_check.app/
├── enterprise_verification_system.py  # 主程序入口
├── data_processor.py                  # 数据处理逻辑
├── database_manager.py                # 数据库管理
├── data_table_view.py                 # 表格视图组件
├── file_handler.py                    # 文件操作处理
├── history_viewer.py                  # 历史记录查看器
├── qiye_he_cha.py                     # 企业核查核心逻辑
├── enterprise_history.db              # SQLite 数据库
└── cache.xlsx                         # 数据缓存文件
```

## 工作流程

1. **上传原始数据** - 导入待核查的企业列表
2. **上传天眼查数据** - 合并企业工商信息
3. **上传核查结果** - 标记异常企业并自动移除
4. **同步历史核查** - 根据历史记录过滤异常企业
5. **导出数据** - 下载处理后的企业数据

## 许可证

MIT License
