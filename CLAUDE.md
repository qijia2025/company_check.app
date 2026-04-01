# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 工作规范

运行时需要使用 TaskCreate 和 TaskUpdate 工具创建和更新任务，让用户清楚了解工作进程。

## 运行应用

```bash
python enterprise_verification_system.py
```

## 依赖安装

```bash
pip install pandas openpyxl
```

## 架构概述

这是一个基于 Tkinter 的桌面应用，用于企业核查数据管理。采用模块化设计：

- **enterprise_verification_system.py** - 主入口，负责 GUI 和用户交互
- **data_processor.py** - 数据处理核心逻辑，处理三种数据源（原始数据、天眼查数据、核查结果）
- **qiye_he_cha.py** - ExcelProcessor 类，提供链式调用的数据处理方法
- **database_manager.py** - SQLite 数据库操作，记录历史核查信息
- **file_handler.py** - 文件读写（不再使用缓存文件）
- **data_table_view.py** - Tkinter 表格视图组件
- **history_viewer.py** - 历史记录查看窗口

## 数据流

1. **原始数据上传** → ExcelProcessor 处理（筛选 BYQXDM、按公司和学院统计人数）→ 存储在内存
2. **天眼查数据上传** → 与当前数据按"单位名称"合并 → 筛选小微企业 → 更新内存数据
3. **核查结果上传** → 显示模板下载弹窗 → 验证必需字段 → 标记异常企业 → 从当前数据移除 → 记录到数据库 → 复制文件到 verification_files/

## 核查结果文件要求

必需字段：
- 单位名称
- 是否专业相关
- 校招时间/方式
- 合作形式

异常企业判定条件（满足任一即标记为正常企业并移除）：
- "是否专业相关" = "是"
- "校招时间/方式" 有值
- "合作形式" 有值

## 数据库结构

SQLite 数据库 `enterprise_history.db` 记录所有核查操作：
- 企业名称
- 操作类型（标记正常）
- 操作原因
- 关联文件路径
- 操作时间

## 注意事项

- 所有数据处理在后台线程执行，避免阻塞 GUI
- 数据仅存储在内存中，应用关闭后数据不保留
- 核查结果文件自动备份到 verification_files/ 目录，文件名带时间戳
- ExcelProcessor 使用链式调用模式，每个方法返回 self
- 上传核查结果时会先弹出对话框，提供模板下载功能
